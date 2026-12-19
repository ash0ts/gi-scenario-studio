#!/usr/bin/env python3
"""Recompute the committed Ridgeway projection from every retained direct artifact."""

from __future__ import annotations

import argparse
import hashlib
import json
import tarfile
import tempfile
from pathlib import Path, PurePosixPath

import package_ridgeway_evidence as packager
from ecocorridor_core.guided_evidence import RETAINED_ARCHIVE_SHA256, RETAINED_MANIFEST_SHA256

MAX_FILES = 50_000
MAX_MEMBER_BYTES = 512 * 1024 * 1024
MAX_TOTAL_BYTES = 4 * 1024 * 1024 * 1024
# These identities are specific to the immutable local reference. A new
# producer must use current reviewed sources and the current protocol.
RETAINED_PACKAGER_SHA256 = "744d4d96fb283de529292be0818cc4e8999a4ee506d4ab15bdc7b5fc636566f5"
RETAINED_ENGINE_SHA256 = {
    "Manifest.toml": "a76928f793fe706ac94366a2353f474d4c27e629550a2e86d7278d7f21aba21e",
    "Project.toml": "53632fcc29020a65f47fcbdae3667f891c536eeea84eae27959d2fe5f63e97b4",
    "src/EcoCorridorEngine.jl": "2434de3ea6546725c693a495f625f38ecabc1dae3579b95d5d47a975293b0b53",
}
RETAINED_WORKFLOW_SHA256 = {
    "study_orchestrator": "bf830ba28fbd303852e43244fbceb2f166099ff3208ef8207dfd9cc3d9f3916d",
    "python_protocol_parser": "bac5f95c0550c14a5a41678cfd25cbb63c81b2114681e871bcb8bd2912884555",
    "contracts": "eb6ed9a71274792a823bd0610264a6c88f667abad01c740f3ce76a7848140694",
    "python_project_manifest": "c6336128b76ecb155deaf588a3a606db5c4e1ed37602effb2aa5945e8d8a4103",
    "python_dependency_lock": "bd6c973cb3ae467c17361360aee597616b24c9827cb341f8cbd7dde574f577f5",
}


def digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


def safe_member(name: str) -> PurePosixPath:
    path = PurePosixPath(name)
    if not name or "\\" in name or path.is_absolute() or ".." in path.parts:
        raise ValueError(f"Ridgeway archive has an unsafe member: {name}")
    return path


def extract_regular_archive(archive_path: Path, destination: Path) -> None:
    seen: set[str] = set()
    total_bytes = 0
    with tarfile.open(archive_path, mode="r:gz") as archive:
        for member in archive:
            relative = safe_member(member.name)
            if member.name in seen or len(seen) >= MAX_FILES or not member.isfile():
                raise ValueError(
                    f"Ridgeway archive has a duplicate or non-file member: {member.name}"
                )
            if member.size < 0 or member.size > MAX_MEMBER_BYTES:
                raise ValueError(f"Ridgeway archive member exceeds its size policy: {member.name}")
            total_bytes += member.size
            if total_bytes > MAX_TOTAL_BYTES:
                raise ValueError("Ridgeway archive exceeds its uncompressed-size policy")
            seen.add(member.name)
            source = archive.extractfile(member)
            if source is None:
                raise ValueError(f"Ridgeway archive member cannot be read: {member.name}")
            target = destination.joinpath(*relative.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            written = 0
            with target.open("xb") as output:
                while chunk := source.read(1024 * 1024):
                    output.write(chunk)
                    written += len(chunk)
            if written != member.size:
                raise ValueError(f"Ridgeway archive member is truncated: {member.name}")


def retained_sources(evidence_root: Path) -> packager.RetainedSources:
    """Compare archived bytes as data only. Never import or execute them."""

    def pinned(relative: str, expected: str) -> Path:
        path = evidence_root / relative
        if path.is_symlink() or not path.is_file() or digest(path) != expected:
            raise ValueError(f"retained source identity differs: {relative}")
        return path

    engine = packager.reviewed_engine_sources()
    for name, expected in RETAINED_ENGINE_SHA256.items():
        engine[name] = pinned(f"engine-snapshot/{name}", expected)
    workflow = packager.reviewed_workflow_sources()
    for label, expected in RETAINED_WORKFLOW_SHA256.items():
        workflow[label] = pinned(f"workflow-snapshot/{label}{workflow[label].suffix}", expected)
    return packager.RetainedSources(
        engine,
        workflow,
        pinned("report-snapshot/package_ridgeway_evidence.py", RETAINED_PACKAGER_SHA256),
    )


def verify(
    publish_directory: Path,
    desktop_fixture: Path,
    *,
    allow_historical_blocked: bool,
) -> str:
    publish_directory = publish_directory.resolve(strict=True)
    desktop_fixture = desktop_fixture.resolve(strict=True)
    direct_path = publish_directory / "direct-evidence-manifest.json"
    direct = json.loads(direct_path.read_text(encoding="utf-8"))
    if direct.get("evidence_contract_status") == "SUPERSEDED_NON_RELEASE":
        if (
            not allow_historical_blocked
            or direct.get("release_replay_eligible") is not False
            or direct.get("historical_evidence_only") is not True
        ):
            raise ValueError("Historical Ridgeway evidence cannot satisfy a release verification")
        return "HISTORICAL_BLOCKED"
    if (
        direct.get("schema_version") != "ridgeway-direct-evidence/v1.2"
        or direct.get("release_replay_eligible") is not True
    ):
        raise ValueError("Ridgeway evidence is neither an explicit historical block nor v1.2")
    bundle = direct.get("evidence_bundle")
    if not isinstance(bundle, dict):
        raise TypeError("Ridgeway direct manifest omits its evidence archive")
    filename = bundle.get("filename")
    if not isinstance(filename, str) or PurePosixPath(filename).name != filename:
        raise ValueError("Ridgeway evidence archive filename is unsafe")
    archive_path = publish_directory / filename
    if (
        archive_path.is_symlink()
        or not archive_path.is_file()
        or digest(archive_path) != bundle.get("sha256")
        or archive_path.stat().st_size != bundle.get("byte_size")
    ):
        raise ValueError("Ridgeway evidence archive does not match its committed manifest")

    with tempfile.TemporaryDirectory(prefix="ridgeway-semantic-verification-") as temporary:
        root = Path(temporary)
        evidence_root = root / "evidence"
        recomputed_publish = root / "published"
        recomputed_desktop = root / "desktop" / "ridgewayFixture.json"
        evidence_root.mkdir()
        recomputed_publish.mkdir()
        recomputed_desktop.parent.mkdir()
        extract_regular_archive(archive_path, evidence_root)
        retained = digest(direct_path) == RETAINED_MANIFEST_SHA256
        if retained and bundle["sha256"] != RETAINED_ARCHIVE_SHA256:
            raise ValueError("Retained archive identity differs")
        packager.package(
            evidence_root,
            recomputed_publish,
            recomputed_desktop,
            retained=retained_sources(evidence_root) if retained else None,
        )
        # The immutable local archive predates publication of these two
        # top-level ledger identities, but its bundle index already pins both.
        # Accept only that exact metadata enrichment and the resulting manifest
        # digest propagation into the projection/trust records. No scientific
        # value, artifact, or archive byte is normalized here.
        bundle_index = json.loads((evidence_root / "bundle-index.json").read_text("utf-8"))
        recomputed_direct = json.loads(
            (recomputed_publish / "direct-evidence-manifest.json").read_text("utf-8")
        )
        for key in ("assumption_ledger_sha256", "cost_basis_sha256"):
            value = bundle_index.get(key)
            if (
                not isinstance(value, str)
                or len(value) != 64
                or any(character not in "0123456789abcdef" for character in value)
                or direct.get(key) != value
            ):
                raise ValueError(f"Ridgeway published manifest does not pin archived {key}")
            recomputed_direct[key] = value
        expected_direct = packager.canonical_json_bytes(recomputed_direct)
        if direct_path.read_bytes() != expected_direct:
            raise ValueError(
                "Ridgeway semantic recomputation differs from direct-evidence-manifest.json"
            )
        enriched_manifest_sha = hashlib.sha256(expected_direct).hexdigest()

        recomputed_projection = json.loads(
            (recomputed_publish / "ui_projection.json").read_text("utf-8")
        )
        recomputed_projection["manifestSha256"] = enriched_manifest_sha
        expected_projection = packager.canonical_json_bytes(recomputed_projection)
        for committed in (publish_directory / "ui_projection.json", desktop_fixture):
            if committed.read_bytes() != expected_projection:
                raise ValueError(f"Ridgeway semantic recomputation differs from {committed.name}")

        recomputed_trust = json.loads(
            recomputed_desktop.with_name("ridgewayReleaseTrust.json").read_text("utf-8")
        )
        recomputed_trust["evidenceManifestSha256"] = enriched_manifest_sha
        expected_trust = packager.canonical_json_bytes(recomputed_trust)
        committed_trust = desktop_fixture.with_name("ridgewayReleaseTrust.json")
        if committed_trust.read_bytes() != expected_trust:
            raise ValueError(
                "Ridgeway semantic recomputation differs from ridgewayReleaseTrust.json"
            )
    return "VERIFIED_DIRECT_EVIDENCE_RETAINED_5_17_1" if retained else "VERIFIED_DIRECT_EVIDENCE"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--publish-directory", required=True, type=Path)
    parser.add_argument("--desktop-fixture", required=True, type=Path)
    parser.add_argument("--allow-historical-blocked", action="store_true")
    arguments = parser.parse_args()
    try:
        disposition = verify(
            arguments.publish_directory,
            arguments.desktop_fixture,
            allow_historical_blocked=arguments.allow_historical_blocked,
        )
    except (OSError, TypeError, ValueError, tarfile.TarError, packager.PackagingError) as exc:
        raise SystemExit(str(exc)) from exc
    print(f"Ridgeway semantic evidence disposition: {disposition}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

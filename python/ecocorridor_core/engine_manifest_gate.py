"""Validate the Circuitscape environment for new studies and packaged engines."""

from __future__ import annotations

import tomllib
from pathlib import Path


class EngineManifestGateError(RuntimeError):
    pass


REQUIRED_JULIA_VERSION = "1.13.5"
REQUIRED_JULIA_LIBRARIES = {
    "LibGit2_jll": ("e37daf67-58a4-590a-8e99-b0245dd2ffc5", "1.9.8+0"),
    "OpenSSL_jll": ("458c3c95-2e84-50aa-8efc-19380b2a3a95", "3.5.1001+0"),
}
REQUIRED_CIRCUITSCAPE_UUID = "2b7a1792-8151-5239-925d-e2b8fdfa3201"
REQUIRED_CIRCUITSCAPE_VERSION = "6.2.1"
REQUIRED_CIRCUITSCAPE_TREE_SHA1 = "e1ee6b01bf9c0587164d50452de3d4c5c312743f"


def _read_manifest(manifest_path: Path) -> dict:

    try:
        with manifest_path.open("rb") as stream:
            manifest = tomllib.load(stream)
    except (OSError, tomllib.TOMLDecodeError) as error:
        raise EngineManifestGateError("Julia Manifest.toml is unreadable or invalid") from error
    return manifest


def _circuitscape_version(manifest: dict) -> str:
    dependencies = manifest.get("deps")
    entries = dependencies.get("Circuitscape") if isinstance(dependencies, dict) else None
    if not isinstance(entries, list) or len(entries) != 1 or not isinstance(entries[0], dict):
        raise EngineManifestGateError(
            "Julia manifest must contain exactly one [[deps.Circuitscape]] entry"
        )
    entry = entries[0]
    if entry.get("uuid") != REQUIRED_CIRCUITSCAPE_UUID:
        raise EngineManifestGateError("Julia manifest Circuitscape entry has an unexpected UUID")
    tracking_fields = sorted({"path", "repo-url", "repo-rev"} & set(entry))
    if tracking_fields:
        raise EngineManifestGateError(
            "Julia manifest Circuitscape entry must use the reviewed registry tree, not "
            f"path/repository tracking: {', '.join(tracking_fields)}"
        )
    version = entry.get("version")
    if not isinstance(version, str):
        raise EngineManifestGateError("Julia manifest Circuitscape entry has no exact version")
    if entry.get("git-tree-sha1") != REQUIRED_CIRCUITSCAPE_TREE_SHA1:
        raise EngineManifestGateError(
            "Julia manifest Circuitscape entry does not resolve the reviewed registry tree"
        )
    return version


def parse_circuitscape_manifest_version(manifest_path: Path) -> str:
    """Return the exact UUID- and source-tree-bound Circuitscape version."""
    return _circuitscape_version(_read_manifest(manifest_path))


def verify_circuitscape_manifest(manifest_path: Path) -> str:
    manifest = _read_manifest(manifest_path)
    version = _circuitscape_version(manifest)
    if version != REQUIRED_CIRCUITSCAPE_VERSION:
        raise EngineManifestGateError(
            "Julia manifest does not pin Circuitscape "
            f"{REQUIRED_CIRCUITSCAPE_VERSION}; found {version}"
        )
    if manifest.get("julia_version") != REQUIRED_JULIA_VERSION:
        raise EngineManifestGateError(
            f"Expected Julia {REQUIRED_JULIA_VERSION} in the reviewed manifest"
        )
    for name, (uuid, required_version) in REQUIRED_JULIA_LIBRARIES.items():
        entries = manifest["deps"].get(name)
        if (
            not isinstance(entries, list)
            or len(entries) != 1
            or not isinstance(entries[0], dict)
            or entries[0].get("uuid") != uuid
            or entries[0].get("version") != required_version
            or {"path", "repo-url", "repo-rev", "git-tree-sha1"} & entries[0].keys()
        ):
            raise EngineManifestGateError(f"Expected bundled {name} {required_version}")
    return version

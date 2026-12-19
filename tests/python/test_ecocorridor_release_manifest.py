from __future__ import annotations

import base64
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest
from ecocorridor_core.contracts import EngineManifest

pytest.importorskip("nacl")
from nacl.signing import SigningKey


def _load_script(name: str) -> ModuleType:
    path = Path(__file__).resolve().parents[2] / "scripts" / name
    spec = importlib.util.spec_from_file_location(name.removesuffix(".py"), path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _tauri_updater_signature(
    private_key: SigningKey, *, artifact: bytes, filename: str
) -> tuple[str, str]:
    public_bytes = private_key.verify_key.encode()
    key_id = hashlib.sha256(public_bytes).digest()[:8]
    public_inner = (
        f"untrusted comment: minisign public key {key_id[::-1].hex().upper()}\n"
        + base64.b64encode(b"Ed" + key_id + public_bytes).decode("ascii")
        + "\n"
    )
    primary = private_key.sign(hashlib.blake2b(artifact, digest_size=64).digest()).signature
    trusted = f"timestamp:1785790492\tfile:{filename}"
    global_signature = private_key.sign(primary + trusted.encode("utf-8")).signature
    signature_inner = (
        "untrusted comment: signature from tauri secret key\n"
        + base64.b64encode(b"ED" + key_id + primary).decode("ascii")
        + "\ntrusted comment: "
        + trusted
        + "\n"
        + base64.b64encode(global_signature).decode("ascii")
        + "\n"
    )
    return (
        base64.b64encode(public_inner.encode("utf-8")).decode("ascii"),
        base64.b64encode(signature_inner.encode("utf-8")).decode("ascii"),
    )


def test_worker_packaging_uses_only_worktree_local_caches_and_defensive_environment(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    builder = _load_script("build_ecocorridor_worker.py")
    distribution = tmp_path / "dist"
    work = tmp_path / "work"
    captured: dict[str, object] = {}

    def fake_run(command: list[str], **values: object) -> object:
        captured["command"] = command
        captured.update(values)
        distribution.mkdir(parents=True, exist_ok=True)
        (distribution / "ecocorridor-worker").write_bytes(b"packaged worker")
        return type("Completed", (), {"returncode": 0})()

    monkeypatch.setenv("WANDB_API_KEY", "must-not-reach-packaging")
    monkeypatch.setenv("PYINSTALLER_CONFIG_DIR", "/global/pyinstaller")
    monkeypatch.setenv("MPLCONFIGDIR", "/global/matplotlib")
    monkeypatch.setenv("XDG_CACHE_HOME", "/global/cache")
    monkeypatch.setattr(builder.subprocess, "run", fake_run)
    checked = []
    monkeypatch.setattr(builder, "verify_sobol_data", lambda *args: checked.append(args))
    monkeypatch.setattr(
        builder.sys,
        "argv",
        [
            "build_ecocorridor_worker.py",
            "--dist",
            str(distribution),
            "--work",
            str(work),
        ],
    )

    assert builder.main() == 0
    ((worker, sobol_data),) = checked
    assert worker == distribution / "ecocorridor-worker"
    assert sobol_data.is_file()
    assert sobol_data.name == "_sobol_direction_numbers.npz"
    environment = captured["env"]
    assert isinstance(environment, dict)
    assert "WANDB_API_KEY" not in environment
    assert Path(environment["PYINSTALLER_CONFIG_DIR"]).is_relative_to(work)
    assert Path(environment["MPLCONFIGDIR"]).is_relative_to(work)
    assert Path(environment["XDG_CACHE_HOME"]).is_relative_to(work)
    assert environment["WANDB_DISABLE_CODE"] == "true"
    assert environment["WANDB_DISABLE_GIT"] == "true"
    assert environment["WANDB_ERROR_REPORTING"] == "false"
    command = captured["command"]
    assert isinstance(command, list)
    assert command[command.index("--add-data") + 1] == f"{sobol_data}:scipy/stats"
    assert not any(
        command[index : index + 2] == ["--collect-all", "sklearn"]
        for index in range(len(command) - 1)
    )
    for package in ("geopandas", "pyogrio", "rasterio", "shapely"):
        assert any(
            command[index : index + 2] == ["--collect-all", package]
            for index in range(len(command) - 1)
        )
    for option, package in builder.PROFESSIONAL_RUNTIME_COLLECTIONS:
        assert any(
            command[index : index + 2] == [option, package] for index in range(len(command) - 1)
        )


def test_worker_archive_requires_exact_sobol_table(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from PyInstaller.archive import readers

    builder = _load_script("build_ecocorridor_worker.py")
    source = tmp_path / "directions.npz"
    source.write_bytes(b"expected")
    data: dict[str, bytes] = {}

    class Archive:
        toc = data
        extract = staticmethod(data.__getitem__)

    monkeypatch.setattr(readers, "CArchiveReader", lambda path: Archive())
    name = str(Path("scipy/stats/_sobol_direction_numbers.npz"))
    with pytest.raises(ValueError, match="Sobol direction data"):
        builder.verify_sobol_data(tmp_path / "worker", source)
    data[name] = b"wrong"
    with pytest.raises(ValueError, match="Sobol direction data"):
        builder.verify_sobol_data(tmp_path / "worker", source)
    data[name] = source.read_bytes()
    builder.verify_sobol_data(tmp_path / "worker", source)


@pytest.mark.parametrize(
    "required_pair",
    [
        ("--collect-all", "agents"),
        ("--collect-all", "wandb"),
        ("--collect-all", "weave"),
        ("--hidden-import", "pydantic"),
        ("--hidden-import", "scipy.stats.qmc"),
        ("--hidden-import", "sklearn.ensemble"),
    ],
)
def test_worker_packaging_policy_rejects_professional_runtime_collection_mutation(
    required_pair: tuple[str, str],
) -> None:
    builder = _load_script("build_ecocorridor_worker.py")
    command = [value for pair in builder.PROFESSIONAL_RUNTIME_COLLECTIONS for value in pair]
    builder.validate_professional_runtime_collection(command)

    index = next(
        index
        for index in range(len(command) - 1)
        if tuple(command[index : index + 2]) == required_pair
    )
    mutated = [*command[:index], *command[index + 2 :]]
    with pytest.raises(ValueError, match="collection is incomplete"):
        builder.validate_professional_runtime_collection(mutated)


def test_worker_packaging_policy_rejects_collecting_all_of_sklearn() -> None:
    builder = _load_script("build_ecocorridor_worker.py")
    command = [value for pair in builder.PROFESSIONAL_RUNTIME_COLLECTIONS for value in pair]
    command.extend(["--collect-all", "sklearn"])
    with pytest.raises(ValueError, match="not all of sklearn"):
        builder.validate_professional_runtime_collection(command)


def test_packaged_engine_smoke_requires_hand_calculated_series_result() -> None:
    smoke = _load_script("smoke_ecocorridor_release_bundle.py")
    result = {
        "status": "SUCCEEDED",
        "engine_name": "Circuitscape",
        "circuitscape_version": "6.2.1",
        "pair_metrics": [{"effective_resistance": 4.0}],
    }

    smoke.validate_hand_calculated_engine_result(result)
    result["pair_metrics"][0]["effective_resistance"] = 4.01
    with pytest.raises(SystemExit, match="four-ohm series landscape"):
        smoke.validate_hand_calculated_engine_result(result)


def test_packaged_guided_evidence_uses_distinct_public_and_desktop_authorizations(
    tmp_path: Path,
) -> None:
    smoke = _load_script("smoke_ecocorridor_release_bundle.py")
    root = Path(__file__).resolve().parents[2]
    data_manifest = root / "benchmarks/ecocorridor/data-manifest.json"
    ridgeway = root / "benchmarks/ecocorridor/ridgeway"
    direct_manifest = ridgeway / "direct-evidence-manifest.json"
    archive_name = json.loads(direct_manifest.read_text(encoding="utf-8"))["evidence_bundle"][
        "filename"
    ]
    projection = ridgeway / "ui_projection.json"
    trust = root / "apps/ecocorridor-desktop/src/data/ridgewayReleaseTrust.json"
    archive = ridgeway / archive_name

    smoke.validate_staged_data_classification(
        data_manifest,
        projection,
        trust,
        direct_manifest,
        archive,
    )
    records = json.loads(data_manifest.read_text(encoding="utf-8"))["files"]
    by_path = {record["path"]: record for record in records}
    assert (
        by_path["benchmarks/ecocorridor/ridgeway/direct-evidence-manifest.json"][
            "public_replay_allowed"
        ]
        is False
    )
    assert (
        by_path[f"benchmarks/ecocorridor/ridgeway/{archive_name}"]["public_replay_allowed"] is False
    )

    blocked = tmp_path / "blocked-data-manifest.json"
    for record in records:
        if record["path"] == "apps/ecocorridor-desktop/src/data/ridgewayReleaseTrust.json":
            record["signed_desktop_bundle_allowed"] = False
    blocked.write_text(json.dumps({"manifest_version": "1.1", "files": records}), encoding="utf-8")
    with pytest.raises(SystemExit, match="exactly the current trusted desktop evidence set"):
        smoke.validate_staged_data_classification(
            blocked,
            projection,
            trust,
            direct_manifest,
            archive,
        )


def test_packaged_boundary_success_receipt_is_unsigned_path_free_ci_evidence(
    tmp_path: Path,
) -> None:
    smoke = _load_script("smoke_ecocorridor_release_bundle.py")
    release = tmp_path / "release"
    files = {
        "release-manifest.json": b"signed manifest",
        "release-manifest.sig": b"signature",
        "engine-manifest.json": b"engine manifest",
        "dependency-inventory.json": b"inventory",
        "guided/data-manifest.json": b"data manifest",
        "guided/ridgeway-release-trust.json": b"trust",
        "guided/direct-evidence-manifest.json": b"direct manifest",
        "bin/ecocorridor-worker": b"worker",
        "engine/bin/ecocorridor-engine": b"engine",
    }
    for relative, payload in files.items():
        target = release / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)
    public_key = tmp_path / "resource-public-key.hex"
    public_key.write_text("a" * 64 + "\n", encoding="ascii")
    output = tmp_path / "ecocorridor-packaged-boundary-smoke.json"

    smoke.write_success_disposition(
        output,
        release_root=release,
        public_key=public_key,
        expected_version="0.1.0",
        expected_source_commit="b" * 40,
        expected_target="linux-x64",
        signed_manifest={"resources": [{"path": path} for path in sorted(files)]},
    )

    receipt = json.loads(output.read_text(encoding="utf-8"))
    assert receipt["schema_version"] == "ecocorridor-packaged-boundary-smoke/v1.0"
    assert receipt["evidence_kind"] == "UNSIGNED_CI_SUCCESS_RECEIPT"
    assert receipt["status"] == "PASSED"
    assert receipt["source_commit_sha"] == "b" * 40
    assert receipt["signed_resource_count"] == len(files)
    assert receipt["ridgeway_release_trust_sha256"] == hashlib.sha256(b"trust").hexdigest()
    assert all(str(tmp_path) not in str(value) for value in receipt.values())
    assert "HAND_CALCULATED_CIRCUITSCAPE_RESULT_REPRODUCED" in receipt["checks"]

    with pytest.raises(SystemExit, match="outside the signed resource tree"):
        smoke.write_success_disposition(
            release / "receipt.json",
            release_root=release,
            public_key=public_key,
            expected_version="0.1.0",
            expected_source_commit="b" * 40,
            expected_target="linux-x64",
            signed_manifest={"resources": []},
        )


def test_packaged_engine_manifest_hashes_final_staged_tree(tmp_path: Path) -> None:
    smoke = _load_script("smoke_ecocorridor_release_bundle.py")
    engine = tmp_path / "engine"
    (engine / "bin").mkdir(parents=True)
    executable = engine / "bin" / "ecocorridor-engine"
    executable.write_bytes(b"final staged engine bytes")
    digest = smoke.digest_tree(engine)
    manifest = tmp_path / "engine-manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "engine_name": "Circuitscape",
                "julia_version": "1.13.5",
                "circuitscape_version": "6.2.1",
                "julia_runtime_sha256": digest,
                "native_artifacts_sha256": digest,
            }
        ),
        encoding="utf-8",
    )

    smoke.validate_engine_manifest(engine, manifest)
    executable.write_bytes(b"changed after manifest creation")
    with pytest.raises(SystemExit, match="differs from its typed EngineManifest"):
        smoke.validate_engine_manifest(engine, manifest)


def test_packaged_worker_inventory_must_match_declared_native_runtime() -> None:
    smoke = _load_script("smoke_ecocorridor_release_bundle.py")
    declared = {
        "schema_version": "1.0",
        "python_version": "3.12.11",
        "python_packages": {
            "geopandas": "1.1.4",
            "numpy": "2.4.1",
            "openai": "2.53.0",
            "openai-agents": "0.18.3",
            "pydantic": "2.13.4",
            "pyogrio": "0.13.0",
            "pyinstaller": "6.21.0",
            "rasterio": "1.5.0",
            "scikit-learn": "1.9.0",
            "scipy": "1.18.0",
            "shapely": "2.1.2",
            "wandb": "0.28.1",
            "weave": "0.53.4",
        },
        "gdal_version": "3.12.1",
        "pyogrio_gdal_version": "3.11.4",
        "proj_version": "9.7.1",
        "geos_version": "3.13.1",
    }
    packaged = {key: value for key, value in declared.items() if key != "python_packages"}
    packaged["python_packages"] = {
        key: value for key, value in declared["python_packages"].items() if key != "pyinstaller"
    }
    packaged["capabilities"] = {
        "pydantic_contracts": True,
        "scipy_sobol": True,
        "sklearn_extratrees": True,
        "wandb_offline_table_artifact": True,
        "deterministic_external_redaction": True,
        "openai_agents_structured_tool_runtime": True,
        "weave_openai_agents_processor": True,
    }
    smoke.validate_packaged_runtime_inventory(packaged, declared)
    packaged["python_packages"]["wandb"] = "0.0.0"
    with pytest.raises(SystemExit, match="dependency differs from staging: wandb"):
        smoke.validate_packaged_runtime_inventory(packaged, declared)
    packaged["python_packages"]["wandb"] = declared["python_packages"]["wandb"]
    packaged["gdal_version"] = "0.0.0"
    with pytest.raises(SystemExit, match="native runtime differs"):
        smoke.validate_packaged_runtime_inventory(packaged, declared)


@pytest.mark.parametrize(
    "package",
    ["pydantic", "scikit-learn", "scipy", "wandb", "weave"],
)
def test_packaged_worker_inventory_rejects_missing_professional_dependency(
    package: str,
) -> None:
    smoke = _load_script("smoke_ecocorridor_release_bundle.py")
    declared_packages = {name: "1.0.0" for name in smoke.STAGED_RUNTIME_PACKAGES}
    packaged_packages = {name: "1.0.0" for name in smoke.PACKAGED_RUNTIME_PACKAGES}
    packaged_packages.pop(package)
    declared = {
        "python_version": "3.12.11",
        "python_packages": declared_packages,
        "gdal_version": "3.12.1",
        "pyogrio_gdal_version": "3.11.4",
        "proj_version": "9.7.1",
        "geos_version": "3.13.1",
    }
    packaged = {
        **declared,
        "schema_version": "1.0",
        "python_packages": packaged_packages,
        "capabilities": dict.fromkeys(smoke.PACKAGED_RUNTIME_CAPABILITIES, True),
    }
    with pytest.raises(SystemExit, match="invalid package set"):
        smoke.validate_packaged_runtime_inventory(packaged, declared)


@pytest.mark.parametrize(
    "capability",
    [
        "pydantic_contracts",
        "scipy_sobol",
        "sklearn_extratrees",
        "wandb_offline_table_artifact",
        "deterministic_external_redaction",
    ],
)
def test_packaged_worker_inventory_rejects_unproven_professional_capability(
    capability: str,
) -> None:
    smoke = _load_script("smoke_ecocorridor_release_bundle.py")
    declared = {
        "python_version": "3.12.11",
        "python_packages": {name: "1.0.0" for name in smoke.STAGED_RUNTIME_PACKAGES},
        "gdal_version": "3.12.1",
        "pyogrio_gdal_version": "3.11.4",
        "proj_version": "9.7.1",
        "geos_version": "3.13.1",
    }
    packaged = {
        **declared,
        "schema_version": "1.0",
        "python_packages": {name: "1.0.0" for name in smoke.PACKAGED_RUNTIME_PACKAGES},
        "capabilities": dict.fromkeys(smoke.PACKAGED_RUNTIME_CAPABILITIES, True),
    }
    packaged["capabilities"][capability] = False
    with pytest.raises(SystemExit, match="professional runtime capability"):
        smoke.validate_packaged_runtime_inventory(packaged, declared)


def test_professional_runtime_probe_is_offline_credential_free_and_deterministic(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    entrypoint = _load_script("ecocorridor_worker_entry.py")
    monkeypatch.setenv("WANDB_MODE", "offline")
    for name in entrypoint.FORBIDDEN_PROBE_CREDENTIALS:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setitem(sys.modules, "presidio_analyzer", None)
    monkeypatch.setitem(sys.modules, "presidio_anonymizer", None)
    for name in ("WANDB_ARTIFACT_DIR", "WANDB_CACHE_DIR", "WANDB_DATA_DIR", "WANDB_DIR"):
        directory = tmp_path / name.lower()
        directory.mkdir()
        monkeypatch.setenv(name, str(directory))

    inventory = entrypoint.packaged_runtime_inventory()

    assert set(inventory["python_packages"]) == set(entrypoint.PACKAGED_RUNTIME_PACKAGES)
    assert inventory["capabilities"] == dict.fromkeys(
        entrypoint.PACKAGED_RUNTIME_CAPABILITIES, True
    )
    import numpy as np
    from scipy.stats import qmc

    # Cython can ignore a missing table and still return finite points in range.
    monkeypatch.setattr(qmc.Sobol, "random_base2", lambda self, m: np.full((2, 2), 0.25))
    with pytest.raises(RuntimeError, match="two-point balance"):
        entrypoint.packaged_runtime_inventory()


def test_all_ecocorridor_weave_init_paths_disable_unbundled_presidio() -> None:
    root = Path(__file__).resolve().parents[2]
    for relative in (
        "python/ecocorridor_core/observability.py",
        "scripts/run_ecocorridor_assistant_evaluation.py",
    ):
        source = root.joinpath(relative).read_text(encoding="utf-8")
        assert 'settings={"redact_pii": True}' not in source
        assert 'settings={"redact_pii": False}' in source


def test_worker_entrypoint_emits_one_credential_free_professional_runtime_record(
    tmp_path: Path,
) -> None:
    smoke = _load_script("smoke_ecocorridor_release_bundle.py")
    environment = smoke.clean_environment()
    for name in ("WANDB_ARTIFACT_DIR", "WANDB_CACHE_DIR", "WANDB_DATA_DIR", "WANDB_DIR"):
        directory = tmp_path / name.lower()
        directory.mkdir()
        environment[name] = str(directory)
    environment.update(
        {
            "WANDB_CONSOLE": "off",
            "WANDB_DISABLE_CODE": "true",
            "WANDB_DISABLE_GIT": "true",
            "WANDB_ERROR_REPORTING": "false",
            "WANDB_SHOW_RUN": "false",
            "WANDB_SILENT": "true",
        }
    )
    entrypoint = Path(__file__).resolve().parents[2] / "scripts/ecocorridor_worker_entry.py"

    completed = subprocess.run(
        [sys.executable, str(entrypoint), "--packaged-runtime-inventory"],
        env=environment,
        capture_output=True,
        timeout=60,
        check=False,
    )

    assert completed.returncode == 0
    assert completed.stderr == b""
    lines = [line for line in completed.stdout.decode("utf-8").splitlines() if line]
    assert len(lines) == 1
    record = json.loads(lines[0])
    assert set(record["python_packages"]) == smoke.PACKAGED_RUNTIME_PACKAGES
    assert record["capabilities"] == dict.fromkeys(smoke.PACKAGED_RUNTIME_CAPABILITIES, True)


@pytest.mark.parametrize(
    ("mode", "protocol", "error_code"),
    [
        (
            "--review-brief-agent-subprocess",
            "ecocorridor-review-brief-agent-ipc/v1",
            "REVIEW_BRIEF_AGENT_INVOCATION_FAILED",
        ),
        (
            "--native-assistant-agent-subprocess",
            "ecocorridor-native-single-turn-agents/v1",
            "NATIVE_AGENT_INVOCATION_FAILED",
        ),
    ],
)
def test_worker_agent_self_entry_returns_credential_free_framed_rejection(
    mode: str,
    protocol: str,
    error_code: str,
) -> None:
    smoke = _load_script("smoke_ecocorridor_release_bundle.py")
    entrypoint = Path(__file__).resolve().parents[2] / "scripts/ecocorridor_worker_entry.py"
    environment = smoke.clean_environment()
    assert not any(
        name in environment
        for name in (
            "ECOCORRIDOR_PROVIDER_API_KEY",
            "OPENAI_API_KEY",
            "WANDB_API_KEY",
            "WEAVE_API_KEY",
        )
    )

    completed = subprocess.run(
        [sys.executable, str(entrypoint), mode],
        env=environment,
        input=b"00000002\n{}",
        capture_output=True,
        timeout=60,
        check=False,
    )

    assert completed.returncode == 0
    assert completed.stderr == b""
    smoke._parse_agent_rejection_frame(
        completed.stdout,
        expected_protocol=protocol,
        expected_error_code=error_code,
    )


def test_release_smoke_invokes_both_packaged_agent_self_entry_modes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    smoke = _load_script("smoke_ecocorridor_release_bundle.py")
    calls: list[tuple[list[str], dict[str, str], bytes]] = []

    def fake_run(command: list[str], **kwargs: object) -> object:
        mode = command[1]
        expected = {
            "--review-brief-agent-subprocess": (
                "ecocorridor-review-brief-agent-ipc/v1",
                "REVIEW_BRIEF_AGENT_INVOCATION_FAILED",
            ),
            "--native-assistant-agent-subprocess": (
                "ecocorridor-native-single-turn-agents/v1",
                "NATIVE_AGENT_INVOCATION_FAILED",
            ),
        }[mode]
        record = {
            "protocol_version": expected[0],
            "ok": False,
            "result": None,
            "error_code": expected[1],
        }
        if mode == "--review-brief-agent-subprocess":
            record["capability"] = None
        body = json.dumps(record, separators=(",", ":")).encode("utf-8")
        calls.append((command, kwargs["env"], kwargs["input"]))
        return type(
            "Completed",
            (),
            {
                "returncode": 0,
                "stderr": b"",
                "stdout": f"{len(body):08x}\n".encode("ascii") + body,
            },
        )()

    monkeypatch.setattr(smoke.subprocess, "run", fake_run)
    smoke.run_packaged_agent_protocol_rejections(tmp_path / "ecocorridor-worker")

    assert [call[0][1] for call in calls] == [
        "--review-brief-agent-subprocess",
        "--native-assistant-agent-subprocess",
    ]
    assert all(call[2] == b"00000002\n{}" for call in calls)
    assert all("WANDB_API_KEY" not in call[1] and "OPENAI_API_KEY" not in call[1] for call in calls)


@pytest.mark.parametrize(
    ("environment_name", "environment_value", "message"),
    [
        ("WANDB_MODE", "online", "requires W&B offline mode"),
        ("WANDB_API_KEY", "must-not-reach-probe", "refuses cloud or provider credentials"),
    ],
)
def test_professional_runtime_probe_rejects_online_or_credentialed_execution(
    environment_name: str,
    environment_value: str,
    message: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    entrypoint = _load_script("ecocorridor_worker_entry.py")
    monkeypatch.setenv("WANDB_MODE", "offline")
    for name in entrypoint.FORBIDDEN_PROBE_CREDENTIALS:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv(environment_name, environment_value)

    with pytest.raises(RuntimeError, match=message):
        entrypoint._require_offline_credential_free_probe()


def test_packaged_runtime_smoke_passes_no_keys_and_uses_isolated_offline_storage(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    smoke = _load_script("smoke_ecocorridor_release_bundle.py")
    declared = {
        "schema_version": "1.0",
        "python_version": "3.12.11",
        "python_packages": {name: "1.0.0" for name in smoke.STAGED_RUNTIME_PACKAGES},
        "gdal_version": "3.12.1",
        "pyogrio_gdal_version": "3.11.4",
        "proj_version": "9.7.1",
        "geos_version": "3.13.1",
    }
    packaged = {
        **declared,
        "python_packages": {name: "1.0.0" for name in smoke.PACKAGED_RUNTIME_PACKAGES},
        "capabilities": dict.fromkeys(smoke.PACKAGED_RUNTIME_CAPABILITIES, True),
    }
    inventory = tmp_path / "dependency-inventory.json"
    inventory.write_text(json.dumps(declared), encoding="utf-8")
    monkeypatch.setenv("WANDB_API_KEY", "must-not-reach-runtime-probe")
    monkeypatch.setenv("OPENAI_API_KEY", "must-not-reach-runtime-probe")

    def fake_run(command: list[str], **values: object) -> object:
        assert command == [str(tmp_path / "worker"), "--packaged-runtime-inventory"]
        environment = values["env"]
        assert isinstance(environment, dict)
        assert environment["WANDB_MODE"] == "offline"
        assert "WANDB_API_KEY" not in environment
        assert "OPENAI_API_KEY" not in environment
        for name in ("WANDB_ARTIFACT_DIR", "WANDB_CACHE_DIR", "WANDB_DATA_DIR", "WANDB_DIR"):
            directory = Path(environment[name])
            assert directory.is_dir()
            assert "ecocorridor-professional-runtime-" in str(directory.parent)
        return type(
            "Completed",
            (),
            {
                "returncode": 0,
                "stderr": b"",
                "stdout": (json.dumps(packaged) + "\n").encode("utf-8"),
            },
        )()

    monkeypatch.setattr(smoke.subprocess, "run", fake_run)
    smoke.run_packaged_runtime_inventory(tmp_path / "worker", inventory)


def test_staged_dependency_inventory_requires_exact_professional_runtime_set(
    tmp_path: Path,
) -> None:
    smoke = _load_script("smoke_ecocorridor_release_bundle.py")
    payload = {
        "schema_version": "1.0",
        "application_id": "org.ecocorridor.scenariostudio",
        "application_version": "0.1.0",
        "source_commit_sha": "a" * 40,
        "target": "macos-arm64",
        "julia_version": "1.13.5",
        "circuitscape_version": "6.2.1",
        "connectivity_mode": "raster_pairwise_resistance",
        "python_version": "3.12.11",
        "python_packages": {name: "1.0.0" for name in smoke.STAGED_RUNTIME_PACKAGES},
        "gdal_version": "3.12.1",
        "pyogrio_gdal_version": "3.11.4",
        "proj_version": "9.7.1",
        "geos_version": "3.13.1",
    }
    inventory = tmp_path / "dependency-inventory.json"
    inventory.write_text(json.dumps(payload), encoding="utf-8")
    smoke.validate_dependency_inventory(
        inventory,
        expected_version="0.1.0",
        expected_source_commit="a" * 40,
        expected_target="macos-arm64",
    )

    del payload["python_packages"]["weave"]
    inventory.write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(SystemExit, match="dependency inventory is incomplete"):
        smoke.validate_dependency_inventory(
            inventory,
            expected_version="0.1.0",
            expected_source_commit="a" * 40,
            expected_target="macos-arm64",
        )


def test_engine_stage_dereferences_only_contained_regular_file_symlinks(
    tmp_path: Path,
) -> None:
    stage = _load_script("stage_ecocorridor_release.py")
    engine = tmp_path / "engine"
    library = engine / "lib" / "libsolver.1.dylib"
    library.parent.mkdir(parents=True)
    library.write_bytes(b"direct packaged solver library")
    alias = library.with_name("libsolver.dylib")
    alias.symlink_to(library.name)
    versioned_icu = engine / "lib" / "icu" / "76.1"
    versioned_icu.mkdir(parents=True)
    (versioned_icu / "icudata.dat").write_bytes(b"packaged ICU data")
    current_icu = versioned_icu.parent / "current"
    current_icu.symlink_to(versioned_icu.name, target_is_directory=True)
    destination = tmp_path / "staged-engine"

    stage.copy_safe_tree(engine, destination)

    staged_alias = destination / "lib" / alias.name
    assert staged_alias.read_bytes() == library.read_bytes()
    assert staged_alias.is_file()
    assert not staged_alias.is_symlink()
    assert os.path.samefile(staged_alias, destination / "lib" / library.name)
    assert (destination / "lib" / "icu" / "current" / "icudata.dat").read_bytes() == (
        b"packaged ICU data"
    )
    staged_current_icu = destination / "lib" / "icu" / "current"
    assert not staged_current_icu.is_symlink()
    assert not os.path.samefile(staged_current_icu, destination / "lib" / "icu" / "76.1")
    stage.require_symlink_free_tree(destination)


@pytest.mark.parametrize("link_kind", ["external", "ancestor", "cycle", "dangling"])
def test_engine_stage_rejects_unsafe_symlinks(tmp_path: Path, link_kind: str) -> None:
    stage = _load_script("stage_ecocorridor_release.py")
    engine = tmp_path / "engine"
    engine.mkdir()
    link = engine / "unsafe-link"
    if link_kind == "external":
        target = tmp_path / "outside.dylib"
        target.write_bytes(b"outside")
        link.symlink_to(target)
    elif link_kind == "ancestor":
        target = engine / "real-directory"
        target.mkdir()
        link = target / "back-to-engine"
        link.symlink_to(engine, target_is_directory=True)
    elif link_kind == "cycle":
        link.symlink_to("other-link", target_is_directory=True)
        (engine / "other-link").symlink_to(link.name, target_is_directory=True)
    else:
        link.symlink_to("missing.dylib")

    with pytest.raises(SystemExit, match="symlink"):
        stage.require_safe_tree(engine)


@pytest.mark.skipif(os.name == "nt", reason="POSIX special-file test")
def test_engine_stage_rejects_special_files(tmp_path: Path) -> None:
    stage = _load_script("stage_ecocorridor_release.py")
    engine = tmp_path / "engine"
    engine.mkdir()
    os.mkfifo(engine / "solver-pipe")
    with pytest.raises(SystemExit, match="special file"):
        stage.require_safe_tree(engine)


def test_release_manifest_is_complete_and_ed25519_signed(tmp_path: Path) -> None:
    resources = tmp_path / "release"
    worker = resources / "bin" / "ecocorridor-worker"
    engine = resources / "engine" / "bin" / "ecocorridor-engine"
    worker.parent.mkdir(parents=True)
    engine.parent.mkdir(parents=True)
    worker.write_bytes(b"worker")
    engine.write_bytes(b"engine")

    signing_key = SigningKey.generate()
    key_path = tmp_path / "release-key.seed.hex"
    key_path.write_text(signing_key.encode().hex() + "\n", encoding="ascii")
    key_path.chmod(0o600)
    manifest_path = resources / "release-manifest.json"
    signature_path = resources / "release-manifest.sig"
    public_key_path = tmp_path / "release-public-key.hex"
    command = [
        sys.executable,
        "scripts/create_ecocorridor_release_manifest.py",
        "--root",
        str(resources),
        "--output",
        str(manifest_path),
        "--signature-output",
        str(signature_path),
        "--public-key-output",
        str(public_key_path),
        "--signing-key",
        str(key_path),
        "--application-version",
        "0.1.0",
        "--source-commit",
        "a" * 40,
        "--target",
        "linux-x64",
        "--executable",
        "bin/ecocorridor-worker",
        "--executable",
        "engine/bin/ecocorridor-engine",
    ]
    subprocess.run(command, check=True)

    manifest_bytes = manifest_path.read_bytes()
    public_key = signing_key.verify_key
    public_key.verify(manifest_bytes, signature_path.read_bytes())
    assert public_key_path.read_text(encoding="ascii").strip() == public_key.encode().hex()

    manifest = json.loads(manifest_bytes)
    paths = {item["path"] for item in manifest["resources"]}
    assert paths == {"bin/ecocorridor-worker", "engine/bin/ecocorridor-engine"}
    assert manifest["application_id"] == "org.ecocorridor.scenariostudio"
    assert manifest["schema_version"] == "1.1"
    assert manifest["application_version"] == "0.1.0"
    assert manifest["source_commit_sha"] == "a" * 40
    assert manifest["target"] == "linux-x64"
    assert len(signature_path.read_bytes()) == 64

    smoke = _load_script("smoke_ecocorridor_release_bundle.py")
    verified = smoke.verify_signed_release_inventory(
        resources,
        public_key_path,
        expected_version="0.1.0",
        expected_source_commit="a" * 40,
        expected_target="linux-x64",
    )
    assert verified["source_commit_sha"] == "a" * 40

    worker.write_bytes(b"tampered worker")
    with pytest.raises(SystemExit, match="differs from its inventory"):
        smoke.verify_signed_release_inventory(
            resources,
            public_key_path,
            expected_version="0.1.0",
            expected_source_commit="a" * 40,
            expected_target="linux-x64",
        )


@pytest.mark.parametrize(
    "seed_file",
    [
        b"a" * 64,
        b"A" * 64 + b"\n",
        b"a" * 62 + b"\n",
        b"a" * 64 + b"\r\n",
        b"-----BEGIN " + b"PRIVATE KEY-----\nnot-a-seed\n-----END PRIVATE KEY-----\n",
    ],
)
def test_release_manifest_rejects_noncanonical_signing_seed(
    tmp_path: Path, seed_file: bytes
) -> None:
    resources = tmp_path / "release"
    resources.mkdir()
    executable = resources / "worker"
    executable.write_bytes(b"worker")
    key_path = tmp_path / "invalid.seed.hex"
    key_path.write_bytes(seed_file)
    key_path.chmod(0o600)
    completed = subprocess.run(
        [
            sys.executable,
            "scripts/create_ecocorridor_release_manifest.py",
            "--root",
            str(resources),
            "--output",
            str(resources / "release-manifest.json"),
            "--signature-output",
            str(resources / "release-manifest.sig"),
            "--public-key-output",
            str(tmp_path / "public.hex"),
            "--signing-key",
            str(key_path),
            "--application-version",
            "0.1.0",
            "--source-commit",
            "a" * 40,
            "--target",
            "linux-x64",
            "--executable",
            "worker",
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    assert completed.returncode != 0
    assert "canonical 32-byte Ed25519 seed" in completed.stderr


@pytest.mark.skipif(os.name == "nt", reason="POSIX private-key permission policy")
def test_release_manifest_rejects_group_or_world_accessible_signing_seed(
    tmp_path: Path,
) -> None:
    release_manifest = _load_script("create_ecocorridor_release_manifest.py")
    signing_key = SigningKey.generate()
    key_path = tmp_path / "release-key.seed.hex"
    key_path.write_text(signing_key.encode().hex() + "\n", encoding="ascii")
    key_path.chmod(0o640)

    with pytest.raises(SystemExit, match="owner-only POSIX permissions"):
        release_manifest.load_signing_key(key_path)

    key_path.chmod(0o600)
    assert release_manifest.load_signing_key(key_path).encode() == signing_key.encode()


def test_engine_manifest_helper_emits_worker_contract(tmp_path: Path) -> None:
    runtime = tmp_path / "engine-runtime"
    project = tmp_path / "julia-project"
    artifacts = tmp_path / "native-artifacts"
    runtime.mkdir()
    project.mkdir()
    artifacts.mkdir()
    (runtime / "runtime.bin").write_bytes(b"runtime")
    (artifacts / "solver.bin").write_bytes(b"native")
    committed = Path(__file__).resolve().parents[2] / "julia/EcoCorridorEngine/Manifest.toml"
    (project / "Manifest.toml").write_bytes(committed.read_bytes())
    wrapper = tmp_path / "wrapper.jl"
    parser_path = tmp_path / "parser.py"
    metrics = tmp_path / "metrics.py"
    executable = tmp_path / "ecocorridor-engine"
    wrapper.write_text("function julia_main()::Cint\n0\nend\n", encoding="utf-8")
    parser_path.write_text("# parser\n", encoding="utf-8")
    metrics.write_text("# metrics\n", encoding="utf-8")
    executable.write_bytes(b"packaged executable")
    output = tmp_path / "engine-manifest.json"

    subprocess.run(
        [
            sys.executable,
            "scripts/create_ecocorridor_engine_manifest.py",
            "--output",
            str(output),
            "--manifest-id",
            "release-test",
            "--executable",
            str(executable),
            "--julia-runtime",
            str(runtime),
            "--julia-project",
            str(project),
            "--native-artifacts",
            str(artifacts),
            "--wrapper",
            str(wrapper),
            "--parser",
            str(parser_path),
            "--metric-definitions",
            str(metrics),
            "--neighbor-rule",
            "EIGHT",
            "--resistance-average",
            "ARITHMETIC",
            "--platform",
            "test-target",
        ],
        check=True,
    )

    manifest = EngineManifest.model_validate_json(output.read_text(encoding="utf-8"))
    assert manifest.manifest_id == "release-test"
    assert manifest.platform == "test-target"
    assert manifest.circuitscape_version == "6.2.1"
    assert manifest.executable_sha256 == hashlib.sha256(executable.read_bytes()).hexdigest()


def test_tauri_release_overlay_is_fail_closed_and_target_specific() -> None:
    output = Path("apps/ecocorridor-desktop/src-tauri") / "test-release.generated.conf.json"
    public_key, _ = _tauri_updater_signature(
        SigningKey.generate(), artifact=b"probe", filename="probe.bin"
    )
    try:
        subprocess.run(
            [
                sys.executable,
                "scripts/configure_ecocorridor_tauri_release.py",
                "--output",
                str(output),
                "--updater-public-key",
                public_key,
                "--updater-endpoint",
                "https://github.com/ash0ts/gi-scenario-studio/releases/latest/download/latest.json",
                "--windows-thumbprint",
                "A" * 40,
                "--windows-timestamp-url",
                "https://timestamp.example.test",
            ],
            check=True,
        )
        config = json.loads(output.read_text(encoding="utf-8"))
        assert config["bundle"]["createUpdaterArtifacts"] is True
        assert config["bundle"]["resources"] == {"release-generated": "release"}
        assert config["bundle"]["windows"]["certificateThumbprint"] == "A" * 40
        assert config["plugins"]["updater"]["endpoints"][0].startswith("https://")
        assert config["plugins"]["updater"]["pubkey"] == public_key
    finally:
        output.unlink(missing_ok=True)


def test_tauri_release_overlay_rejects_fake_updater_key() -> None:
    output = Path("apps/ecocorridor-desktop/src-tauri") / "test-release.generated.conf.json"
    completed = subprocess.run(
        [
            sys.executable,
            "scripts/configure_ecocorridor_tauri_release.py",
            "--output",
            str(output),
            "--updater-public-key",
            "untrusted comment: minisign public key\nRWQTESTPUBLICKEY",
            "--updater-endpoint",
            "https://github.com/ash0ts/gi-scenario-studio/releases/latest/download/latest.json",
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    assert completed.returncode != 0
    assert "minisign" in completed.stderr
    output.unlink(missing_ok=True)


def test_update_manifest_requires_all_signed_targets(tmp_path: Path) -> None:
    assets = tmp_path / "assets"
    assets.mkdir()
    targets = (
        "EcoCorridor_v0.1.0_macos-arm64.app.tar.gz",
        "EcoCorridor_v0.1.0_macos-x64.app.tar.gz",
        "EcoCorridor_v0.1.0_windows-x64-setup.exe",
    )
    private_key = SigningKey.generate()
    public_key = ""
    for name in targets:
        artifact = b"installer"
        (assets / name).write_bytes(artifact)
        public_key, signature = _tauri_updater_signature(
            private_key, artifact=artifact, filename=name
        )
        (assets / f"{name}.sig").write_text(signature + "\n", encoding="utf-8")
    output = assets / "latest.json"
    subprocess.run(
        [
            sys.executable,
            "scripts/create_ecocorridor_update_manifest.py",
            "--assets",
            str(assets),
            "--output",
            str(output),
            "--repository",
            "ash0ts/gi-scenario-studio",
            "--tag",
            "v0.1.0",
            "--version",
            "v0.1.0",
            "--updater-public-key",
            public_key,
        ],
        check=True,
    )
    manifest = json.loads(output.read_text(encoding="utf-8"))
    assert manifest["version"] == "0.1.0"
    assert set(manifest["platforms"]) == {
        "darwin-aarch64",
        "darwin-x86_64",
        "windows-x86_64",
    }


def test_update_manifest_rejects_tampered_artifact_and_mismatched_public_key(
    tmp_path: Path,
) -> None:
    updater = _load_script("create_ecocorridor_update_manifest.py")
    artifact = tmp_path / "update.bin"
    artifact.write_bytes(b"signed installer")
    private_key = SigningKey.generate()
    public_key, signature = _tauri_updater_signature(
        private_key, artifact=artifact.read_bytes(), filename=artifact.name
    )

    updater.verify_tauri_minisign_signature(
        artifact,
        signature_container=signature,
        public_key_container=public_key,
    )
    artifact.write_bytes(b"tampered installer")
    with pytest.raises(ValueError, match="does not verify"):
        updater.verify_tauri_minisign_signature(
            artifact,
            signature_container=signature,
            public_key_container=public_key,
        )

    other_public_key, _ = _tauri_updater_signature(
        SigningKey.generate(), artifact=b"tampered installer", filename=artifact.name
    )
    with pytest.raises(ValueError, match="key ID"):
        updater.verify_tauri_minisign_signature(
            artifact,
            signature_container=signature,
            public_key_container=other_public_key,
        )


def test_update_manifest_rejects_version_drift_and_symlinked_signature(
    tmp_path: Path,
) -> None:
    assets = tmp_path / "assets"
    assets.mkdir()
    targets = (
        "EcoCorridor_v0.1.0_macos-arm64.app.tar.gz",
        "EcoCorridor_v0.1.0_macos-x64.app.tar.gz",
        "EcoCorridor_v0.1.0_windows-x64-setup.exe",
    )
    private_key = SigningKey.generate()
    public_key = ""
    for name in targets:
        artifact = b"installer"
        (assets / name).write_bytes(artifact)
        public_key, signature = _tauri_updater_signature(
            private_key, artifact=artifact, filename=name
        )
        (assets / f"{name}.sig").write_text(signature + "\n", encoding="utf-8")
    command = [
        sys.executable,
        "scripts/create_ecocorridor_update_manifest.py",
        "--assets",
        str(assets),
        "--output",
        str(assets / "latest.json"),
        "--repository",
        "ash0ts/gi-scenario-studio",
        "--tag",
        "v0.1.0",
        "--version",
        "0.2.0",
        "--updater-public-key",
        public_key,
    ]
    mismatched = subprocess.run(command, check=False, capture_output=True, text=True)
    assert mismatched.returncode != 0
    assert "must match" in mismatched.stderr

    external = tmp_path / "external.sig"
    external.write_text("signed-value\n", encoding="utf-8")
    signature = assets / f"{targets[0]}.sig"
    signature.unlink()
    signature.symlink_to(external)
    command[-3] = "v0.1.0"
    unsafe = subprocess.run(command, check=False, capture_output=True, text=True)
    assert unsafe.returncode != 0
    assert "signature is missing" in unsafe.stderr


def test_release_asset_collection_is_target_specific_and_hash_inventoried(
    tmp_path: Path,
) -> None:
    bundle = tmp_path / "bundle"
    release = tmp_path / "release"
    output = tmp_path / "collected"
    bundle.mkdir()
    release.mkdir()
    (bundle / "EcoCorridor.dmg").write_bytes(b"signed disk image")
    updater = bundle / "EcoCorridor.app.tar.gz"
    updater.write_bytes(b"signed updater")
    (bundle / "EcoCorridor.app.tar.gz.sig").write_text("signature\n", encoding="utf-8")
    for name in ("release-manifest.json", "release-manifest.sig", "engine-manifest.json"):
        (release / name).write_bytes(f"release {name}".encode())
    (release / "dependency-inventory.json").write_text(
        json.dumps(
            {
                "schema_version": "1.0",
                "application_id": "org.ecocorridor.scenariostudio",
                "application_version": "0.1.0",
                "source_commit_sha": "a" * 40,
                "target": "macos-arm64",
            }
        ),
        encoding="utf-8",
    )
    public_key = tmp_path / "resource-public-key.hex"
    public_key.write_text("a" * 64 + "\n", encoding="ascii")
    smoke = tmp_path / "offline-smoke.txt"
    smoke.write_text(
        "EcoCorridor staged worker and direct Circuitscape engine smoke passed.\n",
        encoding="utf-8",
    )
    engine_provenance = tmp_path / "engine-provenance.json"
    engine_provenance.write_text('{"attested":"pending"}\n', encoding="utf-8")
    health_receipts = []
    for index in range(2):
        receipt = tmp_path / f"installed-health-{index}.json"
        receipt.write_text(json.dumps({"health_run_id": f"run-{index}"}), encoding="utf-8")
        health_receipts.append(receipt)

    subprocess.run(
        [
            sys.executable,
            "scripts/collect_ecocorridor_release_assets.py",
            "--bundle-root",
            str(bundle),
            "--release-root",
            str(release),
            "--public-resource-key",
            str(public_key),
            "--smoke-report",
            str(smoke),
            "--engine-provenance-receipt",
            str(engine_provenance),
            "--installed-health-receipt",
            str(health_receipts[0]),
            "--installed-health-receipt",
            str(health_receipts[1]),
            "--output",
            str(output),
            "--target",
            "macos-arm64",
            "--version",
            "v0.1.0",
        ],
        check=True,
    )
    asset_manifest = next(output.glob("*.asset-manifest.json"))
    payload = json.loads(asset_manifest.read_text(encoding="utf-8"))
    assert payload["target"] == "macos-arm64"
    assert payload["version"] == "v0.1.0"
    assert all(item["bytes"] > 0 and len(item["sha256"]) == 64 for item in payload["assets"])
    assert any(item["role"] == "target-dependency-inventory" for item in payload["assets"])
    assert any(item["role"] == "attested-engine-provenance" for item in payload["assets"])
    assert sum(item["role"] == "installed-host-health" for item in payload["assets"]) == 2


def test_cyclonedx_inventory_covers_all_ecosystems(tmp_path: Path) -> None:
    output = tmp_path / "sbom.json"
    subprocess.run(
        [
            sys.executable,
            "scripts/create_ecocorridor_sbom.py",
            "--output",
            str(output),
            "--version",
            "0.1.0",
        ],
        check=True,
    )
    payload = json.loads(output.read_text(encoding="utf-8"))
    ecosystems = {
        property_["value"]
        for component in payload["components"]
        for property_ in component["properties"]
        if property_["name"] == "org.ecocorridor.package.ecosystem"
    }
    assert {"cargo", "generic", "julia", "npm", "pypi"}.issubset(ecosystems)
    inventory = {
        item["name"] for item in payload["components"] if item["purl"].startswith("pkg:npm/")
    }
    assert {"vite", "vitest", "axe-core", "@playwright/test"} <= inventory
    assert any(
        component["name"] == "Circuitscape" and component["version"] == "6.2.1"
        for component in payload["components"]
    )


def test_full_release_sbom_requires_and_covers_each_native_target(tmp_path: Path) -> None:
    inventories = tmp_path / "native"
    inventories.mkdir()
    for target in ("macos-arm64", "macos-x64", "windows-x64"):
        (inventories / f"{target}.dependency-inventory.json").write_text(
            json.dumps(
                {
                    "schema_version": "1.0",
                    "application_id": "org.ecocorridor.scenariostudio",
                    "target": target,
                    "python_version": "3.12.11",
                    "gdal_version": "3.10.3",
                    "pyogrio_gdal_version": "3.11.4",
                    "proj_version": "9.6.0",
                    "geos_version": "3.13.1",
                    "python_packages": {
                        "geopandas": "1.1.4",
                        "numpy": "2.4.1",
                        "pydantic": "2.13.4",
                        "pyogrio": "0.13.0",
                        "pyinstaller": "6.16.0",
                        "rasterio": "1.5.0",
                        "scikit-learn": "1.9.0",
                        "scipy": "1.18.0",
                        "shapely": "2.1.2",
                        "wandb": "0.28.1",
                        "weave": "0.53.4",
                    },
                }
            ),
            encoding="utf-8",
        )
    output = tmp_path / "full-release-sbom.json"
    subprocess.run(
        [
            sys.executable,
            "scripts/create_ecocorridor_sbom.py",
            "--output",
            str(output),
            "--version",
            "0.1.0",
            "--native-inventory-directory",
            str(inventories),
        ],
        check=True,
    )
    payload = json.loads(output.read_text(encoding="utf-8"))
    native = {(item["name"], item["version"]) for item in payload["components"]}
    assert {
        ("GDAL", "3.10.3"),
        ("GDAL", "3.11.4"),
        ("PROJ", "9.6.0"),
        ("GEOS", "3.13.1"),
    } <= native

    (inventories / "windows-x64.dependency-inventory.json").unlink()
    completed = subprocess.run(
        [
            sys.executable,
            "scripts/create_ecocorridor_sbom.py",
            "--output",
            str(output),
            "--version",
            "0.1.0",
            "--native-inventory-directory",
            str(inventories),
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    assert completed.returncode != 0
    assert "all three target" in completed.stderr


def test_installed_host_health_receipts_require_two_real_restart_launches(
    tmp_path: Path,
) -> None:
    validator = _load_script("validate_ecocorridor_installed_health.py")

    def payload(run_id: str) -> dict[str, object]:
        return {
            "schema_version": "ecocorridor-installed-host-health/v1.0",
            "health_run_id": run_id,
            "application_id": "org.ecocorridor.scenariostudio",
            "application_version": "0.1.0",
            "source_commit_sha": "a" * 40,
            "release_target": "macos-arm64",
            "release_manifest_sha256": "b" * 64,
            "release_manifest_verified": True,
            "worker_started": True,
            "system_ping": {
                "api_version": "1.0",
                "schema_version": "1.0",
                "engine_configured": True,
                "method_count": 4,
            },
            "guided_open": {
                "state": "VERIFIED_FIXTURE_REPLAY",
                "evidence_manifest_sha256": "c" * 64,
            },
            "keychain": {
                "write_succeeded": True,
                "exact_read_succeeded": True,
                "delete_succeeded": True,
                "post_delete_absent": True,
            },
        }

    receipts = []
    for index in range(2):
        path = tmp_path / f"receipt-{index}.json"
        path.write_text(json.dumps(payload(f"run-{index}")), encoding="utf-8")
        receipts.append(
            validator.load_receipt(
                path,
                expected_version="0.1.0",
                expected_source_commit="a" * 40,
                expected_target="macos-arm64",
            )
        )
    validator.validate_restart(receipts)
    receipts[1]["health_run_id"] = receipts[0]["health_run_id"]
    with pytest.raises(ValueError, match="distinct native host launches"):
        validator.validate_restart(receipts)

    incomplete = payload("run-incomplete")
    incomplete["keychain"]["post_delete_absent"] = False
    incomplete_path = tmp_path / "incomplete-keychain.json"
    incomplete_path.write_text(json.dumps(incomplete), encoding="utf-8")
    with pytest.raises(ValueError, match="isolated keychain roundtrip"):
        validator.load_receipt(
            incomplete_path,
            expected_version="0.1.0",
            expected_source_commit="a" * 40,
            expected_target="macos-arm64",
        )

    leaking = payload("run-leaking")
    leaking["keychain"]["account"] = "must-not-appear"
    leaking_path = tmp_path / "leaking-keychain.json"
    leaking_path.write_text(json.dumps(leaking), encoding="utf-8")
    with pytest.raises(ValueError, match="prohibited sensitive field"):
        validator.load_receipt(
            leaking_path,
            expected_version="0.1.0",
            expected_source_commit="a" * 40,
            expected_target="macos-arm64",
        )


def test_installed_host_health_receipt_rejects_non_authoritative_ping(tmp_path: Path) -> None:
    validator = _load_script("validate_ecocorridor_installed_health.py")
    path = tmp_path / "receipt.json"
    path.write_text(
        json.dumps(
            {
                "schema_version": "ecocorridor-installed-host-health/v1.0",
                "health_run_id": "run-1",
                "application_id": "org.ecocorridor.scenariostudio",
                "application_version": "0.1.0",
                "source_commit_sha": "a" * 40,
                "release_target": "windows-x64",
                "release_manifest_sha256": "b" * 64,
                "release_manifest_verified": True,
                "worker_started": True,
                "system_ping": {
                    "api_version": "1.0",
                    "schema_version": "1.0",
                    "engine_configured": False,
                    "method_count": 4,
                },
                "guided_open": {
                    "state": "VERIFIED_FIXTURE_REPLAY",
                    "evidence_manifest_sha256": "c" * 64,
                },
                "keychain": {
                    "write_succeeded": True,
                    "exact_read_succeeded": True,
                    "delete_succeeded": True,
                    "post_delete_absent": True,
                },
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="authoritative engine-backed ping"):
        validator.load_receipt(
            path,
            expected_version="0.1.0",
            expected_source_commit="a" * 40,
            expected_target="windows-x64",
        )

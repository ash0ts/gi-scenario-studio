from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest


@pytest.fixture(scope="module")
def installer() -> ModuleType:
    path = Path(__file__).resolve().parents[2] / "scripts/provision_ecocorridor_julia.py"
    spec = importlib.util.spec_from_file_location("provision_ecocorridor_julia", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_download_checks_content_even_when_curl_succeeds(
    installer: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(subprocess, "check_output", lambda *args, **kwargs: b"wrong data")
    with pytest.raises(ValueError, match="SHA-256"):
        installer.download("https://example.invalid/test", "0" * 64)


@pytest.mark.parametrize("target", ["FreeBSD\nx86_64", "Linux\ni686", "NT\naarch64"])
def test_unknown_targets_fail_before_copy(
    installer: ModuleType,
    target: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    destination = tmp_path / "patched"
    monkeypatch.setattr(
        subprocess, "check_output", lambda *args, **kwargs: f"{tmp_path}/source\n{target}\n"
    )
    with pytest.raises(ValueError, match="Unsupported Julia target"):
        installer.provision(destination)
    assert not destination.exists()


def test_existing_prefix_is_untouched(
    installer: ModuleType,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(subprocess, "check_output", lambda *args, **kwargs: pytest.fail("probe"))
    with pytest.raises(FileExistsError, match="fresh"):
        installer.provision(tmp_path)


def test_failed_native_verification_never_publishes_a_path(
    installer: ModuleType,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    paths = tmp_path / "github-path"
    paths.write_text("prior\n", encoding="utf-8")
    source = tmp_path / "julia"
    source.mkdir()
    monkeypatch.setenv("GITHUB_PATH", str(paths))
    monkeypatch.setattr(sys, "argv", ["provision", "--output", str(tmp_path / "patched")])
    monkeypatch.setattr(
        subprocess, "check_output", lambda *args, **kwargs: f"{source}\nLinux\nx86_64"
    )
    monkeypatch.setattr(installer, "install_libraries", lambda *args: [])

    def reject(cmd: list[str], *, check: bool) -> None:
        assert check
        assert installer.VERIFY in cmd
        raise subprocess.CalledProcessError(1, cmd)

    monkeypatch.setattr(subprocess, "run", reject)
    with pytest.raises(subprocess.CalledProcessError):
        installer.main()
    assert paths.read_text(encoding="utf-8") == "prior\n"

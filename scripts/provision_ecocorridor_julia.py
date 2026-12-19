"""Backport Julia's binary dependency fixes into a private 1.13.5 installation.

Pkg cannot update bundled libraries. Use the registered JLL binary archives,
their artifact indexes and Julia's matching stdlib descriptors. Keep the 1.13
loader code. Remove this step when a stable Julia ships both patched libraries.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import os
import shutil
import subprocess
import tarfile
import tomllib
from pathlib import Path

# Julia's release-1.14 backports. Only the two Project.toml descriptors are
# portable to 1.13; their wrappers already load the same native ABIs.
JULIA_REVISION = "98e26cdb72c1685fbbdc2bc82b68ac343de1c73e"
# JLL version, SHA-256 of Julia's Project.toml, SHA-256 of the corresponding
# JuliaBinaryWrappers Artifacts.toml. Each index pins the native payload by SHA-256.
BACKPORTS = {
    "LibGit2": (
        "1.9.8",
        "2253a0c73f3c6fe4cc3eb618a31fd85579c380d9e7a8ce2a7689f162d7f65b24",
        "7cacbc4fac4e9c6724464ec78db31402079e063cf03cbcfd0ba6b857134fc9ce",
    ),
    "OpenSSL": (
        "3.5.1001",
        "83044b2573ec13bba31c59c129f8a0761fc7d9191b83b557ffd3b86980ddd8b4",
        "51c2148b1e2f42d0bbaf9e97c026648a64b283c6d312c33da686e15b91622ed0",
    ),
}
LIBRARIES = {
    "Linux": ("libgit2.so.1.9.8", "libcrypto.so.3", "libssl.so.3"),
    "Darwin": ("libgit2.1.9.8.dylib", "libcrypto.3.dylib", "libssl.3.dylib"),
    "NT": ("libgit2.dll", "libcrypto-3-x64.dll", "libssl-3-x64.dll"),
}
JULIA_FLAGS = ["--startup-file=no", "--history-file=no", "-e"]
VERIFY = """
using LibGit2, LibGit2_jll, OpenSSL_jll, SHA
@assert VERSION == v"1.13.5"
@assert pkgversion(LibGit2_jll) == v"1.9.8+0" && LibGit2.version() == v"1.9.8"
# The 3.5.1001 JLL rebuild of OpenSSL 3.5.10 fixes Windows packaging.
@assert pkgversion(OpenSSL_jll) == v"3.5.1001+0"
version = unsafe_string(ccall((:OpenSSL_version, OpenSSL_jll.libcrypto), Cstring, (Cint,), 0))
@assert startswith(version, "OpenSSL 3.5.10 ")
for (i, loaded) in enumerate((LibGit2_jll.libgit2_path, OpenSSL_jll.libcrypto_path,
                               OpenSSL_jll.libssl_path))
    @assert realpath(loaded) == realpath(ARGS[2*i-1])
    @assert bytes2hex(open(sha256, loaded)) == ARGS[2*i]
end
println("Verified loaded libgit2 ", LibGit2.version(), " and ", version)
"""


def download(url: str, expected: str) -> bytes:
    data = subprocess.check_output(
        [
            "curl",
            "--disable",
            "--fail",
            "--silent",
            "--show-error",
            "--location",
            "--proto",
            "=https",
            "--proto-redir",
            "=https",
            "--tlsv1.2",
            "--max-time",
            "60",
            "--max-filesize",
            "8388608",
            "--retry",
            "2",
            url,
        ],
        timeout=195,
    )
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"SHA-256 mismatch for {url}")
    return data


def install_libraries(root: Path, os_name: str, arch: str, name: str) -> list[str]:
    version, project_sha, index_sha = BACKPORTS[name]
    wrapper = f"{name}_jll"
    raw = "https://raw.githubusercontent.com"
    project = download(
        f"{raw}/JuliaLang/julia/{JULIA_REVISION}/stdlib/{wrapper}/Project.toml", project_sha
    )
    index = download(
        f"{raw}/JuliaBinaryWrappers/{wrapper}.jl/{name}-v{version}+0/Artifacts.toml", index_sha
    )
    platform = {"Linux": "linux", "Darwin": "macos", "NT": "windows"}[os_name]
    [artifact] = [
        entry
        for entry in tomllib.loads(index.decode())[name]
        if entry["arch"] == arch
        and entry["os"] == platform
        and entry.get("libc", "glibc") == "glibc"
        and "sanitize" not in entry
    ]
    [source] = artifact["download"]
    payload = download(source["url"], source["sha256"])
    windows = os_name == "NT"
    destination = root / ("bin" if windows else "lib/julia")
    stdlib = root / "share/julia/stdlib/v1.13" / wrapper
    if any(not path.resolve().is_relative_to(root) for path in (stdlib, destination)):
        raise ValueError("Expected the Julia stdlib and native files inside the copied prefix")
    paths = LIBRARIES[os_name]
    checks = []
    with tarfile.open(fileobj=io.BytesIO(payload), mode="r:gz") as archive:
        for filename in paths[:1] if name == "LibGit2" else paths[1:]:
            member = archive.getmember(("bin/" if windows else "lib/") + filename)
            if not member.isfile() or member.size > 16 * 1024 * 1024:
                raise ValueError(f"Invalid binary archive entry for {filename}")
            library = destination / filename
            if name == "LibGit2" and not windows:
                (destination / filename.replace("1.9.8", "1.9.7")).unlink()
                link = destination / filename.replace("1.9.8", "1.9")
                link.unlink()
                link.symlink_to(filename)
            else:
                library.unlink()
            with archive.extractfile(member) as stream, library.open("xb") as target:
                shutil.copyfileobj(stream, target)
            library.chmod(0o755)
            if os_name == "Darwin":
                subprocess.run(["codesign", "--force", "--sign", "-", library], check=True)
            checks.extend([str(library), hashlib.sha256(library.read_bytes()).hexdigest()])
    for filename, data in (("StdlibArtifacts.toml", index), ("Project.toml", project)):
        file = stdlib / filename
        if file.is_symlink():
            raise ValueError(f"Unexpected symlink for {file}")
        file.write_bytes(data)
    return checks


def provision(output: Path) -> Path:
    if output.exists() or output.is_symlink():
        raise FileExistsError(f"A fresh Julia output directory is required: {output}")
    output = output.resolve()
    source, os_name, arch = subprocess.check_output(
        [
            "julia",
            *JULIA_FLAGS,
            (
                'VERSION == v"1.13.5" || error("Expected Julia 1.13.5"); '
                "println(dirname(Sys.BINDIR)); println(Sys.KERNEL); println(Sys.ARCH)"
            ),
        ],
        text=True,
    ).splitlines()
    if (
        os_name not in LIBRARIES
        or arch not in ("x86_64", "aarch64")
        or (os_name == "NT" and arch != "x86_64")
    ):
        raise ValueError(f"Unsupported Julia target {os_name}/{arch}")
    if output.is_relative_to(Path(source).resolve()):
        raise ValueError("Use a destination outside the Julia installation")
    shutil.copytree(source, output, symlinks=True)
    checks = []
    for name in BACKPORTS:
        checks.extend(install_libraries(output, os_name, arch, name))
    binary = output / "bin" / ("julia.exe" if os_name == "NT" else "julia")
    subprocess.run([binary, *JULIA_FLAGS, VERIFY, *checks], check=True)
    return binary.parent


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    bindir = provision(args.output)
    if "GITHUB_PATH" in os.environ:
        with Path(os.environ["GITHUB_PATH"]).open("a", encoding="utf-8") as paths:
            print(bindir, file=paths)
    print(f"Patched Julia binaries in {bindir}")


if __name__ == "__main__":
    main()

using Pkg
using LibGit2, LibGit2_jll, OpenSSL_jll
using UUIDs

VERSION == v"1.13.5" || error("EcoCorridor releases require Julia 1.13.5; found $(VERSION)")
isfile(joinpath(@__DIR__, "..", "Manifest.toml")) || error("Manifest.toml is required")

pkgversion(LibGit2_jll) == v"1.9.8+0" && LibGit2.version() == v"1.9.8" &&
    pkgversion(OpenSSL_jll) == v"3.5.1001+0" ||
    error("Use scripts/provision_ecocorridor_julia.py to provision the reviewed Julia libraries")

crypto_version = unsafe_string(
    ccall((:OpenSSL_version, OpenSSL_jll.libcrypto), Cstring, (Cint,), 0)
)
startswith(crypto_version, "OpenSSL 3.5.10 ") ||
    error("Loaded an unexpected OpenSSL library: $crypto_version")

dependencies = Pkg.dependencies()
for wrapper in (LibGit2_jll, OpenSSL_jll)
    dependencies[Base.PkgId(wrapper).uuid].version == pkgversion(wrapper) ||
        error("Julia library version differs from the engine lock: $(wrapper)")
end
circuitscape_uuid = UUID("2b7a1792-8151-5239-925d-e2b8fdfa3201")
circuitscape = get(dependencies, circuitscape_uuid, nothing)
circuitscape === nothing && error("The registered Circuitscape package UUID is absent")
circuitscape.name == "Circuitscape" ||
    error("The registered Circuitscape UUID resolved to $(circuitscape.name)")
circuitscape.version == v"6.2.1" ||
    error("Circuitscape 6.2.1 is required; resolved $(circuitscape.version)")
circuitscape.is_tracking_path && error("Circuitscape path tracking is forbidden")
circuitscape.is_tracking_repo && error("Circuitscape repository tracking is forbidden")
reviewed_tree = "e1ee6b01bf9c0587164d50452de3d4c5c312743f"
circuitscape.tree_hash !== nothing || error("Circuitscape registry tree hash is absent")
string(circuitscape.tree_hash) == reviewed_tree ||
    error("Circuitscape registry tree hash is not the reviewed source tree")

# Load package code only after its registered identity and source tree pass.
using Circuitscape
loaded_version = pkgversion(Circuitscape)
loaded_version == circuitscape.version ||
    error("Resolved Circuitscape $(circuitscape.version), but loaded $(loaded_version)")

println("Verified Julia 1.13.5 and loaded Circuitscape $(loaded_version)")

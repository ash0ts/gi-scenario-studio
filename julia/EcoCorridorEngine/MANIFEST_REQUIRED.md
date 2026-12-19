# Release manifest gate

`Manifest.toml` is committed from a genuine Julia **1.13.5** resolution. It
pins Circuitscape **6.2.1** at registered UUID
`2b7a1792-8151-5239-925d-e2b8fdfa3201` and reviewed registry tree
`e1ee6b01bf9c0587164d50452de3d4c5c312743f`. Do not hand-edit it or substitute
a path/repository-tracked package with matching version text.

The Python packaging entry gate in
`scripts/create_ecocorridor_engine_manifest.py` and the release workflows refuse
to build a professional engine bundle while `Manifest.toml` is absent or
resolves a different UUID, version, source tree, or tracking mode. The strict
gate lives outside the archived direct-run protocol parser so a packaging-policy
change cannot masquerade as freshly executed Ridgeway solver evidence. The Julia
verifier checks the same package identity before loading Circuitscape code.

## Prepare the runtime

Start at the repository root with the official Julia 1.13.5 on PATH, Python
3.11 or newer, and curl. Provision a **new** private prefix. The script leaves
the original installation untouched. On Windows use the new prefix's `bin`
directory on PATH in PowerShell.

```bash
python3 scripts/provision_ecocorridor_julia.py --output .toolchains/ecocorridor-julia
export PATH="$PWD/.toolchains/ecocorridor-julia/bin:$PATH"
export JULIA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export JULIA_DEPOT_PATH="$PWD/.julia-depot:"
julia --startup-file=no --project=julia/EcoCorridorEngine -e 'using Pkg; Pkg.instantiate()'
julia --startup-file=no --project=julia/EcoCorridorEngine julia/EcoCorridorEngine/scripts/verify_manifest.jl
julia --startup-file=no --project=julia/EcoCorridorEngine julia/EcoCorridorEngine/test/runtests.jl
```

Pkg cannot upgrade the bundled libraries on this runtime. The provisioner
checks the Julia project descriptors, JuliaBinaryWrappers indexes and platform
archives by SHA-256. It installs LibGit2_jll 1.9.8+0 and OpenSSL_jll 3.5.1001+0
into the private copy and verifies the loaded binaries by path, digest and
version. The OpenSSL rebuild still reports OpenSSL 3.5.10. Remove this step
when a stable Julia distribution ships both fixes, then regenerate the lock
and verify native loading across the release matrix.

New runs use Circuitscape 6.2.1 with plain ASCII current maps. The retained
5.17.1 study has its own pinned input identities. Never substitute the older
solver or its configuration during a new run.

Any legitimate dependency update requires a new resolved manifest, complete
vulnerability review, direct-engine tests, package rebuild, and fresh Ridgeway
producer evidence. `Pkg.resolve()` is not part of release execution because it
may rewrite the reviewed dependency graph.

# Full-release gates

The repository distinguishes implemented source, locally verified behavior,
CI evidence, and external release evidence. A missing external prerequisite is
a blocker, not an invitation to weaken policy.

## Current disposition

**The full practitioner release remains blocked.** The local replay verifies
the original Circuitscape 5.17.1 study by its exact archive and manifest
digests. New direct runs require Circuitscape 6.2.1. A fresh reference and
protected producer comparison, platform packaging and signing, provider
evaluation and practitioner acceptance are still required.

| Evidence area | Current state |
|---|---|
| Ridgeway 1,536 matrix and 60 map jobs | The original archive `a0dc6b763347…` remains the checksum-pinned, local 5.17.1 reference. |
| Ridgeway execution provenance | After green Eco CI, the protected producer must run all 1,596 jobs, publish an immutable artifact and pass the full metric and raster comparison. |
| Ecological asset classification | Synthetic CC0 assets, including the manifest-bound local-reference trust record, are checksum- and relationship-checked; protected producer trust remains a separate unsatisfied gate |
| Display and redacted story evidence | Source gate implemented: Decision Board and Scenario Detail re-verify authoritative selected/baseline direct-run chains, Decision Board reducers and dispositions reconcile to those verified primitives, and the shared synthetic story carries claim/run/artifact/QA links while excluding raster cells and private data; protected producer provenance remains separately required |
| Adaptive search | Current v1.1 direct evidence can be fail-closed derived into separately versioned v2 tables, but no current campaign or immutable W&B pin exists; the historical campaign failed and remains `HISTORICAL_BENCHMARK_ONLY` / production `PROHIBITED`, so production remains scrambled Sobol |
| Julia dependency vulnerability policy | Scan the 1.13.5 manifest with its patched LibGit2 and OpenSSL artifacts. Require zero findings and current scanner evidence. |
| Python release dependency policy | PyNaCl 1.6.2 signs release assets. Weave resolves cryptography 50.0.2 and the Intel Mac target needs a compatible audited wheel. |
| Branch CI and target packaging | Release requires successful same-commit source workflows and installed-target evidence. A skipped PR build provides no packaging evidence. |
| W&B Restricted integration | Blocked pending a supported authoritative scope resolver and invited service account |
| Provider-backed Weave assistant evaluation | Native Agents adapter, bounded Review Brief tools, deterministic validators, 14-case × three-method campaign, immutable artifact verifier, claim-bound animation renderer, and append-only historical Report publisher are implemented; blocked pending approved provider/W&B configuration, a real protected campaign on `main`, exact Agents trace readback, Report publication, and practitioner usefulness evidence |
| Signed installers and update metadata | Blocked pending Apple and Windows signing channels |
| Windows Ridgeway evidence production | Blocked: the release-evidence runner requires confirmed-empty POSIX process groups; a Windows producer requires native Job Object ownership and active-process verification |
| Public replay deployment | Blocked pending GitHub Pages enablement and deployment |
| Immutable GitHub publication | Blocked pending repository release immutability, an active no-bypass all-tag update/deletion ruleset, and an admin-read policy token |
| Practitioner acceptance | Blocked pending six representative participants and a 5/6 pass result |

## Executable gates

On pull requests, the packaged worker smoke runs once the Julia vulnerability and
workflow checks pass, unless the entire change is under `docs/`. Missing diff
history keeps the build enabled. The source tests and both checks run independently.
Merge groups and manual runs always request the full smoke, even if a prerequisite
fails. Its success cannot override a failed policy check.

- Complete GI regression lock and schema/fixture/result checks.
- Scenario-platform atomicity, crash recovery, idempotency, cache, and security
  tests.
- Eco contract, raster/grid, mutation, decision, evidence, export, and RPC
  tests.
- Adversarial rule-coverage tests proving that every target scenario and
  included focal pair is governed by a required target rule before comparison
  or professional export, plus retained-criterion UI tests for exact scope,
  stable identity, Undo, and edits made during an in-flight save.
- Julia/Circuitscape official fixtures plus hand-calculated series/parallel
  landscapes using the packaged resource.
- Worker-to-packaged-engine smoke tests on each target. The frozen worker must
  exact-match the locked professional runtime inventory and prove offline,
  credential-free Pydantic, Sobol, ExtraTrees, W&B Table/Artifact, and Weave
  tracing capabilities from isolated temporary directories. It must also
  perform the real local email, North American phone, U.S. Social Security
  number, sensitive-key, credential, bearer-token, and local-path
  transformation with DNS disabled; importing a callable redaction hook is not
  sufficient evidence. Configured sensitive-location terms and coordinates are
  covered by the separate EcoCorridor policy layer. This bounded control does
  not claim to infer every name, place, or other possible personal identifier.
- CI compares the Sobol direction table inside the frozen Python worker with
  the locked SciPy data before compiling the Julia engine. This inspects the
  archive without running it. The signed bundle smoke still requires a silent
  worker and two Sobol points in opposite halves of each coordinate. A missing
  table can yield duplicate points even when the worker exits successfully.
- POSIX direct-evidence jobs must prove the complete isolated process group is
  absent after natural exit or bounded termination. A direct-child return code,
  PID-only check, sent signal, or unverified `taskkill` result cannot make a run
  reportable or authorize restart recovery. Windows release production remains
  blocked until a launcher-created native Job Object proves active-process zero
  across every exit path.
- Detached Ed25519 verification of the exact packaged resource tree before
  any smoke execution. The signed inventory binds the application version,
  exact source commit, and target; installed-app smoke repeats that check.
- Each installed native host is launched twice in a release-only health mode.
  Every launch starts the signed bundled worker, validates its authoritative
  ping and verified Ridgeway replay, and exercises the Eco keychain service
  with a fresh UUID account and random non-production value. The value is read
  back exactly, deleted, and confirmed absent; every failure path attempts
  cleanup and zeroizes in-memory values. Receipts contain only dispositions,
  never the temporary account or value.
- React type, unit, axe, keyboard, reduced-motion, compact, 200% zoom, and
  screenshot tests.
- Rust format, clippy, tests, path containment, keychain separation, resource
  hashing, and RPC allowlist tests.
- Actionlint, OSV, secret boundary, ecological-data manifest, license, and SBOM
  checks.
- A separate target-only Julia `Manifest.toml` scan using an immutable Trivy
  Action commit and exact scanner version. CI fetches current vulnerability
  data without cache, retains its database metadata and JSON report, rejects a
  database older than 48 hours or an unsupported/broadened scan, and fails on
  every reported severity. The protected release prerequisites repeat the
  scan with a newly downloaded database.
- W&B hash roundtrip/offline/expiry/quota checks and deterministic Weave
  evaluations in protected environments.
- Full-inventory oversize-plan tests covering deterministic byte accounting,
  plan staleness, immutable and restart-idempotent reviewer approval,
  producer-atomic approval/outbox writes, W&B audit projection, desktop
  acknowledgement, invariant pre/post approval digest and byte total through
  the bounded audit-projection reservation, per-envelope operational-metadata
  bounds, merged-batch framing, exact outbox-member authorization under a
  concurrent producer commit, strict worker/renderer receipt parity, and
  authoritative scope revalidation immediately before an online upload.
- Search evaluation across three fixed landscapes and ten seeds before an ML
  proposer can displace Sobol.

## External gates

- The Intel Mac installer requires a reviewed CPython 3.12 wheel for
  `cryptography`. [Upstream removed Intel Mac support in 49.0.0](https://cryptography.io/en/latest/changelog/#v49-0-0).
  Keep the release target and Weave dependency intact. The uv configuration
  blocks implicit source builds for this dependency.
- Complete PyNaCl signature, manifest, packaging, and installed-application
  verification. The protected secret
  `ECOCORRIDOR_RESOURCE_SIGNING_SEED_HEX` must contain exactly 64 lowercase
  hexadecimal characters encoding one 32-byte Ed25519 seed. The workflow
  materializes one trailing line feed without logging the value; PEM, base64,
  uppercase, expanded private-key, and whitespace variants fail closed.
- Regenerate the engine manifest, packaged engine,
  Ridgeway fixtures, direct evidence, hashes, and differential acceptance
  evidence. Hand-editing the Julia Manifest or suppressing findings is not a
  release path.
- A successful run of the protected
  `.github/workflows/ecocorridor-ridgeway-evidence.yml` workflow on the exact
  release commit. It first requires a green same-commit Eco CI run, then starts
  with an empty evidence directory, executes all 1,536 matrix and 60 map jobs,
  semantically verifies both packages, and compares every pair metric and every
  retained current-raster cell within the declared absolute/relative
  tolerances. The artifact embeds the independently resolvable run attempt,
  workflow ref/SHA, complete producer package, differential, and an attestation
  binding the committed and producer archive hashes. The local v1.2 packager proves
  artifact completeness, hashes, reviewed source identity, model semantics,
  focal-pair values, map/matrix coherence, and QA; by itself it is not a
  cryptographic attestation that a particular operating-system process emitted
  those bytes.
- The protected producer is POSIX-only until the Windows Job Object boundary is
  implemented and independently tested. Pages and signed release must resolve
  the exact successful protected run, attempt, workflow identity, head SHA,
  immutable artifact ID, and server-reported digest. A local package—even one
  whose values and hashes are internally consistent—cannot satisfy this gate.
- A documented authoritative W&B `Restricted` project-scope resolver.
- An explicitly invited service account and protected W&B environment.
- Separate provider credential and passing traced assistant evaluation.
- Apple signing/notarization and Windows code-signing credentials.
- GitHub Pages enablement for the manifest-approved public replay.
- GitHub immutable releases enabled, an active no-bypass tag ruleset covering
  all tags with update and deletion restrictions, its exact ruleset ID, and a
  protected admin-read token that can query both policies. Configure the
  protected Environment secret `ECOCORRIDOR_RELEASE_POLICY_TOKEN` and variable
  `ECOCORRIDOR_RELEASE_TAG_RULESET_ID`; the workflow never enables or edits
  repository policy itself. See GitHub's
  [immutable-release API](https://docs.github.com/en/rest/repos/repos#check-if-immutable-releases-are-enabled-for-a-repository)
  and [draft-first publication guidance](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository#creating-a-release).
- Six representative DOT/wildlife practitioners, with at least five completing
  the declared comprehension tasks without coaching under the
  [practitioner acceptance protocol](practitioner-acceptance.md).

## Release evidence

Each target release publishes signed installers/update metadata, SHA-256
checksums, CycloneDX SBOM, third-party notices, Julia/Circuitscape/GDAL
inventory, benchmark digests, W&B release-gate report, screenshots, offline
installed smoke-test results, and the redacted assistant evaluation records,
signed rating envelope, detached signature, public verification key, three
assistant-stage provenance records, and exact Eco CI, general CI, protected
Ridgeway producer, and Pages
provenance. Until those artifacts exist, documentation must say “source
implementation” rather than “signed practitioner release.”

The final release retains both complete Ridgeway packages: the committed
reference archive/projection/trust record and the independently executed
producer archive/projection/trust record. The protected differential and
attestation bind both manifest and archive hashes. The expiring Actions artifact
is therefore not the sole long-term copy needed to reproduce the comparison.

The protected release also requires a successful, manually dispatched
`EcoCorridor CI` run on `main` whose head SHA exactly matches the release
commit. Branch protection or a green run for another commit is not substituted
for this evidence. The release resolves the exact `.github/workflows/ecocorridor-ci.yml`
and `.github/workflows/ci.yml` REST records, including workflow ID and run
attempt; a matching display name is not evidence. Pages is manually dispatched
with the exact protected Ridgeway run ID, independently downloads that immutable
artifact, and rechecks the complete differential before building. It cannot
deploy on a source push alone. The Pages prerequisite is then bound to
`.github/workflows/ecocorridor-pages.yml` and release downloads only
the selected immutable artifact ID with a verified server-reported digest. The
Pages archive contains a producer identity created before upload; release
validation extracts it from the tar and matches its run attempt, workflow ref,
workflow SHA, and head SHA to the REST record. All
four normalized provenance records ship with the release. Each target publishes
its signed Python, GDAL, PROJ, GEOS, Julia, and Circuitscape inventory, and those
three inventories are inputs to the final CycloneDX SBOM.

The protected release workflow accepts practitioner acceptance as signed
external evidence. Assistant evidence comes from two ordered protected runs on
the exact release commit: stage one generates immutable provider/Weave case
records without ratings, and stage two resolves that exact successful Actions
run and binds later signed practitioner feedback without rerunning the provider.
The payloads enter stage two through protected Environment secrets; URLs and
credentials are never persistent workflow-dispatch inputs. Every boundary binds
the exact workflow path/ID, run attempt, artifact ID, and server-reported digest.
Because GitHub's artifact REST object does not itself expose run attempt, each
producer embeds a strict identity record before upload; consumers validate that
record after immutable-ID download. A stale artifact from an earlier rerun
attempt therefore cannot inherit the latest attempt's provenance.
Ratings supplied before the answers exist and a W&B/Weave transport probe are
never accepted as an assistant-quality evaluation. Published release tags and
signed assets are immutable rather than overwritten on a rerun. Publication
first verifies GitHub's authoritative immutable-release endpoint and an active
no-bypass all-tag update/deletion ruleset. It resolves an existing lightweight
tag or atomically creates one at the exact release commit, rejects annotated or
mismatched tags, and uses `--verify-tag`. Assets upload to a draft; their exact
names, byte sizes, and server-reported SHA-256 digests must match the local
manifest with no omissions or extras. The workflow rechecks policy and tag
identity immediately before publication, publishes the verified draft, then
requires the live release to report `immutable=true` and repeats the exact asset
and tag checks. `gh release --target` is not trusted to repair or override an
existing tag.

Provider-backed assistant evidence must include the pinned local and Weave
dataset identities, raw per-case records and Merkle root, evaluation URL and
call ID, 100% deterministic numeric/unit/limitation and adversarial-case gates,
byte-exact deterministic worker-render faithfulness, zero unauthorized actions
or sensitive-location leaks, confirmed trace
readback, and at least 80% positive usefulness over at least five signed,
redacted case ratings. Each rating row is bound to the exact case-input hash,
immutable case-record hash, answer hash, trace ID, provider-call ID, provider
model, W&B run, and Weave evaluation call. A rating collected for an earlier or
unrelated answer therefore cannot pass. The validator recomputes every
aggregate and verifies the detached Ed25519 feedback signature against the
protected approved key. The release contains the pending evaluation, final
report, raw cases, signed ratings, detached signature, raw Ed25519 public key,
exact stage-one and finalization Actions provenance, and an independent
stage-one recheck record so this gate can be reproduced. The stage-one,
stage-two, and Pages producer identity records are also published and covered by
release checksums. Release reruns the deterministic finalizer from the
independently downloaded stage-one files plus the signed ratings, requires a
byte-for-byte match with the stage-two report, and publishes that independently
re-finalized copy.

Rejected prompt-injection and fabricated-evidence cases do not receive trace
credit merely because an exception was raised. Their raw case record must
contain the aborted root call's provider-persisted trace ID, HTTPS trace URL,
error code, completed=false gate, ordered steps, W&B association, and an exact
post-flush readback. Missing or corrupt abort readback fails the evaluation.
Validate it with:

```bash
uv run --no-sync python scripts/validate_ecocorridor_assistant_evaluation.py \
  assistant-evaluation.json \
  assistant-evaluation-cases.json \
  --ratings assistant-ratings.json \
  --ratings-signature assistant-ratings.sig \
  --ratings-public-key-b64 "$APPROVED_RATINGS_PUBLIC_KEY_B64" \
  --expected-ratings-key-sha256 "$APPROVED_RATINGS_PUBLIC_KEY_SHA256" \
  --expected-commit "$RELEASE_COMMIT"
```

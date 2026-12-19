# Implementation status

This document separates what is present in source, what has immutable local
evidence, and what still requires an external organization or credential. It
must not be used as a release announcement.

## Provenance and isolation

- EcoCorridor was branched from immutable GI squash-merge commit
  `28d8631986e07fc53872706dd12b7dcdb55359aa` in its own linked worktree.
- The Eco application uses its own desktop identifier, keychain service,
  application-data root, W&B namespace, contracts, worker methods, and release
  resources.
- The GI regression check compares the domain, UI and fixtures with that
  original commit. The four migrated CI and native paths and shared dependency
  records use the reviewed GI security baseline
  `ae1f4db590149d66e08d3308ba93cb2eadc7eef5`. The GI desktop keeps its
  original commands. Both Git commits must be available in a full checkout.

## Evidence already present

### Historical Ridgeway direct study

The earlier synthetic Ridgeway v1.0 evidence is retained and checksum-pinned:

- 128 portfolios × 12 scenarios = 1,536 direct raster-pairwise matrix jobs;
- baseline plus four direct-run teaching portfolios × 12 scenarios = 60 direct
  current-map jobs;
- retained archive SHA-256:
  `4858c0a48841e13aa395c007c72474bc1345a9de48495e77e70dc38dff512842`.

The repository gate verifies the archive bytes, members, safe paths, internal
index, and explicit `SUPERSEDED_NON_RELEASE` disposition. The archive does not
match the current model identity or v1.2 direct-evidence contract, cannot
authenticate the active replay, and remains historical benchmark input only.
Its earlier teaching outcomes are not promoted into the current projection.

### Current local Ridgeway reference package

The verifier recomputes the original projection from the exact archived
Circuitscape 5.17.1 inputs. It validates the retained source and configuration
bytes as data and never executes the archived code. The application uses
Circuitscape 6.2.1 for new runs. A fresh study, protected rerun and comparison
are required before this revision can supply release evidence. The retained
study includes the following jobs.

- 128 fixed portfolios × 12 scenarios = 1,536 accepted direct matrix jobs;
- baseline plus four evidence-selected teaching portfolios × 12 scenarios =
  60 accepted direct current-map jobs;
- 506 prior completion records were reused only after their immutable requests,
  results, artifacts, QA, and hashes were revalidated; the finished package
  still contains direct evidence and confirmed whole-process-tree exit records
  for all 1,596 jobs;
- current archive SHA-256:
  `a0dc6b7633475824d36cd9ab18ee38088208561ba680fed022fc7b6d65ac7168`;
- direct-evidence manifest SHA-256:
  `abf53dd7fa03956e8d076286e30d1ef3e5b35abf6a06952390b5366fdfef3c1e`;
- engine manifest SHA-256:
  `4fdf058be0bb2e33bc014858e01decb808ecc7296e1fca78fce58f62331a7a86`;
- workflow manifest SHA-256:
  `a12e7c05308f211a3e58969e476162dd902b9307ddbd210cebe673815dc82f6f`;
- evidence-index SHA-256:
  `ecb2c163b880d048372fd60a5e5e33b1a0d04295d22c4de2514e089c57c3f3ab`.

At its reviewed source snapshot, the package reconciles all 120 teaching map-run pair values to their study
matrix values with zero observed difference under the declared tolerances,
and retains 60 current rasters. This establishes checksum-pinned local
semantic reference evidence only. It is not an authenticated, clean,
same-commit protected producer execution. Pages, signed installers, and the
practitioner release remain blocked until that independent producer and the
other external release gates pass.

### Ecological release-asset inventory

`benchmarks/ecocorridor/data-manifest.json` classifies every current Ridgeway,
trust-policy, screenshot, and search asset. Every record pins bytes and SHA-256
and explicitly states CC0
ownership, self-authored synthetic provenance, `PUBLIC` sensitivity, absence
of real locations and species occurrences, and permitted repository use.

The checker treats every non-control file below `benchmarks/ecocorridor/`, every
desktop screenshot baseline, the public fixture, and any tracked spatial file
anywhere in the repository as requiring classification. New extensions do not
silently bypass the benchmark or screenshot boundaries.

### Computational resource observations

Executed direct jobs now retain monotonic process time, sampled process-memory
lower bounds, generalized hardware, and an explicitly estimated active-power
energy value with committed 5/15/40 W scenario coefficients. Search plans use
the same bounded observation, while release benchmark execution writes a
separately digested sidecar bound to the deterministic campaign SHA-256.
These records are not meter readings, carbon estimates, or portfolio evidence;
their exact boundary and exclusions are documented in
`resource-observability.md`. The committed search sidecar is immutable evidence
for the historical campaign, not evidence produced by the current source tree.
Its declared generator hashes resolve to passive, byte-identical `.py.txt`
snapshots under an explicit `HISTORICAL_BENCHMARK_ONLY` provenance record. That
record is a digest-matched source recovery—not an authenticated execution
attestation—and sets production authorization to `PROHIBITED`. Ridgeway direct
evidence has now been regenerated into the current local reference package,
but that package does not retroactively make the historical search campaign
current or production-eligible. The benchmark derivation boundary now consumes
the current v1.1 evidence index only after checking the complete 1,596-job
study, its bound scientific/runtime identities, and confirmed process exits;
it emits separately versioned v2 tables. A new campaign still must be executed
from those tables under its own versioned provenance and immutable W&B lineage.

### Search release decision

The committed four-landscape, ten-seed campaign did not pass the adaptive-ML
gate. Its campaign digest is
`d43c377f886d753105f5fd8bf47e6763ddaa40763537740d1136b702cd39b509`.
It is also derived from superseded evidence and is explicitly
`HISTORICAL_BENCHMARK_ONLY`, with production authorization `PROHIBITED`. The
source release therefore keeps scrambled Sobol as the production search;
ExtraTrees remains experimental and cannot be enabled by a checkbox, current
source drift, a rewritten sidecar, or an unpinned artifact alias. A future
production evaluation must be a separate versioned campaign derived from
current direct evidence.

## Implemented source surfaces awaiting full release evidence

- Versioned Eco contracts and runtime-validated JSON-RPC methods.
- Portable-bundle inspection and import now bind the raw archive hash, secure
  member index, parsed manifest, and extracted source tree to one anonymous
  single-open snapshot. Path replacement after selection cannot mix those
  identities, and a dedicated compressed-byte limit bounds snapshot staging
  before the existing member, expansion-ratio, file-count, path, and symlink
  controls run. New and cached materializations must contain exactly the indexed
  regular files and their required parent directories; extra files, directories,
  links, and special nodes block import before database or outbox publication.
  This is a source control awaiting the same remote CI and release gates as the
  rest of the professional workflow.
- User-provided assets are retained through a single-open, hash-and-count
  verified ingest. Raster semantics are inspected from the verified staged
  bytes, destination publication is no-clobber, and a concurrent source or
  destination change cannot publish a mismatched asset/revision/outbox record.
  A transaction failure leaves no authoritative record and may reuse only the
  exact verified orphan bytes on an explicitly retryable request. The final
  no-clobber link and authoritative input-quota projection now run inside the
  same `BEGIN IMMEDIATE` transaction as the asset, semantic revision, and
  outbox. This counts imported-bundle assets and provider-CAS orphans, prevents
  concurrent local additions from crossing the cap, and keeps a stable asset
  ID bound to one reviewed checksum and contract.
- Explicit-consent provider downloads use a provider-and-SHA content-addressed
  path. Repository publication remains one semantic-revision transaction, and
  a failure returns a retryable typed fault without deleting exact bytes that a
  concurrent asset may already have reused and published. Unreferenced exact
  bytes may remain as an idempotent retry target; download creation is not
  treated as exclusive ownership of shared content. Downloading now stages
  bytes before the CAS, then serializes the final link and physical input-quota
  check in the same `BEGIN IMMEDIATE` transaction as the asset, provider
  receipt, semantic revision, and telemetry outbox. Physical CAS orphans count
  against the cap, shared checksums count once, changed bytes cannot replace an
  existing asset ID, and competing different blobs cannot both publish above
  the hard project input limit. A private, user-owned project lock serializes
  provider staging across processes; its OS lock is released after a crash, and
  the next owner performs a bounded, non-recursive cleanup of recognizable
  staging files only. Unsafe links, special entries, excessive stale-file
  counts, non-private permissions, or foreign ownership fail closed without
  touching retained CAS content.
- Eco SQLite authority, semantic revisions, durable direct-job state,
  content-addressed artifacts, evidence graph, and producer-atomic telemetry
  outbox.
- Strict raster-pairwise resistance preparation, isolated Circuitscape process
  protocol, direct metric extraction, QA, and evidence resolution.
- Reviewed planning/import authoring surfaces, explicit grid-alignment
  approval, scenario-specific intervention effects, safeguards, decision
  rules, and a repository-backed CostBasis workflow. Professional cost
  evidence now requires exact option coverage, lifecycle assumptions, named
  review, and explicit confirmation in one semantic revision; export
  eligibility and package creation remain evidence-derived and fail closed.
- Professional validation and export eligibility now require every target
  scenario and every included focal pair to be consumed by a required target
  effective-resistance rule. A safeguard-only rule, a scenario-wide rule that
  omits a required pair, or an optional criterion cannot make an incomplete
  target ensemble appear decision-ready. The desktop edits retained criteria
  by stable ID, exposes their exact scenario and focal-pair scope, blocks
  incompatible scope, preserves operator and required status, and restores the
  authoritative saved record on Undo. A save response cannot overwrite newer
  edits made while that request was in flight.
- Imported reference matrices can now be bound to exactly one ecological
  scenario, declared effective-resistance tolerances, reviewed basis, reviewer,
  and limitations. The pure comparison boundary reparses both retained matrices
  with the strict Circuitscape parser, binds each direct-evidence claim to its
  exact comparison, scenario, focal pair, and direct-run identity, and derives
  pass/fail from the documented absolute-plus-relative tolerance formula.
  Optional reference current rasters must match the full reviewed CRS, extent,
  dimensions, affine cell alignment, and cell area; they remain diagnostic-only
  and are never compared numerically. Authored reference-basis text passes
  through the same prohibited ecological-claim gate as other project prose.
  Professional validation still blocks on `REFERENCE_COMPARISON_REQUIRED`
  until an authoritative, revision-bound repository result is persisted and
  consumed; neither asset presence nor a binding can imply a pass or attest
  model fitness.
- Worker-backed Ridgeway replay and durable local rerun controls, plus a
  synthetic-only no-login web replay.
- Distinct accessible desktop UI, responsive screenshot baselines, and local
  Evidence Rail.
- Reopened professional projects now hydrate the complete retained Decision
  Brief and Resource Policy into their revision editors. Stable record IDs,
  conceptual/reviewed class, guild lists, null-budget semantics, and custom
  resource limits survive an edit; unchanged saves remain disabled and Undo
  returns to the authoritative worker snapshot rather than an application
  default.
- Parameterized W&B/Weave adapters, sensitive-data authorization, separate
  native credential boundaries, and deterministic assistant response checks.
- Provider and Weave payloads now pass through a bounded, dependency-free,
  offline redactor for sensitive keys, inline credentials, local paths, email
  addresses, North American phone numbers, and U.S. Social Security numbers;
  configured ecological terms and coordinate pairs remain a separate stricter
  policy layer. Weave's optional Presidio mode is explicitly disabled because
  its analyzer, anonymizer, and default NLP model are not bundled. Packaged
  acceptance exercises the real local transformation with DNS disabled rather
  than treating a callable SDK hook as redaction evidence. String replacements
  preserve intake character offsets, and renderer call IDs are bounded locally
  while only deterministic aliases enter Weave attributes and outcome gates.
  This does not claim generic name or place inference.
- The Evidence Assistant provider can select and order only opaque authorized
  evidence aliases with closed explanation kinds. It cannot author user-visible
  prose, values, units, limitations, or recommendations. The worker renders the
  complete answer from locally revalidated evidence, and release evaluation
  independently re-renders it byte-for-byte so plausible unsupported habitat,
  survey, or feasibility prose cannot pass as a validated answer.
- The Review Brief Agent now uses the pinned OpenAI Agents SDK with W&B's native
  `WeaveTracingProcessor`. One short-lived process receives only an authorized,
  alias-only snapshot and exposes eight named read-only tools; sessions,
  parallel tools, generic RPC/database access, filesystem access, search,
  mutation, approval, and export are absent. The provider returns only closed
  finding/action/discipline selections. Local deterministic code renders all
  visible copy and direct-run citations, and the repository atomically saves an
  immutable `UNCONFIRMED` draft only after validation, source revalidation,
  trace flush, and exact Weave readback. The exhaustive local checklist remains
  the production default until a real provider-backed campaign passes.
- A protected 14-case × three-method Review Brief campaign, exact campaign
  verifier, append-only historical Report publisher, and claim-bound Canvas-film
  renderer are implemented. They intentionally produce no claimed result or
  media without the real provider calls, complete native Agents conversations,
  exact W&B run association, immutable artifact roundtrip, and source-commit
  checks. The synthetic Ridgeway trace-only lane is distinct from professional
  full synchronization; the public replay remains offline and agent-free.
- The Evidence Intake Assistant desktop eligibility now matches the worker's
  fail-closed document boundary: only authorized retained UTF-8 plain text or
  Markdown can enable extraction; raw sensitive classes and PDF/non-text inputs
  show the required generalized or verified-text remediation and cannot emit an
  intake RPC. A disconnected binding also disables the call without conflating
  document eligibility with cloud connection state.
- W&B delivery now treats a deterministic immutable telemetry-projection
  Artifact—not mutable Run summary markers—as cloud completion authority. A
  retry validates and re-downloads that exact canonical projection plus every
  retained output Artifact before local rows can become synced. History,
  Tables, input edges, and Registry links are explicitly reconstructable views
  of that payload. Direct terminal rows are mirrored in deterministic batches
  of at most 128 rows or 512 MiB and acknowledged atomically; the 1,596-job
  Ridgeway scale gate requires exactly 13 envelopes. `CONNECTED` is impossible
  while any authoritative outbox row remains pending, uploading, failed, or
  blocked. Explicit retry revalidates scope and asset policy before creating an
  immutable blocked-row requeue audit, and professional packages are stamped
  queued until their own atomic `evidence_export` envelope is confirmed.
- Oversized full-evidence synchronization is governed by an immutable,
  destination- and revision-bound approval rather than a mutable policy flag.
  The reviewed plan identifies and deduplicates the input assets, retained
  current rasters, and complete authoritative telemetry projection; binds their
  byte total and inventory digest; and becomes stale when any projected upload
  changes. A versioned 16 KiB approval-audit reservation is part of the plan
  before review; the no-artifact audit projection must fit and replace that
  same ordinal, so recording consent cannot silently increase the reviewed
  total or change its digest. Every inventoried telemetry member also carries a
  versioned 64 KiB operational-metadata bound. Final barrier batches are checked
  against the sum of their inventoried member bytes—not the larger merged
  envelope as a new source of authority. The worker claims only the exact
  outbox identities in that inventory and revalidates payload, projection, and
  artifact digests after claiming, so a producer event committed between plan
  review and upload remains pending for a new preview. Approval is idempotent
  across retries and restarts, is written atomically with its audit outbox
  record, and is projected into W&B lineage.
  The desktop shows the exact destination, revision/model identity, digest, and
  byte breakdown before it accepts a named reviewer and fixed acknowledgement.
  Online synchronization revalidates authoritative project scope immediately
  before provider upload. None of these controls weaken the separate fail-closed
  `Restricted`-scope or per-asset authorization gates.
- Ecological validation now requires exact grid identity and geometry across
  scenario assets, focal assets, resistance hypotheses, action effects, and
  applicable review masks. A changed geometry cannot reuse a grid identity,
  and an approved alignment plan creates a semantic revision rather than a
  hidden transformation.
- Portable bundles reject duplicate scientific stable IDs before preflight or
  execution can resolve them differently. The same per-array identity rule is
  emitted in public JSON Schema and generated Zod validators, while the worker
  remains the authoritative import boundary.
- Every analysis portfolio is re-derived from its complete site-sorted reviewed
  option vector. Validation and the transactional repository both reject forged
  portfolio IDs and duplicate vectors, preventing one ecological selection from
  being scheduled or counted under multiple evidence identities.
- Nested action-effect and action-effect-basis IDs are also globally unique.
  Professional preflight and intervention preview now block modeled actions
  whose site, option, external feasibility evidence, reviewer, source,
  citation, assumptions, cost vintage, maintenance, or land-access basis is
  blank—even when the effect raster has a legitimate recomputed hash.
- Decision Board and Scenario Detail reads now re-verify the complete
  authoritative direct-run chain before reporting a value: successful job,
  immutable request/result bytes, artifacts, model-run cache identity, QA, and
  evidence graph. Stored summary, aggregate, safeguard, review-mask, cost, QA,
  feasibility, and disposition claims are then reconciled with those verified
  primitives. A stored summary cannot bypass that derivation, and both selected
  and baseline ensembles are verified once per unique run before comparison.
- The desktop and no-login replay share one fail-closed redacted Ridgeway
  decision-story builder. Its output carries scenario reducers, focal-pair
  claim IDs, direct matrix and map run IDs, retained artifact hashes, QA,
  review-mask provenance, cost-basis identity, and permanent limitations while
  omitting raster cells, local paths, credentials, and professional data. The
  builder is pinned to the exact reviewed projection and direct-evidence
  manifest bytes.
- Circuitscape startup and packaging now require the exact package UUID,
  version `6.2.1`, and source-tree hash recorded in the committed Julia
  manifest, reject path/repository-tracked substitutions, and verify the loaded
  runtime package only after the manifest provenance checks pass.
- The GI regression boundary now verifies the complete pnpm dependency closure
  reachable from the preserved GI importer, including package metadata,
  dependency edges, approved optional-peer context rewrites, root pnpm policy,
  workspace configuration, and absence of repository `.npmrc` overrides.
- Target-specific worker/Julia staging, resource hashing, installer workflows,
  source/target-bound detached resource signatures, native GDAL/PROJ/GEOS
  inventory, SBOM generation, and installed-smoke entry points. The packaged
  worker smoke boundary now exact-matches the locked geospatial, Pydantic,
  SciPy, scikit-learn, W&B, and Weave versions and exercises credential-free,
  offline Pydantic contracts, scrambled Sobol, ExtraTrees, W&B Table/Artifact,
  and Weave tracing plus deterministic external-redaction capabilities in
  isolated temporary storage.

These are source capabilities, not a claim that the complete practitioner
workflow has passed acceptance. They do not establish green remote CI, a
successful protected cloud integration, signed installers, deployment, or
practitioner usability on their own.

The clean 1,596-job release-evidence producer is explicitly POSIX-only in this
revision. Every accepted job persists a unique PID/process-group execution
identity and a confirmed-absent natural-exit record for the whole isolated
process group. Direct-child exit, a PID lookup, or merely sending a termination
signal is insufficient; descendants could still be writing evidence. The
independent packager and guided verifier reject missing, copied, mismatched, or
unconfirmed records. Windows release-evidence production remains blocked until
the launcher owns a native Job Object from process creation and verifies its
active-process count reaches zero for natural exit and termination paths. A
`taskkill` return code or direct-child wait is not equivalent. This does not
silently downgrade the evidence contract.

### Local packaged-boundary performance observation

An unsigned arm64 smoke bundle was measured on local APFS with the real Julia
1.12.6/Circuitscape 5.17.1 application. Complete verification of the signed-test
resource inventory took 5.96 seconds warm (8.36 seconds on an earlier pass), a
fresh worker ping took 3.06 seconds, and the hand-calculated direct run took
3.24 seconds. Ridgeway overview opening now defers full evidence extraction;
opening an individual claim remains the point where retained artifact bytes are
materialized and verified. These local measurements are diagnostic only. Each
signed target still requires installed-application timing and a clear, truthful
startup state before release.

## Release blockers that remain

1. **Packaged runtime verification.** The earlier Julia 1.12.6 lock had
   242 findings on PR #34 at `6aaba21`. Circuitscape 6.2.1 removes the
   unneeded GDAL chain from the ASCII solver. Julia 1.13.5 requires the
   [two binary backports](../../julia/EcoCorridorEngine/MANIFEST_REQUIRED.md).
   Trivy 0.70.0 inspected all 115 packages with zero findings locally on
   19 December 2026. Every release must repeat the scan with fresh data,
   verify the actual libraries and test the packaged worker and engine.
2. **Target-specific Python packaging.** Release signatures still use
   PyNaCl 1.6.2 with raw 32-byte public keys and 64-byte signatures.
   Weave now resolves `cryptography 50.0.2` transitively. The protected
   Intel Mac target needs a reviewed binary distribution. The lock forbids
   an automatic source build for that dependency. Keep the target in the
   matrix and require installed application checks on every target.
3. **Protected Ridgeway producer execution.** The source now includes a manual,
   environment-protected full-study workflow that requires green same-commit
   Eco CI, starts from an empty evidence directory, executes all 1,596 direct
   Circuitscape jobs, and compares every pair metric and retained current-raster
   cell against the committed package. No successful immutable producer
   artifact exists yet. Local semantic packaging is not a substitute for this
   authenticated execution record; Pages and signed release require its exact
   same-commit run ID and immutable artifact identity. Neither consumer may use
   a locally installed package, a source-branch artifact, or a semantically
   equivalent archive in place of the independently resolved protected
   producer provenance.
4. **Authoritative W&B scope and protected integration.** W&B's supported
   multi-tenant Public API still does not expose an authoritative exact
   `Restricted` scope. Professional synchronization remains blocked until a
   documented resolver is available and an explicitly invited service account
   passes the protected hash-roundtrip workflow against that destination.
5. **Provider-backed Weave evaluation.** A separately supplied model-provider
   credential, real flushed/read-back Weave traces, the pinned evaluation
   datasets, deterministic scorer results, and practitioner usefulness ratings
   are still required. The general assistant evaluation is deliberately two-stage:
   `--evaluation-only` publishes immutable case records explicitly marked
   `release_eligible=false`, then the validator binds signed feedback to those
   exact case/answer hashes, provider calls/models, Weave traces, W&B run, and
   evaluation call without rerunning the provider. Missing, blank, fallback,
   duplicate, or different-model provider identities fail closed. Rejected
   adversarial cases require typed, persisted abort readback with an exact
   ordered trace-step prefix. Separately, the protected Review Brief workflow
   must run its fixed three-method, fourteen-case campaign on `main`, prove the
   required native Agents conversations and fail-closed cases, log the campaign
   artifact, render media only from that verified artifact, and append only its
   owned section to the existing historical W&B Report. No such campaign or
   Report section is claimed by the source implementation.
6. **Release signing.** Apple signing/notarization and Windows code-signing
   credentials must produce real signed installers and signed update metadata.
7. **Public deployment.** GitHub Pages must be enabled and the synthetic-only
   build deployed from the manifest-approved artifact.
8. **Immutable release policy.** GitHub immutable releases, an active no-bypass
   all-tag update/deletion ruleset, its protected ruleset ID, and an admin-read
   policy token must be configured before the verified draft can publish.
9. **Practitioner acceptance.** Six representative DOT/wildlife practitioners
   must complete the declared uncoached protocol, with at least five passing
   every comprehension task.

Each release requires evidence from the exact source commit. A passing
source check cannot replace a protected run or signed installer test.

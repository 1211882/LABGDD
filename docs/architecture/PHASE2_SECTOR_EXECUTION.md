# Milestone 13: Sector execution safeguards

See Accepted ADR 019. Accepted ADRs 014-018 and frozen artifacts remain unchanged.

`processing.sector_execution.SectorExecutionRequest` selects exact source identity,
Gold/Silver registries, research, policy/hash and supporting evidence. Call
`preflight_sector_execution(spark, settings, request, expected_plan_sha256=...)`.
It always obtains fresh readiness and policy assessment, verifies source and
registry/research/code stability, and returns `SectorExecutionPreflight` containing
readiness, assessment, typed `SectorExecutionPlan` and authorization blockers.
No input report/frame or latest-directory discovery is accepted publicly.

`plan.canonical_json()` and `plan.fingerprint` bind the entire deterministic contract,
including versions, identities, bounded population/sessions, evidence references,
physical/scientific validation, required approvals, blockers and limits. No newly
generated timestamps/UUIDs or host-specific paths enter identity. Historical source
fingerprints remain registry-attested; executing code is checked separately.

`ExecutionAuthorizationEvidence` is only an unverified reference tied to exact plan,
source, purpose, policy, owner/reviewer and candidate-staging-only scope. Supplying it
cannot grant permission. Its hash is bound to the result, avoiding a recursive plan
identity. Self-reported verified status, mismatched replay and ownership contradictions
fail. Actual reference bytes/actor authority still need independent verification.

All real staging remains disabled. `require_real_staging(result, expected_hash)`
always raises PermissionError after identity validation. There is no real writer,
execution CLI, allocation of candidate IDs/paths or registry mutation. Policies can
qualify diagnostic review while executable/staging_eligible remain false. Analytical
requirements remain stricter, and scientific blockers remain available separately.

Tests reuse the accepted synthetic publisher/inspector directly after proving denial;
this is a separately constrained fixture lifecycle, never an approval bypass. Optional
real pilot checks are read-only; missing optional evidence can skip, present-invalid
must fail. Existing full lifecycle/parity/corruption regressions remain required.

A future writer requires separate review of verifiable authorization and revocation,
output targets, reference-byte/actor verification, fresh authority before staging and
finalization, immutable physical/readback checks, independent inspection and external
approval. The current plan is evidence, not a durable execution capability. Do not
create real candidates or Sector registry entries based on it.


Independent review hardens record consistency without changing the real guard:
requests reject mutable evidence/claim containers; supporting record hashes must
match serialized references; preflight plans must agree with their readiness and
assessment for source/lineage, policy, research/code/configuration, coverage,
authorization requirements, blockers and warnings. Reference presence/digest must
match exactly the missing or unverified state. These are coherence checks, not
producer/actor authentication. The file-owning public API remains the trusted fresh
producer; manual coherent records are never execution capabilities.

Calendar provenance is transitively bound in the complete readiness hash and freshly
verified against regenerated XNYS by approved projection. Plan replay compares exact
canonical records across Spark partition orders. Changed research bytes, resealed
contradictory calendars and source replacement after plan creation fail before any
staging. The final recheck is point-in-time, not a transaction against privileged
filesystem changes; separately reviewed future execution must revalidate again.

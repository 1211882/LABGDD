# ADR 020: Independent Sector execution authorization and revocation

- Status: Accepted
- Date: 2026-11-29
- Depends on: accepted ADRs 014-019

## Decision and non-authority

Add `labgdd.sector_authorization` as a separate read-only assessment foundation.
Do not change accepted execution/publication interfaces or connect it to a writer.
The public `assess_execution_authorization` always uses the unavailable production
trust adapter. There is no verifier injection, trust-config/environment switch,
production key, authenticated service or current organizational assignment.
Production reports `unverified_authority`; execution always remains false.
`require_real_staging` remains unchanged and unconditionally raises PermissionError.
Even a fully authenticated test record and matching plan never enables staging.

## Immutable schemas and identity

`sector-execution-authorization-v1` binds explicit authorization UUID, exact plan,
Gold dataset/run/manifest, publication policy ID/digest/purpose, research version,
research-reference/expected-plan digests, eligibility policy, sorted unique complete
sector/session scope, staging-only action, issuer, approver, role, requester, owner,
issue/expiration instants, evidence source and revocation reference. No approval
status is parsed. Scope must exactly equal the plan, not a requested subset.
All fields enter sorted canonical JSON and SHA-256. The parser rejects duplicate
JSON keys, unknown/extra/missing fields, unknown versions, noncanonical bytes and
invalid UTC/scope values. Times/UUIDs are supplied evidence, never generated.
Identity hashing establishes byte integrity, not truth or actor authority.

`sector-execution-revocation-v1` binds authorization UUID, issuer, revocation
reference, active/revoked status, effective time, checked time, evidence UUID/source
and version. Canonical JSON/digest binds every field. Both instants are UTC;
effective time cannot follow checked time. The trusted adapter must authenticate
this exact record independently, not infer active status from claims or a URI.

## Verification and organizational grants

Separate typed claims, untrusted `IssuerProof` envelopes, trusted-adapter
`AuthorityVerification`, `AuthorizationPolicy` and `AuthorizationAssessment`.
`AuthorityVerifier` is an internal extension protocol. Its trusted output binds
claim/revocation hashes and exact verification instant, trust-configuration hash,
verification provenance, authenticated issuer/signer/requester/owner, signature/key
trust, role/action/purpose/research grants, revocation authenticity and independent
unique-ID inventory. Missing, throwing or unbound adapters fail closed without
serializing exception text. No external URI is fetched by the evaluator.

A valid cryptographic proof alone cannot satisfy organizational grants. Issuer and
key trust, signer==claimed approver, requester and owner independently matched,
recognized role and grants must all hold. Requester and approver must differ; an
independent scientific approver must also differ from the owner. A designated
publication-policy owner must match. Required roles remain data_ownership_review
and independent_scientific_review. One authorization can satisfy at most its own
role; outstanding roles remain explicit. No real assignments are invented.

Only tests define a trusted fixture adapter: public deterministic synthetic HMAC
material authenticates exact test bytes and an independent fixture inventory grants
identities/roles. This is a symmetric MAC, not asymmetric signing, real identity
verification, a production adapter or evidence of external organizational approval.
No cryptographic dependency is added. A real adapter/key algorithm, signer registry,
trust-root distribution/rotation, role ownership and revocation service require
separate security review and operational authorization. Private Python helpers are
not a sandbox against malicious trusted in-process code.

## Expiry, revocation and replay

Verification instant is injected explicitly in UTC. Validity is
issued_at <= verification_at < expires_at. Revocation must bind authorization UUID,
issuer and exact reference; be authenticated; have checked_at <= verification_at;
not predate issuance; and be no older than 300 seconds (inclusive). Policies may
narrow freshness but cannot expand it or disable separation/required roles.
Missing, unavailable, unverified, future, stale or revoked evidence blocks.
An active status at age exactly 300s becomes stale at 301s. Future effective status
cannot masquerade as a current active observation. No cached authorization grants
permission and no timestamp is randomly inserted into authorization identity.

Unique-ID evidence must come from an independently owned issuer inventory. Repeated
read-only assessment of the same ID/bytes is idempotent; contradictory duplicate ID
claims fail. This milestone provides no durable inventory, spend/consume operation,
revocation persistence, anti-replay service or transactional guarantee.

## Deterministic assessment and data flow

Consume trusted fresh Milestone 13 preflight, reconstruct record coherence, compare
all source/plan/policy/research/sector-session pins, check executing-source freshness,
then evaluate proofs, grants, temporal and revocation evidence. Do not duplicate
financial readiness/policy calculations or accept arbitrary financial frames.
`sector-execution-authorization-assessment-v1` binds exact identities, claim/proof/
revocation/policy hashes, verifier provenance, implementation hash, injected instant,
identity/role/scope/expiry/revocation states, evidence qualification, outstanding
roles and deterministic blockers. `production_execution` is always false, including
positive fixture assessments. Changing verification time changes assessment identity,
not the underlying authorization identity.

This pure assessment does not re-resolve files/registries or refresh readiness.
The caller's production orchestration must obtain fresh file-owning preflight.
Point-in-time plan/issuer/revocation evidence can immediately become stale. Future
execution must revalidate authority, code, trust, revocation and all roles before
staging and finalization. No result is a durable capability or registry approval.

## Compatibility and future prerequisites

Preserve accepted ADRs 014-019, measurement 2.0.0, Sector schema 1.0.0, full expected
population, all horizons, null/reason semantics, UTC/XNYS and scalar/native tolerances.
No frozen artifacts, authority registries, financial output identities or existing
policy fingerprints change. Package-source hash intentionally changes with new code;
new plans/assessments must be regenerated, not relabeled onto historical artifacts.

ADR 020 accepted after independent review on 2026-11-29 for the bounded read-only contract. No real Sector publisher/candidate,
registry activation, market request, calibrated threshold, emergence or Milestone 15
is authorized. Future integration requires trusted organizational assignments,
independently reviewed signing/trust/revocation infrastructure and exact role/scope
verification, fresh authority checks, separately approved execution and external
publication governance. Implementation is not permission.


## Independent review: 2026-11-29

Twenty new adversarial cases reproduced three material evidence-integrity defects:
assessment copies could contradict source/plan/policy/role/blockers, cached verifier
output could be reused with different proof envelopes, and direct Python surrogate
strings could collide with a different Unicode scalar in canonical JSON. None enabled
real staging: the accepted guard was already unconditionally denying and is unchanged.

The pre-acceptance v1 assessment now retains immutable plan/claims/proofs/revocation/
authorization-policy records and verifies all copied identities and hashes against
them. One pure decision function checks role grants, actor independence, expiry,
revocation, scope, source fingerprint and exact blockers for both producer and result
constructor. Manual changes cannot retain contradictory positive or negative states.
Verifier results bind both exact proof envelopes as well as claim/revocation hashes
and verification instant. Unbound/throwing results become unavailable with cleared
trust, never a successful fallback; no provider exception text enters evidence.

UTF-8-well-formed identity/reference text is required. Surrogate code points and
control characters are rejected; genuine non-BMP Unicode round-trips. Canonical
JSON is the project's sorted encoding, not a claim of RFC 8785 compliance. Opaque
Unicode identities are not case-folded or normalization-aliased by this layer.
Duplicate keys, alternative encodings, unknown fields/versions and malformed input
fail closed. These checks do not authenticate actor identity or URI contents.

Every verifier result labels trust_domain=unconfigured or synthetic_test and explicit
verification_status. No production-trusted domain exists. Positive test evidence
must remain visibly synthetic. The trusted fixture adapter uses standard HMAC-SHA256
and compare_digest on exact canonical bytes, independent fixture identities/grants
and a fixture ID inventory. No fixture material enters the installed package.

Exact UTC boundaries remain issued_at <= verification_at < expires_at and inclusive
revocation freshness <=300s (or a narrower explicit policy). Future/effective/check
and issuer/ID/reference conflicts fail closed. Changing only the injected assessment
instant changes assessment identity without changing signed authorization identity.
Repeated read-only assessment is not token consumption, and an ID inventory assertion
is not a durable ledger. A future authority owns freshness, grants and revocation.

All added records contain bounded reference/aggregate evidence, not financial rows.
V1 is tightened before initial ADR acceptance; no persisted real authorization or
financial schema needs migration. New package-source hashes require fresh plans.
Coherent manually fabricated records remain claims, not authenticated producers.
This boundary is not a sandbox against privileged in-process code or filesystem races.
Future execution must obtain fresh authority/readiness and recheck trust/revocation
before staging/finalization. Current require_real_staging remains byte-identical.

Accepted after the final independent Linux suite passed 729 tests, zero skips, nine
pinned-Spark toJSON warnings in 2282.62s; focused209 tests, formatting/lint, strict
mypy102files, dependency/build/clean-wheel/security gates passed. Acceptance covers
only the read-only assessment contract and existing unconditional denial, never
real authority, publication, registry activation, organizational assignments or
Milestone 15. Current production trust remains unavailable. Real signing/key lifecycle,
actor ownership, revocation infrastructure and execution need separate approval.

# Milestone 14: Independent execution authorization

See Accepted ADR 020. Accepted ADRs 014-019 and all publication authorities remain
unchanged. `labgdd.sector_authorization` provides immutable claim/revocation/proof,
authorization-policy, trusted-adapter result and final assessment contracts.

Production API:
`assess_execution_authorization(preflight, claims, verification_at=utc_instant,
proof=..., revocation=..., revocation_proof=..., policy=...)`.
It accepts no verifier injection; production trust is unavailable and always blocked.
Use `parse_authorization(canonical_json)` for strict claim parsing. Input preflight
must be freshly obtained from the existing file-owning execution API. Assessment
checks coherence and code freshness but does not reopen input datasets or registries.

All research/sector/session/source/plan/policy pins must match exactly. The internal
AuthorityVerifier interface must authenticate claims AND revocation bytes, issuer/key,
organizational identities/grants, exact verification time and unique-ID inventory.
Only tests implement authenticated fixture verification using public synthetic HMAC
material. HMAC fixture authentication is not asymmetric signing or real authority.
Private helpers and fabricated dataclasses are never production capabilities.

UTC validity is inclusive issue/exclusive expiry. Revocation maximum age is 300s,
checked_at cannot be future or predate issuance, and status must be authenticated,
active and exactly scoped. Missing/unverifiable/revoked/stale evidence blocks.
Recognized independent roles, requester/approver and scientific-reviewer/owner
separation, independently matched requester/owner and policy owner remain required.
One record cannot discharge both required approval roles.

Assessments bind all evidence/proof/policy/implementation hashes and the injected
verification instant; production_execution is always false. They perform no network,
publication, staging or registry writes. require_real_staging is unchanged and always
denies, even following a positive test-only evidence assessment.

Operational trust roots, real identity assignments, key distribution/rotation,
revocation service/freshness assurance, durable unique-ID inventory, actual execution
and registry activation require separate authorization/review. Plans can become stale
immediately. No source correction finality or historical membership is invented.
Do not begin Milestone 15 or publish real Sector Gold from these contracts.


Independent review binds verifier output to the exact claims AND both proof envelopes.
Assessments retain their immutable input records and recompute decisions/blockers from
one shared definition. Copied source/plan/policy/evidence fingerprints cannot be relabeled.
Trust domains are explicitly unconfigured or synthetic_test; no production-trusted
domain or caller-selected verifier exists. Positive fixture evidence stays synthetic.

Identity/reference strings must be well-formed UTF-8 without surrogate/control code
points. Genuine non-BMP Unicode is supported. Canonical parsing rejects duplicate keys,
alternate wire encodings, unknown fields/versions and malformed/deep JSON. Opaque
identities are not Unicode-normalized or turned into authenticated actors.

The public API still needs a fresh file-owning preflight; it does not reread market
artifacts or retrieve trust URIs. Source-code freshness is checked after verification.
No record or fingerprint is an execution capability. Real staging and external
approval remain separate; accepted ADRs 014-019 and all frozen evidence are unchanged.

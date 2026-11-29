# ADR 019: Sector publication execution safeguards

- Status: Accepted
- Date: 2026-11-23
- Depends on: accepted ADRs 014-018

## Decision

Add `processing.sector_execution`: explicit typed requests, deterministic denied
execution plans, unverified authorization references and a read-only file-owning
preflight. Reuse accepted readiness/policy/authority code and the existing synthetic
publication foundation. Do not implement a real writer, CLI execution mode, registry
or authentication service. Neither purpose has a configurable execution bypass.

`preflight_sector_execution` requires explicit Gold/Silver registries, research file,
source dataset/UUID/manifest, selected policy and independently supplied policy hash.
It creates fresh trusted readiness, not a caller-supplied report or financial frame.
Readiness verifies exact authority, artifact inventories/checksums, Silver lineage,
research/calendar/expected plan and financial nullability. The execution boundary
reassesses policy and evidence scope, binds registry/research/code fingerprints,
then resolves Gold/Silver again and rejects changed bytes before returning.

## Plan identity

`sector-publication-execution-plan-v1` binds source and upstream Silver identities,
readiness/assessment hashes, policy identity/hash/intended use/owner, research and
expected-plan identities, historical input source/configuration fingerprints,
executing source and registry hashes, population/eligibility/calculation/schema/
measurement versions, full bounded expected coverage/session instants, historical
and correction references and their hashes, approval prerequisites, actual blockers,
scientific blockers, limitations and required physical/scientific validation.

Canonical JSON sorts keys and preserves deterministically ordered reference rows.
Plan SHA-256 is over the full canonical definition. No generation timestamp or
random output UUID is added. Immutable input UUIDs and market/evidence times remain
provenance; omitting them would destroy binding. Paths are not identity components:
registry/research contents and explicit immutable source identities bind authority.
No prospective output dataset, UUID or staging directory is allocated in this
milestone; future approved target allocation must be reviewed before execution.

A plan is point-in-time evidence, never an execution token. Replaying a plan after
source, registry, research, policy or implementation changes fails the optional
independently supplied plan-fingerprint pin. Input supersession is rejected by the
existing exact resolvers. An unchanged manifest does not excuse changed authority.

## Authorization separation

`sector-execution-authorization-reference-v1` names exact source, policy, purpose,
plan hash, candidate-staging-only scope, claimed owner/reviewer and reference URI/
digest. References are unverified only: self-claimed approved/independently_verified
states fail. Missing/blank ownership, identical owner/reviewer references and
contradictory designated-owner claims fail. String inequality does not establish
actual reviewer independence. Metadata is not authenticated permission.

The plan binds required authorization conditions. A later reference binds the plan
hash; its own canonical hash is recorded in the preflight result, not recursively
inside that plan. This avoids a circular plan/approval fingerprint. Wrong source,
policy, purpose, scope or plan is rejected. A fully matching reference still yields
execution_authorization_unverified and independently_verifiable_authorization_unavailable.
No URI is fetched, reference bytes verified or actual approver invented.

All plans/results retain executable=false and staging_eligible=false. Constructors
reject positive flags, relaxed validation/limits and removal of the unavailable
mechanism blocker. `require_real_staging` checks exact plan identity then always
raises PermissionError; it has no writer call or filesystem mutation. No current
metadata or configuration can enable real execution. A future independently
verifiable mechanism requires separate design, review and authorization.

## Purpose and lifecycle

Diagnostic policy can qualify technically valid incomplete evidence for review,
preserving all expected members, unrequested scope, provider gaps, nulls, reasons
and scientific blockers. Analytical qualification retains strict historical evidence,
complete returns/windows/pairs, explicit source classification and snapshot correction
review. Neither qualifies as permission. The five-symbol pilot remains blocked.

Synthetic end-to-end tests first exercise the denied real boundary, then explicitly
invoke the accepted synthetic-only publisher and independent inspector using
manifested synthetic inputs in temporary V2-owned test trees. The denied plan is not
passed to a writer or promoted into permission. Existing lifecycle regressions cover
staging/write/rename interruption, artifact substitution, failures and deterministic
replay; independent scalar/native parity remains separate from self-recomputation.
No new persistence or financial formulas are introduced.

Any separately authorized future writer must preserve exclusive staging, complete
population and source-bound window/pair identities, native UTC-microsecond Parquet,
exact schemas, independent grids/pairs, eligible/null/reason semantics, readback
logical equality, captured validated inventories, fresh final authority/code checks,
immutable same-filesystem finalization, independent inspection and external approval.
An interrupted or failed UUID cannot be reused. Completion cannot confer authority.

## Limits and unresolved decisions

Trust approved code, registry/reference ownership and isolated local Spark snapshot/
checkpoint/staging storage. SHA-256 detects byte changes; it does not authenticate
sources, external claims or actors. This is not a sandbox against malicious Python,
privileged filesystem races, power-loss durability or object-store transactions.
Preserve the 1000-reference-row and 256 MiB verified-returns bounds. Only bounded
reference/aggregate rows reach Python; Spark checkpoint/spill still uses private temp
storage. No scientific output or active registry is written by execution preflight.

Actual authorization verification/revocation, owner/reviewer assignment, evidence
standards, permitted IEX snapshot claims, real output-target allocation, future writer
and Sector registry activation require separate approval. IEX is venue-specific;
requested gaps do not establish exchange-wide absence. Historical classification and
provider correction finality remain unproven. Capture order does not prove finality.
ADR 019 acceptance grants no execution permission. No real candidate/publication,
market request, registry activation, calibration, emergence or next milestone is
authorized here.

## Independent review: 2026-11-29

The real-staging guard remains unconditionally denying and unchanged. The public preflight owns
source verification and creates fresh readiness; it accepts neither cached reports nor
financial frames. Constructor coherence is not proof that a caller-built record came from that
producer. No current reference metadata can become authenticated execution authority.

Reproduced review gaps affected evidence integrity, not staging permission: frozen requests
accepted mutable evidence/claim lists; plan/preflight records could disagree about source,
Silver lineage, policy, research/code/configuration, coverage, evidence references, approvals,
blockers or warnings; reference status could contradict its optional digest. Twenty adversarial
cases reproduced those gaps before correction. Requests now require immutable tuples of
recognized records/strings. Canonical supporting records must reproduce their recorded hashes.
Preflight records bind copied plan fields back to readiness/assessment, including the selected
policy fingerprint and executing-source identity. Missing references and unverified references
have distinct exact blocker/digest states. No truth or actor verification is inferred from
passing these structural checks.

Calendar provider/name/version/timezone/tzdata/schedule provenance is bound through the
complete readiness fingerprint and independently checked by approved projection against
regenerated XNYS evidence. It need not be redundantly copied into a second calendar authority.
Changing those claims changes the appropriate report/assessment/ plan hashes; actual
file-owning preflight rejects contradictory calendar evidence. No new generation time or
prospective output identity is introduced.

Operational trust remains approved code, registry/reference ownership and isolated local Spark
storage. Source/artifact checks, byte-verified detached checkpoints and final re-resolution
detect changes during preflight. A plan may become stale immediately after return; there is no
global transaction or protection against a privileged concurrent filesystem owner. Future
execution must repeat exact authority, source, evidence and revocation checks immediately
before staging/finalization. No current plan or matching unverified reference is a durable
capability.

Accepted after independent review on 2026-11-29: full native Linux suite passed 595 tests, zero
skips, with nine pinned Spark toJSON warnings in 1837.79s; focused, static, build, clean-wheel
and security gates passed. Acceptance covers the current deterministic assessment/planning and
permanently denied staging boundary only. It grants no real execution authorization,
publication approval, registry activation, authenticated ownership or acceptance of analytical
claims. Actual authorization verification/revocation, actors, evidence standards and real
targets remain separate future decisions. Do not begin Milestone 14.

# ADR 027: Single-owner academic historical-pilot deployment

- Status: Proposed — explicit user review required; no runtime activation
- Date: 2026-12-07
- Scope: existing Ubuntu VirtualBox VM; accepted ADR 026 remains unchanged
- Proposed profile identifier: `single-owner-academic-v1` (documentation, not an execution flag)

## Context

The academic project's owner controls Windows, VirtualBox, guest administration and future
acquisition. Separate Linux accounts cannot make this independent human administration or
signing custody. ADR 026 currently requires independent provisioning/review; its accepted
operational assumptions are not met. The user requested an explicitly reduced model for review.

## Proposed decision

Permit preparation and, only after separate policy acceptance and operational authorization,
bounded academic execution on this same VM, assuming a cooperative owner/administrator.
Retain the existing root-owned interpreter/application/configuration/helper, restricted
non-root execution account, signed exact-scope approvals and durable single-use ledger.
Do not add an environment switch, bypass verifier/consume, fabricate independent attestation,
change `ml-pilot-trust-v1`, or treat this document as approval.

| Property | Proposed guarantee and limit |
| --- | --- |
| Accidental modification | Root ownership, non-writable parents, hashes and exclusive output identities reduce mistakes. They do not prevent an administrator's deliberate replacement. |
| Root/non-root process separation | A dedicated UID with no administrative groups and only the fixed verify/consume sudo grants cannot directly modify protected code, public trust or private ledger. The owner can deliberately switch to administrator; kernel/sudo compromise is outside this assumption. |
| Credential protection | Keep real secrets outside Git/logs/arguments and absent during preparation. Supply them only to a separately authorized execution. A process using credentials can read them; same-UID peers or root may access them. This is not protection against credential exfiltration by a malicious worker. |
| Auditability/reproducibility | Pin source/config/wheel/dependencies and preserve manifests/checksums, request counters and consumed identities. These support replay/inspection under cooperative custody; local hashes and logs are not independent attestation or tamper-proof history. |
| Untrusted acquisition process | Root-protected authority resists direct non-root edits/replay of its own ledger. Operator-owned outputs can be removed or changed by that UID. A credential-bearing process may call Alpaca directly, bypass application budgets, or exfiltrate secrets; the helper is not a network sandbox. No broader containment is claimed. |
| Malicious owner/administrator | Explicitly excluded. Root/hypervisor control permits reading secrets, replacing trusted code/keys, changing clocks, modifying records and restoring snapshots. No administrator-resistant single-use, independent signing, WORM or non-repudiation claim. |

Execution approval, capture completion, scientific inspection and financial publication
remain separate. All twelve operational decisions, exact inventory, source/configuration
binding, quotas, expiry/revocation, fresh consume-before-effects and fail-closed recovery
remain mandatory. Single-owner signing, if later authorized, expresses that owner's intent;
it must never be reported as independent scientific approval or independent custody.

## Relationship to ADR 026 and activation gate

This proposal would add a specifically named reduced-assurance deployment context; it does
not revise ADR 026's independent-administration guarantee retrospectively. Until accepted,
its original requirement remains a blocker for real operation on this VM.

Before any real trust provisioning or release: approve this ADR explicitly; record the
owner/administrator/operator overlap and accepted exclusions in a separate deployment
review record; review how that record is referenced by the existing source-bound review
reference and release. Do not invent a successful independent review reference. If existing
metadata cannot express the assurance honestly, propose a bounded compatibility change
before activation rather than silently reinterpret it. No such code change is made here.

Password rotation after the previous console exposure is required before operational use.
Only then separately authorize the named administrator installation actions, provisioning
of real public trust/ledger, and eventually the exact acquisition. Do not generate real
signing keys, initialize real approval material or issue requests as part of this proposal.

## Validation and rejected alternatives

Use the existing read-only verifier/preflight and isolated dummy-signature, denied-write,
single-use, replay and replacement-process persistence fixtures. Passing them demonstrates
mechanisms under their tested assumptions, not independent ownership or VM power-loss safety.
Keep actual-VM verification distinct from container fixture evidence.

Rejected: claiming that separate UIDs create independent people; treating hashes or owner
signatures as independent approval; removing signatures/ledger or relaxing permissions;
introducing a new VM, cloud authority, daemon or production container. No financial,
historical-membership, publication or ML governance contract changes are proposed.

## Consequences

Practical staged deployment can use the existing VM without overstating guarantees. The
owner accepts the residual risk and must not represent same-owner evidence as externally
authenticated scientific truth. Snapshot rollback cannot be a live-ledger recovery method;
ambiguous state requires investigation and fresh separately authorized recovery. Existing
frozen datasets/registries and fast Linux-only CI remain unchanged.

# Milestone 18: Offline historical acquisition execution foundation

ADR024 remains Proposed. This milestone adds no real execution CLI. Do not run Alpaca,
load production credentials, approve membership, inspect holdout labels or train models.

Read ADR024 for runtime, persistence, trust and recovery contracts. Public
ml.acquisition_pilot.execute_production always denies, including approved=True claims.
Synthetic fixtures alone invoke ml.acquisition_execution._execute_synthetic with an
explicit PilotPlan, UUID, existing temporary output root, settings path, RuntimeLimits,
cooperative injected transport, UTC/monotonic clock and cancellation predicate.
There is no built-in provider implementation or environment authorization bypass.

## Proposed pilot and read-only approval package

config/ml_acquisition_pilot.proposed.toml selects Sep15/Oct30,2026 and AAPL/MSFT.
Both sessions precede the final holdout. There are1560 nominal symbol-minutes, no actual
observations. The full62-session/30-symbol proposal and research references are unchanged.
Use load_pilot(path,parent), pilot.document(), RuntimeLimits.fingerprint and
approval_checklist(pilot,output_root=...,limits_sha256=...) to reproduce the proposal.
Every approval field remains a blocker. Hashing the proposal creates no permission.
The M17 checked-in package remains historical evidence for its recorded source; new
source-bound plans intentionally receive new identities. Do not relabel old evidence.

## Filesystem and evidence

A caller-owned temporary root receives exclusive execution=<UUID> directories. Initial
execution.json identifies the exact scope and synthetic domain. Attempt binaries/receipts
preserve raw successful, retryable and partial bodies plus operational clocks. Bronze v1
continues under capture/bronze with unchanged schemas. commit-*.json records synchronized
files, not proof of provider finality or power-loss durability. A terminal manifest.json
binds status, completed request manifests, all immutable artifacts, runtime counters,
limits and explicit false authority/PIT flags. Pending names are never completed runs.

Call inspect_execution(manifest,exact_sha,pilot,limits,inspected_at=UTC) for read-only
physical/provenance validation. Complete transport can retain missing/invalid/duplicate
bars; inspect Bronze quality separately. Do not infer completeness from expected minutes
or provider absence from unrequested symbols. No missing observations are filled.

Failures retain immutable files/partial prefixes and controlled errors. Disk/quota failure
may prevent the terminal receipt; a missing terminal means interrupted/uncommitted.
Use a new UUID to recover; never overwrite, resume destructively or approve by directory.
Cumulative written-byte quotas include temporary writes; disk allocation/available-space
and monotonic deadlines are separate checks. Forensic cleanup may outlast the deadline.
The trusted future streaming transport must honor bounded reads/cancellation and timeouts;
this synchronous test seam cannot forcibly preempt an arbitrary blocking callback.

## Validation and scientific limitations

Tests use scripted in-memory responses and pytest temporary directories. Production
credential loading and socket connections are denied in dedicated fixtures. Calendar
edge tests use separate, explicitly synthetic temporary proposals; original study and
holdout definitions are unchanged. Financial/availability/authority regressions remain
mandatory, with frozen evidence mounted read-only and network-disabled Linux execution.
No production dependency/image changes are required.

Observed PIT remains false: historical receipt now is not original prediction knowledge.
Original30symbols/sixdeclared sectors, unverified entity/listing/history, IEX venue scope,
correction uncertainty and survivorship bias remain. No real performance or adequacy claim.
Before actual operation independently approve all checklist items and a trusted provider
adapter. After any authorized capture, inspect Bronze, review coverage, approve new
immutable Silver/Gold through existing governance, validate ML completeness, freeze a
counterfactual clock/registered experiment/holdout custody, and evaluate development-only
baselines. Do not start that workflow, enable Sector staging or begin Milestone19 here.


The exact-quota regression additionally requires receive/write/disk/deadline/cancel
preflight immediately before transport dispatch. An exhausted byte budget may not open
another request. Attempt slots and actual transport-open dispatches are distinct counters;
neither proves the provider received an HTTP packet. Every receipt binds its dispatch flag.

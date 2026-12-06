# LABGDD V2 - Fast Linux CI Handoff

Date: 2026-12-06.

## 1. Executive Summary

Task A Completed:one bounded Linux integration gate replaces two routine full-suite
platform jobs. No application/scientific behavior changed. Local validation and actual
Linux-only hosted CI passed; normal commit/push verified before starting Task B.

## 2. Repository and Git State

Canonical C:\Users\Deus\Documents\LABGDD; main; initially clean at
03592ea26830fbff4b12f3c7bebfab0ce551b49e. Origin fetch/push:
https://github.com/1211882/LABGDD.git. Fetch and fast-forward ancestry verified.
Task A commit b84679e445127952cb4ff0386d1825e329aef4da,
ci: optimize GitHub Actions for fast Linux checks,exactly three files. Normal push
03592ea2..b84679e4 succeeded; HEAD,origin/main and git ls-remote matched; tree clean.
Task B subsequently received its own separate8f7a220b1c0e613c09cb0f5cd4b256ef3513b77c.
A documentation-only receipt updates both handoffs; final response records its SHA.
No tags, rewrites or unrelated changes.
An enclosing receipt cannot contain its own SHA; final response records it.
LABGDD_NEW remains untouched.

## 3. Initial State and Dependencies

Read AGENTS, accepted ADR014-024, M18 handoffs, workflow and relevant acquisition,
Bronze, authority and ML contracts. Previous CI ran complete pytest on Ubuntu/Windows.
Python3.11.9, existing hash lock and action versions remain unchanged. PyYAML6.0.3
was installed only in temporary tooling for validation, not project dependencies.

## 4. Implementation Details

One Ubuntu24.04 job,15-minute ceiling, pip cache bound to requirements-dev.lock;
installs still enforce hashes. Branch/PR concurrency cancels superseded runs.
One pytest invocation selects nine existing unit modules. Ruff, strict mypy,
repository security, dependency consistency, build, isolated wheel and check CLIs remain.
Windows tests/code remain available locally; no tests were removed.

## 5. Architecture and Data Flow

Push/PR path filter -> bounded Linux static/security/unit/package gate.
Architecture/decision/handoff/README-only edits skip CI. All other paths trigger,
including code, workflow, dependencies, security config, AGENTS, research/reference.
Branch protection is unchanged; owners must review required-check/filter interaction.

## 6. Scientific and Mathematical Contracts

No measurement2.0.0, H5/15/30/60, formula, eligibility, missingness, UTC/XNYS,
authority or ML timing changes. Smoke is not full scientific/Spark certification.
Complete offline validation remains mandatory for material contract changes.

## 7. Data Contracts and Provenance

No source/config fingerprints, schemas, datasets, manifests, registries or research
references changed. No runtime data created. Existing checkout/security guards retained.

## 8. Files Changed

- .github/workflows/checks.yml: Linux-only bounded cached workflow.
- docs/architecture/CI_VALIDATION.md: routine/full validation instructions.
- docs/handoffs/CI_LINUX_FAST_OPTIMIZATION_HANDOFF.md: this report.

No credentials, environments, datasets, models, build products or logs staged.

## 9. Validation Evidence

PyYAML BaseLoader validated YAML without YAML1.1 on-key conversion. Executed assertions
confirmed one Ubuntu job/no matrix, one pytest, nine existing unit paths, cache key,
cancellation and representative included/excluded paths. Dedicated Linux smoke ran
network-none/read-only/nonroot with exact /workspace Git trust:190passed7.55s,zero
skips,exit0. Ruff format/lint and strict mypy passed128files. Repository scan passed
271candidates before this report; final staged scan272index files passed. Whitespace,
exact three-file scope,URL/branch/baseline and normal ancestry passed before commit.
Hosted run https://github.com/1211882/LABGDD/actions/runs/47687474088 completed/success
on the exact Task A SHA before Task B started. One Linux checks job; no Windows job.
Run timestamps18:48:08Z..18:49:33Z:85seconds end-to-end including cold dependency work.
Complete1105-suite intentionally not rerun for workflow-only changes. A combined
documentation/staging command was rejected before execution; independent edits/checks
preserve the same authorized scope without bypassing Git/security controls.

Commands: python -m ruff format --check .; python -m ruff check .; python -m mypy;
python scripts/check_repository.py and --staged; git diff --cached --check.
Linux python -m pytest -q -p no:cacheprovider selected test_market_bar,test_temporal,
test_individual_measurements,test_sector_measurements,test_historical_adapter,
test_calendar_adapter,test_config,test_repository_checks,test_checkout_provenance
under tests/unit. Full offline Docker command is in CI_VALIDATION.md.

## 10. Quantitative Results

Two1105-test platform jobs become one190-test routine smoke. Measured smoke7.55s;
prior Linux2219.48s/Windows2191.03s are historical, not controlled speedup measurements.
Actual first hosted workflow85seconds end-to-end. Cache-hit timing not separately
isolated; no controlled speedup ratio claimed.

## 11. Architecture Decisions

Lightweight routine integration gate; complete native validation stays local.
Keep existing lock/build/security/strict typing rather than introduce split locks.
No ADR or branch-protection change. Windows compatibility retained.

## 12. Security and Governance

contents:read retained. Caches never replace hash verification. Sensitive files still
trigger CI. No credentials/API requests, immutable artifact or registry mutations.
Normal main fast-forward delivery only.

## 13. Problems and Limitations

Routine CI omits full native Spark coverage intentionally. Local comprehensive checks
remain required by change scope. Filtered PRs can interact with required branch checks;
owners must decide protection policy separately. No cache-hit performance guarantee.

## 14. Current Project State

Workflow validated locally and through actual successful hosted Linux CI. Task B
started after successful Task A delivery/CI and is documented separately. Routine
workflow remains unchanged during Task B. Documentation-only receipt matches exclusions.

## 15. Recommended Next Step

Proceed only to explicitly authorized Task B: guarded Alpaca-compatible transport,
reusing existing executor/credential/retry contracts. No actual acquisition.

## 16. Decisions Requiring Approval

No additional approval for this bounded CI change. Branch protection and every actual
pilot/production approval remain separately governed.

## 17. Next-Agent Continuation Instructions

Use canonical main; read AGENTS, workflow and CI_VALIDATION.md. Run bounded smoke and
static/security for CI edits, full offline suite for material contracts. Keep frozen
data read-only. Never modify LABGDD_NEW, load market credentials, run Alpaca, activate
registries or proceed beyond the explicit task.

**Review status:** READY FOR REVIEW

**Next phase:** NOT STARTED

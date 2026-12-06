# Routine CI and comprehensive local validation

Routine pushes and pull requests run one Ubuntu24.04/Python3.11.9 job. Pip caches
are keyed by requirements-dev.lock; every install still verifies hashes. Concurrency
cancels superseded branch/PR runs. No Windows coverage is deleted: run it locally.
One bounded unit invocation covers bars/time, individual/sector arithmetic, REST,
calendar/configuration, repository security and exact Git checkout provenance.
Ruff, strict mypy, security, dependency, build and clean-wheel gates remain.
Architecture/decision/handoff/README-only edits skip CI. Research/reference documents,
all config, source/tests/scripts, workflow and unknown paths still trigger it.
Branch protection is unchanged; owners must review any required-check/path-filter policy.

Routine CI is not complete scientific validation. Full offline Linux command:

```powershell
docker run --rm --hostname labgdd-sector --network none --add-host labgdd-sector:127.0.0.1 --user 10001 --mount "type=bind,source=<tracked-snapshot>,target=/workspace,readonly" --mount "type=bind,source=C:\Users\Deus\Documents\LABGDD\data,target=/workspace/data,readonly" -w /workspace -e PYTHONPATH=/workspace/src -e PYTHONDONTWRITEBYTECODE=1 -e SPARK_LOCAL_IP=127.0.0.1 -e GIT_CONFIG_COUNT=1 -e GIT_CONFIG_KEY_0=safe.directory -e GIT_CONFIG_VALUE_0=/workspace --entrypoint python labgdd-portability-test:with-git -m pytest -q -p no:cacheprovider
```

Prepare a tracked-only snapshot with its own Git index; exclude credentials, runtime
outputs and source .git. Trust only that exact disposable /workspace path. The image
is dedicated test tooling, not the production image. Frozen evidence stays read-only.
All native Spark/authority/ML regressions remain mandatory when material contracts change.

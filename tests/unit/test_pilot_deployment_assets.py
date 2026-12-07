"""Deployment pins remain an exact, closed subset of the approved tooling lock."""

import ast
import importlib.metadata
import json
import re
import tomllib
from pathlib import Path

from packaging.markers import default_environment
from packaging.requirements import Requirement

from labgdd.processing.expected_gold import _source_sha256

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "deploy/historical-pilot"


def _key(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def _blocks(path: Path) -> dict[str, str]:
    result = {}
    for block in re.split(r"\n(?=[A-Za-z0-9][A-Za-z0-9_.-]*==)", path.read_text()):
        lines = block.splitlines()
        pins = [i for i, line in enumerate(lines) if re.match(r"^[A-Za-z0-9_.-]+==", line)]
        if pins:
            i = pins[0]
            result[_key(lines[i].split("==")[0])] = "\n".join(lines[i:]).rstrip()
    return result


def test_ingestion_lock_is_exact_existing_hash_closed_subset() -> None:
    old, new = _blocks(ROOT / "requirements-dev.lock"), _blocks(ASSETS / "requirements.lock")
    direct = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"][
        "optional-dependencies"
    ]["ingestion"]
    pending = [Requirement(raw).name for raw in direct]
    environment = {key: str(value) for key, value in default_environment().items()}
    environment.update(
        sys_platform="linux", os_name="posix", platform_system="Linux", python_version="3.11"
    )
    environment["extra"] = ""
    seen = set()
    while pending:
        name = pending.pop()
        key = _key(name)
        if key in seen:
            continue
        seen.add(key)
        assert new[key] == old[key]  # No dependency version/hash was silently changed.
        assert "--hash=sha256:" in new[key]
        for raw in importlib.metadata.requires(name) or []:
            request = Requirement(raw)
            if request.marker is None or request.marker.evaluate(environment):
                pending.append(request.name)
    assert set(new) == seen and len(seen) == 10
    assert {"pyspark", "pytest", "ruff", "mypy"}.isdisjoint(new)


def test_public_trust_template_is_deliberately_unconfigured() -> None:
    template = json.loads((ASSETS / "pilot-release.json.template").read_bytes())
    assert template["operator_uid"] == 0
    assert template["review_reference"] == "unattested"
    assert template["source_sha256"] == _source_sha256()
    assert all(
        not line.strip() or line.lstrip().startswith("#")
        for line in (ASSETS / "allowed-signers.template").read_text().splitlines()
    )


def test_readonly_verifier_pins_match_source_and_runtime_lock() -> None:
    tree = ast.parse((ASSETS / "verify_installation.py").read_text())
    constants = {
        target.id: ast.literal_eval(node.value)
        for node in tree.body
        if isinstance(node, ast.Assign)
        for target in node.targets
        if isinstance(target, ast.Name) and target.id in {"SOURCE", "VERSIONS"}
    }
    assert constants["SOURCE"] == _source_sha256()
    pins = {
        name: block.splitlines()[0].split("==")[1].split()[0]
        for name, block in _blocks(ASSETS / "requirements.lock").items()
    }
    assert {_key(name): version for name, version in constants["VERSIONS"].items()} == pins

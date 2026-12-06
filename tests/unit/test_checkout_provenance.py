"""Offline Git checkout parity for raw-byte source and proposal identities."""

import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = "docs/research/MILESTONE_18_PILOT_APPROVAL_PACKAGE.proposed.json"


@pytest.mark.parametrize("autocrlf", ["false", "true"])
def test_checkout_preserves_fingerprinted_bytes(tmp_path: Path, autocrlf: str) -> None:
    paths = (
        "src/labgdd/ml/acquisition_execution.py",
        PACKAGE,
        *(p.relative_to(ROOT).as_posix() for p in sorted((ROOT / "config").rglob("*.toml"))),
    )
    expected = {
        name: subprocess.check_output(["git", "-C", str(ROOT), "show", ":" + name])
        for name in paths
    }
    (tmp_path / ".gitattributes").write_bytes((ROOT / ".gitattributes").read_bytes())
    for name, raw in expected.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(tmp_path), "config", "core.autocrlf", autocrlf], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "add", "."], check=True, capture_output=True)
    # Remove fixture files so checkout must materialize bytes rather than reuse stat cache.
    for name in paths:
        (tmp_path / name).unlink()
    subprocess.run(["git", "-C", str(tmp_path), "checkout-index", "--force", "--all"], check=True)
    changed = [name for name, raw in expected.items() if (tmp_path / name).read_bytes() != raw]
    assert not changed, f"Checkout changed fingerprinted file bytes: {changed}"

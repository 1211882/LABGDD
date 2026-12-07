"""Read-only operational pilot preflight; no execution or approval switch."""

import argparse
from pathlib import Path

from labgdd.ml.acquisition_production import ExecutionIntent, operational_preflight
from labgdd.sector_policy import _canonical


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path("config/project.toml"))
    parser.add_argument("--output-root", type=Path)
    parser.add_argument("--operator", default="unassigned")
    parser.add_argument(
        "--approval-reference", help="Public release ID; read-only verification only"
    )
    args = parser.parse_args(argv)
    try:
        output = args.output_root or args.config.resolve().parent.parent / "data/historical_pilots"
        report = operational_preflight(
            ExecutionIntent(args.config, output, args.operator, args.approval_reference)
        )
        print(_canonical(report))
        return 2  # Read-only preflight never reads credentials or initiates execution.
    except (ValueError, TypeError, KeyError, OSError, ImportError):
        print("pilot_preflight_invalid")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

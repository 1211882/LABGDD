"""Print a deterministic acquisition approval package; dry-run only, no credential access."""

import argparse
from pathlib import Path

from labgdd.ml.acquisition_plan import build_acquisition_plan
from labgdd.sector_policy import _canonical


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dry-run", action="store_true", help="Only mode supported; never executes"
    )
    parser.add_argument("--config", type=Path, default=Path("config/project.toml"))
    parser.add_argument(
        "--study", type=Path, default=Path("config/ml_historical_protocol.proposed.toml")
    )
    parser.add_argument(
        "--scope", type=Path, default=Path("config/research_scope.expanded.proposed.toml")
    )
    parser.add_argument(
        "--resources", type=Path, default=Path("config/ml_acquisition_resources.proposed.toml")
    )
    parser.add_argument("--research", type=Path, default=Path("config/research_universe.toml"))
    parser.add_argument(
        "--experiment",
        type=Path,
        default=Path("config/ml_experiment_preregistration.proposed.toml"),
    )
    args = parser.parse_args(argv)
    try:
        plan = build_acquisition_plan(
            args.study,
            args.scope,
            args.resources,
            settings_path=args.config,
            research_reference=args.research,
            experiment_path=args.experiment,
        )
        print(_canonical({**plan.document(), "plan_sha256": plan.fingerprint}))
        return 0
    except (ValueError, TypeError, KeyError, OSError, ImportError):
        print("acquisition_plan_invalid")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

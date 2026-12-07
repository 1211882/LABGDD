"""Read-only Linux installation audit; no credentials, approval consumption or provider I/O."""

import argparse
import importlib.metadata
import json
import os
import site
import sys
from pathlib import Path

SOURCE = "0d0a208f2666b8174dbbbe7088f17fae4f6c40902b6deb3e68074d30de04397c"
VERSIONS = {
    "exchange_calendars": "4.11.2",
    "pyarrow": "21.0.0",
    "numpy": "2.3.4",
    "pandas": "2.3.3",
    "tzdata": "2025.2",
    "korean-lunar-calendar": "0.4.0",
    "pyluach": "2.3.0",
    "python-dateutil": "4.0.0",
    "pytz": "2026.6",
    "toolz": "1.2.0",
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--expect-unconfigured", action="store_true")
    args = parser.parse_args()
    try:
        if sys.platform != "linux" or sys.version_info[:2] != (3, 11):
            raise ValueError
        import labgdd
        from labgdd.ml.acquisition_production import _CONFIGS, _deployment
        from labgdd.ml.pilot_release import BROKER, SSH_KEYGEN, SUDO, protected
        from labgdd.processing.expected_gold import _source_sha256

        protected(Path(__file__))
        protected(Path(sys.executable))  # Provision the venv with --copies, not mutable links.
        package = Path(str(labgdd.__file__)).parent
        protected(package, directory=True)
        for path in package.rglob("*.py"):
            protected(path)
        # Dependencies are privileged imports too, including native extension libraries.
        for location in site.getsitepackages():
            base = Path(location)
            protected(base, directory=True)
            for path in base.rglob("*"):
                protected(path, directory=path.is_dir())
        protected(args.project, directory=True)
        for name in _CONFIGS:
            protected(args.project / "config" / name)
        for path in (BROKER, SSH_KEYGEN, SUDO):
            protected(path)
            if not os.access(path, os.X_OK):
                raise ValueError
        if _source_sha256() != SOURCE:
            raise ValueError
        if any(importlib.metadata.version(name) != version for name, version in VERSIONS.items()):
            raise ValueError
        services = _deployment()
        if args.expect_unconfigured and services is not None:
            raise ValueError
        print(
            json.dumps(
                {
                    "installation": "verified",
                    "source_sha256": SOURCE,
                    "runtime_versions": VERSIONS,
                    "trust": "unconfigured"
                    if services is None
                    else "configured_requires_independent_approval",
                    "execution_authorized": False,
                    "publication_authorized": False,
                    "credential_values": "unread",
                    "limits": "metadata_and_ownership_audit_not_storage_or_admin_custody_proof",
                },
                sort_keys=True,
            )
        )
        return 0
    except Exception:
        print("pilot_installation_verification_failed")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

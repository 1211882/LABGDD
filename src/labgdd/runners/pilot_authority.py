"""Target for an independently installed root-owned broker wrapper; never a signer."""

from labgdd.ml.pilot_release import broker_main

if __name__ == "__main__":
    raise SystemExit(broker_main())

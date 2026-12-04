"""Command line interface: ``python -m labflow protocol.yaml``."""

import argparse
import sys

from .protocol import ProtocolError, load_protocol
from .simulator import SimulationError, simulate


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="labflow", description="Validate and simulate a lab protocol."
    )
    parser.add_argument("protocol", help="path to a YAML protocol file")
    parser.add_argument(
        "--validate-only", action="store_true", help="only validate, do not simulate"
    )
    args = parser.parse_args(argv)

    try:
        protocol = load_protocol(args.protocol)
    except (OSError, ProtocolError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(f"Protocol '{protocol.name}' is valid ({len(protocol.steps)} steps).")
    if args.validate_only:
        return 0

    try:
        result = simulate(protocol)
    except SimulationError as exc:
        print(f"simulation error: {exc}", file=sys.stderr)
        return 2

    print("\n".join(result.log))
    print(f"Total simulated time: {result.elapsed_seconds:.1f} s")
    for name, litres in result.volumes.items():
        print(f"  {name}: {litres * 1e6:.1f} uL")
    return 0


if __name__ == "__main__":
    sys.exit(main())

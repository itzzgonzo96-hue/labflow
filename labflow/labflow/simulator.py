"""Step-by-step simulation of a validated protocol."""

from dataclasses import dataclass, field

# Assumed durations, in seconds.
MIX_CYCLE_SECONDS = 5.0
TRANSFER_SECONDS = 2.0


class SimulationError(RuntimeError):
    """Raised when a step cannot be executed (e.g. insufficient liquid)."""


@dataclass
class SimulationResult:
    log: list = field(default_factory=list)
    volumes: dict = field(default_factory=dict)  # litres
    elapsed_seconds: float = 0.0


def _fmt_ul(litres):
    return f"{litres * 1e6:.1f} uL"


def simulate(protocol):
    """Run ``protocol`` against a virtual deck and return a SimulationResult.

    The simulation is deterministic: the same protocol always produces the
    same log, which makes experiments reproducible and testable.
    """
    volumes = dict(protocol.labware)
    elapsed = 0.0
    log = []

    def require(name, step):
        if name not in volumes:
            raise SimulationError(f"step {step.index}: unknown labware '{name}'")

    for step in protocol.steps:
        p = step.params
        if step.action == "transfer":
            require(p["source"], step)
            require(p["destination"], step)
            if volumes[p["source"]] + 1e-12 < p["volume"]:
                raise SimulationError(
                    f"step {step.index}: '{p['source']}' holds "
                    f"{_fmt_ul(volumes[p['source']])}, needs {_fmt_ul(p['volume'])}"
                )
            volumes[p["source"]] -= p["volume"]
            volumes[p["destination"]] += p["volume"]
            elapsed += TRANSFER_SECONDS
            msg = f"transfer {_fmt_ul(p['volume'])} {p['source']} -> {p['destination']}"
        elif step.action == "mix":
            require(p["target"], step)
            if volumes[p["target"]] <= 0:
                raise SimulationError(f"step {step.index}: cannot mix empty '{p['target']}'")
            elapsed += p["cycles"] * MIX_CYCLE_SECONDS
            msg = f"mix {p['target']} x{p['cycles']}"
        elif step.action == "incubate":
            require(p["target"], step)
            if volumes[p["target"]] <= 0:
                raise SimulationError(f"step {step.index}: cannot incubate empty '{p['target']}'")
            elapsed += p["duration"]
            msg = f"incubate {p['target']} at {p['temperature']:.1f} C for {p['duration']:.0f} s"
        else:  # wait
            elapsed += p["duration"]
            msg = f"wait {p['duration']:.0f} s"
        log.append(f"[t={elapsed:8.1f}s] step {step.index}: {msg}")

    return SimulationResult(log=log, volumes=volumes, elapsed_seconds=elapsed)

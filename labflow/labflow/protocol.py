"""Loading and validation of protocol definitions."""

from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .units import UnitError, parse_quantity

# action -> {field: kind}; "kind" is a unit kind, "name" or "int".
_SCHEMA = {
    "transfer": {"source": "name", "destination": "name", "volume": "volume"},
    "mix": {"target": "name", "cycles": "int"},
    "incubate": {"target": "name", "temperature": "temperature", "duration": "time"},
    "wait": {"duration": "time"},
}

_TEMPERATURE_RANGE_C = (-80.0, 150.0)


class ProtocolError(ValueError):
    """Raised when a protocol definition is invalid."""


@dataclass
class Step:
    index: int
    action: str
    params: dict


@dataclass
class Protocol:
    name: str
    labware: dict = field(default_factory=dict)  # name -> initial volume (L)
    steps: list = field(default_factory=list)


def _parse_value(kind, value, where):
    try:
        if kind == "name":
            if not isinstance(value, str) or not value:
                raise ProtocolError(f"{where}: expected a non-empty name")
            return value
        if kind == "int":
            if isinstance(value, bool) or not isinstance(value, int) or value < 1:
                raise ProtocolError(f"{where}: expected a positive integer")
            return value
        number = parse_quantity(value, kind)
        if kind in ("volume", "time") and number <= 0:
            raise ProtocolError(f"{where}: must be greater than zero")
        if kind == "temperature":
            low, high = _TEMPERATURE_RANGE_C
            if not low <= number <= high:
                raise ProtocolError(f"{where}: outside {low} to {high} C")
        return number
    except UnitError as exc:
        raise ProtocolError(f"{where}: {exc}") from exc


def parse_protocol(data):
    """Validate a dict (e.g. loaded from YAML) and return a Protocol."""
    if not isinstance(data, dict):
        raise ProtocolError("protocol must be a mapping")
    name = data.get("name")
    if not isinstance(name, str) or not name:
        raise ProtocolError("protocol needs a non-empty 'name'")

    labware = {}
    for item, volume in (data.get("labware") or {}).items():
        try:
            labware[item] = parse_quantity(volume, "volume")
        except UnitError as exc:
            raise ProtocolError(f"labware '{item}': {exc}") from exc
        if labware[item] < 0:
            raise ProtocolError(f"labware '{item}': volume cannot be negative")

    raw_steps = data.get("steps")
    if not isinstance(raw_steps, list) or not raw_steps:
        raise ProtocolError("protocol needs a non-empty list of 'steps'")

    steps = []
    for i, raw in enumerate(raw_steps, start=1):
        if not isinstance(raw, dict) or "action" not in raw:
            raise ProtocolError(f"step {i}: missing 'action'")
        action = raw["action"]
        if action not in _SCHEMA:
            raise ProtocolError(
                f"step {i}: unknown action {action!r} (allowed: {', '.join(sorted(_SCHEMA))})"
            )
        params = {}
        for key, kind in _SCHEMA[action].items():
            if key not in raw:
                raise ProtocolError(f"step {i} ({action}): missing '{key}'")
            params[key] = _parse_value(kind, raw[key], f"step {i} ({action}) '{key}'")
        extra = set(raw) - set(_SCHEMA[action]) - {"action"}
        if extra:
            raise ProtocolError(f"step {i} ({action}): unexpected field(s) {sorted(extra)}")
        steps.append(Step(index=i, action=action, params=params))

    return Protocol(name=name, labware=labware, steps=steps)


def load_protocol(path):
    """Load and validate a protocol from a YAML file."""
    text = Path(path).read_text(encoding="utf-8")
    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        raise ProtocolError(f"invalid YAML: {exc}") from exc
    return parse_protocol(data)

"""Parsing of physical quantities such as "50 uL", "37 C" or "10 min".

Values are normalised to base units: litres, seconds and degrees Celsius.
"""

import re

_FACTORS = {
    "volume": {"uL": 1e-6, "mL": 1e-3, "L": 1.0},
    "time": {"s": 1.0, "min": 60.0, "h": 3600.0},
    "temperature": {"C": 1.0},
}

_PATTERN = re.compile(r"^\s*(-?\d+(?:\.\d+)?)\s*([A-Za-z]+)\s*$")


class UnitError(ValueError):
    """Raised when a quantity cannot be parsed or has the wrong unit."""


def parse_quantity(text, kind):
    """Parse ``text`` as a quantity of ``kind`` and return it in base units.

    ``kind`` is one of ``"volume"`` (litres), ``"time"`` (seconds) or
    ``"temperature"`` (degrees Celsius).
    """
    if kind not in _FACTORS:
        raise UnitError(f"unknown quantity kind: {kind!r}")
    if not isinstance(text, str):
        raise UnitError(f"expected a string like '50 uL', got {text!r}")
    match = _PATTERN.match(text)
    if not match:
        raise UnitError(f"cannot parse quantity: {text!r}")
    value, unit = float(match.group(1)), match.group(2)
    factors = _FACTORS[kind]
    if unit not in factors:
        allowed = ", ".join(sorted(factors))
        raise UnitError(f"invalid {kind} unit {unit!r} (allowed: {allowed})")
    return value * factors[unit]

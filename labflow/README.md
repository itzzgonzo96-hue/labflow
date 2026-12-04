# labflow

YAML-based protocol parser and simulator for lab automation and
robot-driven experiments.

> **Status:** early-stage prototype. APIs may change.

## Why

Small labs and makers often lack affordable tooling to validate
automated experiment protocols before running them on real hardware.
labflow provides a free, reproducible way to define, check and
simulate protocols step by step.

## Features

- [x] Protocol definition in YAML (`transfer`, `mix`, `incubate`, `wait`)
- [x] Schema validation with clear, step-numbered error messages
- [x] Deterministic step-by-step simulator with an execution log
- [x] Unit handling for volumes (uL, mL, L), temperatures (C) and durations (s, min, h)
- [x] Test suite and CI
- [ ] Hardware abstraction layer (liquid-handling arms)
- [ ] More actions (centrifuge, shake, read plate)
- [ ] Labware capacity checks

## Installation

```bash
git clone https://github.com/YOUR-USERNAME/labflow
cd labflow
pip install -e ".[dev]"
```

## Usage

```bash
python -m labflow examples/simple-dilution.yaml
python -m labflow examples/simple-dilution.yaml --validate-only
```

Example protocol:

```yaml
name: simple-dilution
labware:
  reagent_A: 1 mL
  well_A1: 0 uL
steps:
  - action: transfer
    source: reagent_A
    destination: well_A1
    volume: 50 uL
  - action: mix
    target: well_A1
    cycles: 3
  - action: incubate
    target: well_A1
    temperature: 37 C
    duration: 10 min
```

Output:

```
Protocol 'simple-dilution' is valid (3 steps).
[t=     2.0s] step 1: transfer 50.0 uL reagent_A -> well_A1
[t=    17.0s] step 2: mix well_A1 x3
[t=   617.0s] step 3: incubate well_A1 at 37.0 C for 600 s
```

## Running the tests

```bash
python -m pytest
```

## Roadmap

1. Hardware abstraction layer for liquid-handling arms
2. Additional actions and labware capacity checks
3. Documentation and more example protocols

## Contributing

Issues and pull requests are welcome.

## License

MIT

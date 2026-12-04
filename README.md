# labflow

YAML-based protocol parser and simulator for lab automation and
robot-driven experiments.

> **Status:** early-stage prototype. APIs may change.

## Why

Small labs and makers often lack affordable tooling to validate
automated experiment protocols before running them on real hardware.
labflow aims to provide a free, reproducible way to define, check and
simulate protocols step by step.

## Features (planned for v0.1)

- [ ] Protocol definition in YAML (transfer, mix, incubate, wait)
- [ ] Schema validation with clear error messages
- [ ] Step-by-step simulator with reproducible execution log
- [ ] Unit handling for volumes, temperatures and durations
- [ ] Test suite and CI

## Example protocol

```yaml
name: simple-dilution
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

## Roadmap

1. Parser and validator
2. Simulator and execution log
3. Hardware abstraction layer (liquid-handling arms)
4. Documentation and examples

## Installation

Coming with the first release.

## Contributing

Issues and pull requests are welcome.

## License

MIT

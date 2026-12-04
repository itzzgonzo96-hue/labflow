import unittest

from labflow import SimulationError, parse_protocol, simulate


def make(steps, labware=None):
    return parse_protocol(
        {"name": "t", "labware": labware or {"a": "100 uL", "b": "0 uL"}, "steps": steps}
    )


class TestSimulator(unittest.TestCase):
    def test_transfer_moves_volume(self):
        result = simulate(
            make([{"action": "transfer", "source": "a", "destination": "b", "volume": "40 uL"}])
        )
        self.assertAlmostEqual(result.volumes["a"], 60e-6)
        self.assertAlmostEqual(result.volumes["b"], 40e-6)

    def test_insufficient_volume(self):
        with self.assertRaises(SimulationError):
            simulate(
                make([{"action": "transfer", "source": "a", "destination": "b", "volume": "1 mL"}])
            )

    def test_unknown_labware(self):
        with self.assertRaises(SimulationError):
            simulate(
                make([{"action": "transfer", "source": "zz", "destination": "b", "volume": "1 uL"}])
            )

    def test_cannot_mix_empty(self):
        with self.assertRaises(SimulationError):
            simulate(make([{"action": "mix", "target": "b", "cycles": 1}]))

    def test_elapsed_time(self):
        result = simulate(
            make(
                [
                    {"action": "transfer", "source": "a", "destination": "b", "volume": "10 uL"},
                    {"action": "mix", "target": "b", "cycles": 2},
                    {"action": "wait", "duration": "1 min"},
                ]
            )
        )
        self.assertEqual(result.elapsed_seconds, 2.0 + 10.0 + 60.0)
        self.assertEqual(len(result.log), 3)

    def test_deterministic(self):
        protocol = make(
            [{"action": "transfer", "source": "a", "destination": "b", "volume": "10 uL"}]
        )
        self.assertEqual(simulate(protocol).log, simulate(protocol).log)


if __name__ == "__main__":
    unittest.main()

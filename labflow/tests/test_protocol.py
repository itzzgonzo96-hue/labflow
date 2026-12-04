import copy
import unittest
from pathlib import Path

from labflow import ProtocolError, load_protocol, parse_protocol

VALID = {
    "name": "t",
    "labware": {"a": "1 mL", "b": "0 uL"},
    "steps": [
        {"action": "transfer", "source": "a", "destination": "b", "volume": "10 uL"},
        {"action": "mix", "target": "b", "cycles": 2},
        {"action": "incubate", "target": "b", "temperature": "37 C", "duration": "5 min"},
        {"action": "wait", "duration": "30 s"},
    ],
}


class TestProtocol(unittest.TestCase):
    def test_valid_protocol(self):
        protocol = parse_protocol(VALID)
        self.assertEqual(protocol.name, "t")
        self.assertEqual(len(protocol.steps), 4)
        self.assertAlmostEqual(protocol.steps[0].params["volume"], 10e-6)

    def test_example_file_loads(self):
        path = Path(__file__).parent.parent / "examples" / "simple-dilution.yaml"
        self.assertEqual(load_protocol(path).name, "simple-dilution")

    def _broken(self, mutate):
        data = copy.deepcopy(VALID)
        mutate(data)
        with self.assertRaises(ProtocolError):
            parse_protocol(data)

    def test_missing_name(self):
        self._broken(lambda d: d.pop("name"))

    def test_empty_steps(self):
        self._broken(lambda d: d.update(steps=[]))

    def test_unknown_action(self):
        self._broken(lambda d: d["steps"][0].update(action="explode"))

    def test_missing_field(self):
        self._broken(lambda d: d["steps"][0].pop("volume"))

    def test_extra_field(self):
        self._broken(lambda d: d["steps"][1].update(speed=3))

    def test_negative_or_zero_volume(self):
        self._broken(lambda d: d["steps"][0].update(volume="0 uL"))

    def test_bad_cycles(self):
        self._broken(lambda d: d["steps"][1].update(cycles=0))

    def test_temperature_out_of_range(self):
        self._broken(lambda d: d["steps"][2].update(temperature="500 C"))

    def test_bad_unit(self):
        self._broken(lambda d: d["steps"][3].update(duration="5 uL"))


if __name__ == "__main__":
    unittest.main()

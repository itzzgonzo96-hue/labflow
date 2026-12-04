import unittest

from labflow.units import UnitError, parse_quantity


class TestUnits(unittest.TestCase):
    def test_volume_conversion(self):
        self.assertAlmostEqual(parse_quantity("50 uL", "volume"), 50e-6)
        self.assertAlmostEqual(parse_quantity("1 mL", "volume"), 1e-3)
        self.assertAlmostEqual(parse_quantity("2 L", "volume"), 2.0)

    def test_time_conversion(self):
        self.assertEqual(parse_quantity("10 min", "time"), 600.0)
        self.assertEqual(parse_quantity("1 h", "time"), 3600.0)
        self.assertEqual(parse_quantity("30s", "time"), 30.0)

    def test_temperature(self):
        self.assertEqual(parse_quantity("37 C", "temperature"), 37.0)

    def test_wrong_unit_kind(self):
        with self.assertRaises(UnitError):
            parse_quantity("10 min", "volume")

    def test_bad_text(self):
        for bad in ("fifty uL", "", "10", 10, None):
            with self.assertRaises(UnitError):
                parse_quantity(bad, "volume")

    def test_unknown_kind(self):
        with self.assertRaises(UnitError):
            parse_quantity("1 m", "length")


if __name__ == "__main__":
    unittest.main()

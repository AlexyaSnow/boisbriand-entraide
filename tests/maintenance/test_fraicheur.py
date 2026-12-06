import sys
import unittest
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[2] / "scripts")
)

from fraicheur import classify, source_epoch, evaluate


class FreshnessTests(unittest.TestCase):

    def test_boundaries(self):
        cases = [
            (-1, 2),
            (0, 0),
            (1, 0),
            (1799, 0),
            (1800, 0),
            (2699, 0),
            (2700, 1),
            (2701, 1),
            (3599, 1),
            (3600, 2),
            (3601, 2),
            (172800, 2),
        ]

        for age, expected in cases:
            with self.subTest(age=age):
                self.assertEqual(classify(age), expected)

    def test_invalid_names(self):
        for name in (
            "",
            "abc",
            "20260230-120000",
            "20261301-120000",
            "20261205-250000",
        ):
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    source_epoch(name)

    def test_dst_nonexistent(self):
        with self.assertRaises(ValueError):
            source_epoch("20260308-023000")

    def test_dst_ambiguous(self):
        self.assertEqual(
            source_epoch("20261101-013000"),
            1793511000,
        )

    def test_recent_replication_old_archive(self):
        name = "20261205-080000"
        source = source_epoch(name)
        now = source + 55800

        self.assertEqual(
            evaluate(name, now, now - 1),
            (55800, 2),
        )

    def test_future_archive(self):
        name = "20261205-080000"

        with self.assertRaises(ValueError):
            evaluate(name, source_epoch(name) - 1)

    def test_replication_before_source(self):
        name = "20261205-080000"
        source = source_epoch(name)

        with self.assertRaises(ValueError):
            evaluate(name, source + 60, source - 1)

    def test_replication_future(self):
        name = "20261205-080000"
        source = source_epoch(name)

        with self.assertRaises(ValueError):
            evaluate(name, source + 60, source + 61)

    def test_normal_replication(self):
        name = "20261205-080000"
        source = source_epoch(name)

        self.assertEqual(
            evaluate(name, source + 1800, source + 15),
            (1800, 0),
        )


if __name__ == "__main__":
    unittest.main()

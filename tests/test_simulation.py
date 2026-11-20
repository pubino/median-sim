import json
import math
import subprocess
import tempfile
import unittest
from pathlib import Path

from web.simulation import analyze, weiszfeld_step

ROOT = Path(__file__).resolve().parents[1]


class MedianTest(unittest.TestCase):
    def test_matches_java_samples_and_all_ten_iterations(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            subprocess.run(
                [
                    "javac",
                    "--release",
                    "25",
                    "-d",
                    directory,
                    *sorted((ROOT / "myutil").glob("*.java")),
                    ROOT / "median/Median.java",
                    ROOT / "tests/MedianReference.java",
                ],
                check=True,
                timeout=30,
            )
            output = subprocess.check_output(
                [
                    "java",
                    "-Djava.awt.headless=true",
                    "--add-opens",
                    "java.base/java.lang=ALL-UNNAMED",
                    "-cp",
                    directory,
                    "median.MedianReference",
                ],
                text=True,
                timeout=30,
            )
        models = [
            analyze(json.dumps(case)) for case in ((10, 524), (7, 0), (100, 2**32 - 1))
        ]
        lines = output.splitlines()
        self.assertEqual(len(lines), 117 + 3 + 33)
        for line in lines:
            kind, case, position, *expected = line.split(",")
            points, center, coordinate_median, iterations = models[int(case)]
            actual: tuple[float, ...]
            if kind == "POINT":
                actual = points[int(position)]
            elif kind == "CENTER":
                actual = (*center[0], *coordinate_median[0])
            else:
                self.assertEqual(kind, "ITERATE")
                actual = iterations[int(position)][0]
            with self.subTest(kind=kind, case=case, position=position):
                for value, reference in zip(actual, expected, strict=True):
                    self.assertTrue(
                        math.isclose(
                            value, float(reference), rel_tol=2e-12, abs_tol=2e-12
                        ),
                        f"got {value}, expected {reference}",
                    )

    def test_coincident_samples_and_descent(self) -> None:
        points, _, _, path = analyze("[1,524]")
        self.assertEqual(path, [(points[0], 0.0)] * 11)
        self.assertEqual(weiszfeld_step([(0, 0), (1, 0), (2, 0)], (0, 0)), (2 / 3, 0))
        _, _, _, iterations = analyze("[100,524]")
        distances = [estimate[1] for estimate in iterations]
        self.assertEqual(distances, sorted(distances, reverse=True))

    def test_rejects_out_of_range_inputs(self) -> None:
        for bad in ("[101,524]", "[0,0]", "[10,-1]", "[1.5,0]", "[1,1e400]"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                analyze(bad)

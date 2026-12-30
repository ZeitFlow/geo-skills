import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

EXAMPLE = Path(__file__).resolve().parents[1] / "examples/dawarich"


class DawarichTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.source = Path(temp.name) / "points.json"
        self.output = Path(temp.name) / "five-stops.csv"
        self.data = json.loads((EXAMPLE / "points.json").read_text(encoding="utf-8"))

    def run_script(self, picks=(1, 2, 3, 4, 5)):
        self.source.write_text(json.dumps(self.data), encoding="utf-8")
        return subprocess.run(
            [sys.executable, EXAMPLE / "select_stops.py", self.source,
             "--pick", *map(str, picks), "--out", self.output],
            capture_output=True, text=True, cwd=self.source.parent,
        )

    def test_sample_preserves_only_selected_coordinates_in_requested_order(self):
        self.data["features"][0]["properties"]["name"] = "PRIVATE"
        self.data["features"].append({"type": "Feature", "geometry": None})
        result = self.run_script((5, 1, 2, 3, 4))
        self.assertEqual(result.returncode, 0, result.stderr)
        with self.output.open(encoding="utf-8", newline="") as output:
            rows = list(csv.reader(output))
        self.assertEqual(rows[0], ["file_id", "latitude", "longitude"])
        self.assertEqual(len(rows), 6)
        for i, index in enumerate((4, 0, 1, 2, 3), 1):
            lon, lat = self.data["features"][index]["geometry"]["coordinates"]
            self.assertEqual(rows[i], [f"stop_{i}", str(lat), str(lon)])
        self.assertEqual(json.loads(self.source.read_text(encoding="utf-8")), self.data)
        original = self.output.read_bytes()
        self.assertNotEqual(self.run_script().returncode, 0)
        self.assertEqual(self.output.read_bytes(), original)

    def test_invalid_selections_leave_no_file(self):
        for picks in [(0, 2, 3, 4, 5), (1, 2, 3, 4, 6), (1, 2, 3, 4, 4), (1, 2)]:
            with self.subTest(picks=picks):
                self.assertNotEqual(self.run_script(picks).returncode, 0)
                self.assertFalse(self.output.exists())

    def test_invalid_geometry_cannot_fall_back_to_properties(self):
        for coord in [None, [True, 1], [1, 91], [-181, 1], [1, 2, 3]]:
            with self.subTest(coord=coord):
                self.data["features"][0]["geometry"]["coordinates"] = coord
                self.assertNotEqual(self.run_script().returncode, 0)
                self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()

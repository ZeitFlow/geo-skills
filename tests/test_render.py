import html
import itertools
import json
import math
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/map-my-list/scripts/render.py"
POINT = {"label": "Zero", "latitude": 0, "longitude": 0, "status": "matched"}


class RenderTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.source = Path(temp.name) / "places.json"
        self.output = Path(temp.name) / "my map"

    def run_script(self, rows, *flags, ok=True):
        self.source.write_text(json.dumps(rows), encoding="utf-8")
        result = subprocess.run(
            [sys.executable, SCRIPT, self.source, "--out", self.output, *flags],
            capture_output=True, text=True, cwd=self.source.parent,
        )
        if not ok:
            self.assertNotEqual(result.returncode, 0)
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        return ((self.output / "index.html").read_text(encoding="utf-8"),
                json.loads((self.output / "places.geojson").read_text(encoding="utf-8")))

    def test_example_preserves_order_attribution_and_unmatched_rows(self):
        rows = json.loads((ROOT / "examples/places.json").read_text(encoding="utf-8"))
        html, geo = self.run_script(rows)
        self.assertEqual(len(geo["features"]), 4)
        self.assertEqual(geo["features"][0]["geometry"]["coordinates"], [2.3415715, 48.8867054])
        self.assertIsNone(geo["features"][3]["geometry"])
        self.assertIn("© OpenStreetMap contributors", html)
        self.assertIn("utm_source=shared_map", html)
        self.assertIn("3 of 4 mapped", html)
        self.assertNotRegex(html, r"(?:src=|fetch\(|https?://[^\s]+\.(?:png|js|css))")

    def test_escaped_labels_and_no_share(self):
        label = '<script>alert(1)</script> & "Hello"'
        html, geo = self.run_script([{**POINT, "label": label, "secret": "DO_NOT_COPY"}],
                                    "--no-share-link")
        self.assertNotIn(label, html)
        self.assertIn("&lt;script&gt;", html)
        self.assertNotIn("DO_NOT_COPY", html + str(geo))
        self.assertNotIn("chibigeo.com", html)
        self.assertIn("openstreetmap.org/copyright", html)
        self.assertEqual(geo["features"][0]["properties"]["label"], label)

    def test_berlin_pins_and_recipient_link(self):
        venues = json.loads((ROOT / "examples/event/berlin.json").read_text(encoding="utf-8"))
        page, geo = self.run_script(venues)
        self.assertEqual(len(geo["features"]), 5)
        self.assertTrue(all(f["geometry"]["type"] == "Point" for f in geo["features"]))
        pins = [tuple(map(float, xy)) for xy in re.findall(
            r'translate\(([\d.]+) ([\d.]+)\)', page)]
        self.assertEqual(len(pins), 5)
        for a, b in itertools.combinations(pins, 2):
            self.assertGreater(math.dist(a, b), 46)  # Each enlarged pin has a radius of 23.
        self.assertIn('name="referrer" content="no-referrer"', page)
        link = re.search(r'class="make" href="([^"]+)"', page)
        self.assertIsNotNone(link)
        self.assertEqual(html.unescape(link.group(1)),
                         "https://chibigeo.com/agents/?utm_source=shared_map&utm_medium=referral"
                         "&utm_campaign=geo_agents_referral_2701&utm_content=make_yours")
        self.assertEqual(geo["attribution"], "© OpenStreetMap contributors")

    def test_no_confirmed_matches(self):
        html, geo = self.run_script([{"label": "Unknown", "status": "not_found"}])
        self.assertIn("No confirmed locations", html)
        self.assertIsNone(geo["features"][0]["geometry"])

    def test_rejects_bad_coordinates_status_or_credentials_before_writing(self):
        for extra in [{"latitude": True}, {"longitude": float("nan")}, {"latitude": -91},
                      {"longitude": 181}, {"status": "maybe"}, {"status": "ambiguous"},
                      {"label": "ck_example12345678"}, {"label": " "}]:
            with self.subTest(extra=extra):
                self.run_script([{**POINT, **extra}], ok=False)
                self.assertFalse(self.output.exists())

    def test_dateline_and_duplicate_points(self):
        html, geo = self.run_script([{**POINT, "longitude": lon, "latitude": 45}
                                     for lon in (179.9, -179.9, 179.9)])
        self.assertEqual(len(geo["features"]), 3)
        coords = re.findall(r'translate\(([\d.]+) ([\d.]+)\)', html)
        self.assertEqual(coords[0], coords[2])
        self.assertLess(float(coords[0][0]), float(coords[1][0]))
        self.assertNotIn('class="land"', html)

    def test_existing_directory_is_untouched(self):
        self.output.mkdir()
        original = self.output / "index.html"
        original.write_text("original", encoding="utf-8")
        self.run_script([POINT], ok=False)
        self.assertEqual(original.read_text(encoding="utf-8"), "original")


if __name__ == "__main__":
    unittest.main()

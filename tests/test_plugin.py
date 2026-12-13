import hashlib
import json
import unittest
import zipfile
from pathlib import Path

from tools.build import ROOT, build


class PluginTests(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads((ROOT / "kiosk-satellite-plugin.json").read_text())

    def test_manifest_assets_and_dashboard(self):
        manifest = self.manifest
        self.assertEqual(set(manifest["capabilities"]), {"dashboard.card", "dashboard.skin", "dashboard.template"})
        self.assertNotIn("entryClass", manifest)
        dashboard = manifest["dashboard"]
        for category, field in (("cards", "template"), ("skins", "skin"), ("templates", "template")):
            for entry in dashboard[category]:
                self.assertIsInstance(json.loads((ROOT / "assets" / entry[field]).read_text()), dict)
        template_entry = dashboard["templates"][0]
        self.assertIn(template_entry["skin"], {skin["key"] for skin in dashboard["skins"]})
        template = json.loads((ROOT / "assets" / template_entry["template"]).read_text())
        swipe = template["views"][0]["sections"][0]["cards"][0]
        self.assertEqual(swipe["type"], "swipe")
        self.assertEqual({card["face"] for card in swipe["cards"]},
                         {"analog", "analog-round", "digital", "full-analog", "full-digital"})
        self.assertTrue(all(card["type"] == "plugin:clock-radio-lite/standby" for card in swipe["cards"]))

    def test_package_matches_review_manifest_and_checksum(self):
        package = build(ROOT, self.manifest["version"])
        with zipfile.ZipFile(package) as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual(archive.read("kiosk-satellite-plugin.json"),
                             (ROOT / "kiosk-satellite-plugin.json").read_bytes())
            self.assertIn("assets/templates/standby.json", archive.namelist())
            self.assertIn("assets/cards/standby.json", archive.namelist())
            self.assertIn("assets/skins/standby.json", archive.namelist())
            self.assertNotIn("plugin.jar", archive.namelist())
        checksum = package.with_suffix(".zip.sha256").read_text()
        self.assertEqual(checksum, f"{hashlib.sha256(package.read_bytes()).hexdigest()}  {package.name}\n")
        self.assertEqual((ROOT / "dist/kiosk-satellite-plugin.json").read_bytes(),
                         (ROOT / "kiosk-satellite-plugin.json").read_bytes())

    def test_release_tag_must_match_manifest(self):
        with self.assertRaises(ValueError):
            build(ROOT, "99.0.0")
        with self.assertRaises(ValueError):
            build(ROOT, "../0.3.0")


if __name__ == "__main__":
    unittest.main()

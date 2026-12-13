import hashlib
import json
import unittest
import zipfile

from tools.build import ROOT, build
from tools.export_dashboard import export_dashboard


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
        self.assertIn(dashboard["templates"][0]["skin"], {skin["key"] for skin in dashboard["skins"]})

    def test_all_clock_layouts_are_reachable_in_the_template(self):
        manifest_dashboard = self.manifest["dashboard"]
        entry = manifest_dashboard["templates"][0]
        template = json.loads((ROOT / "assets" / entry["template"]).read_text())
        settings = {setting["key"]: setting for setting in manifest_dashboard["cards"][0]["settings"]}
        faces = ["analog", "analog-round", "digital"]
        views = template["views"]
        dock = template["docks"][0]["cards"][0]
        self.assertEqual([button["navigation_path"] for button in dock["buttons"]],
                         [view["path"] for view in views])
        self.assertEqual(views[-1]["path"], "controls")
        for view, widget in zip(views[:-1], ["calendar", "date-calendar", "date", "weather", "none"], strict=True):
            with self.subTest(view=view["path"]):
                swipe = view["sections"][0]["cards"][0]
                self.assertEqual(swipe["type"], "swipe")
                self.assertTrue(swipe["loop"] and swipe["show_dots"])
                expected_faces = faces + ["full-analog", "full-digital"] if widget == "none" else faces
                self.assertEqual([card["face"] for card in swipe["cards"]], expected_faces)
                for card in swipe["cards"]:
                    self.assertEqual(card["type"], "plugin:clock-radio-lite/standby")
                    self.assertEqual(card["widget"], widget)
                    for field in ("face", "widget", "palette"):
                        self.assertIn(card[field], {option["value"] for option in settings[field]["options"]})
                    if widget == "weather":
                        self.assertNotIn("entity", card)  # Keep the weather layouts without a site-specific entity.

    def test_import_file_matches_the_plugin_template(self):
        imported = json.loads((ROOT / "clock-radio-standby.json").read_text())
        self.assertEqual(imported, export_dashboard())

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
            build(ROOT, "../0.4.0")


if __name__ == "__main__":
    unittest.main()

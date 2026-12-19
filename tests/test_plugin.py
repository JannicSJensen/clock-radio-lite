import hashlib
import json
import unittest
import zipfile

from tools.build import ROOT, build
from tools.export_dashboard import export_dashboard
from tools.split_cards import split_cards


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

    def test_clock_and_widget_can_be_swiped_independently(self):
        manifest_dashboard = self.manifest["dashboard"]
        entry = manifest_dashboard["templates"][0]
        template = json.loads((ROOT / "assets" / entry["template"]).read_text())
        definitions = {card["key"]: card for card in manifest_dashboard["cards"]}
        views = template["views"]
        self.assertFalse(template.get("docks"))
        self.assertEqual([view["path"] for view in views], ["clock", "controls"])
        self.assertEqual(views[0]["max_columns"], 2)
        sections = views[0]["sections"]
        self.assertEqual(len(sections), 2)
        expected = [
            ("clock", "face", {"analog", "analog-round", "digital", "full-analog", "full-digital"}),
            ("widget", "widget", {"calendar", "date-calendar", "date", "weather", "none"}),
        ]
        for section, (key, field, values) in zip(sections, expected):
            self.assertEqual(len(section["cards"]), 1)
            swipe = section["cards"][0]
            self.assertEqual(swipe["type"], "swipe")
            self.assertTrue(swipe["loop"] and swipe["show_dots"])
            self.assertEqual(swipe["grid_options"], {"columns": 12, "rows": 9})
            cards = swipe["cards"]
            self.assertEqual(len(cards), len(values))
            self.assertEqual({card[field] for card in cards}, values)
            settings = {setting["key"]: setting for setting in definitions[key]["settings"]}
            for card in cards:
                with self.subTest(name=card["name"]):
                    self.assertEqual(card["type"], f"plugin:clock-radio-lite/{key}")
                    self.assertEqual(card["grid_options"], swipe["grid_options"])
                    self.assertEqual(card["hold_action"],
                                     {"action": "navigate", "navigation_path": "controls"})
                    for option_field in (field, "palette"):
                        self.assertIn(card[option_field],
                                      {option["value"] for option in settings[option_field]["options"]})
                    if card.get("widget") == "weather":
                        self.assertNotIn("entity", card)
        back = views[1]["sections"][0]["cards"][0]
        self.assertEqual(back["tap_action"], {"action": "navigate", "navigation_path": "clock"})

    def test_split_card_assets_match_combined_card(self):
        for name, card in split_cards().items():
            with self.subTest(name=name):
                self.assertEqual(json.loads((ROOT / "assets/cards" / name).read_text()), card)
                self.assertEqual(card["view_box"], [550, 550])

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
            self.assertIn("assets/cards/clock.json", archive.namelist())
            self.assertIn("assets/cards/widget.json", archive.namelist())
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

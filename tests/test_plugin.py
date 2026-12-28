import ast
import hashlib
import io
import json
import math
import os
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path
from types import SimpleNamespace

from tools.build import ROOT, build
from tools.export_dashboard import export_dashboard
from tools.split_cards import split_cards


class PluginTests(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads((ROOT / "kiosk-satellite-plugin.json").read_text())

    def test_manifest_assets_and_dashboard(self):
        manifest = self.manifest
        self.assertEqual(set(manifest["capabilities"]), {"dashboard.card", "dashboard.skin", "dashboard.template", "host.read"})
        self.assertEqual(manifest["entryClass"], "io.github.jannicsjensen.clockradio.LanguageSettings")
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
        self.assertEqual([view["path"] for view in views],
                         ["clock", "full-screen-clock"])
        self.assertEqual(views[0]["max_columns"], 2)
        self.assertEqual(views[0]["margins"]["top"], 0)
        sections = views[0]["sections"]
        self.assertEqual(len(sections), 2)
        expected = [
            ("clock", "face", {"analog", "analog-round", "digital", "digital-square", "full-analog", "full-digital"}, 10),
            ("widget", "widget", {"calendar", "date-calendar", "date", "large-date", "weather", "none"}, 10),
        ]
        for section, (key, field, values, rows) in zip(sections, expected):
            swipe = next(card for card in section["cards"] if card["type"] == "swipe")
            self.assertEqual(swipe["type"], "swipe")
            self.assertTrue(swipe["loop"])
            self.assertIs(swipe["show_dots"], False)
            self.assertEqual(swipe["grid_options"], {"columns": 12, "rows": rows})
            cards = swipe["cards"]
            extra_types = {"plugin:clock-radio-lite/flip-clock", "plugin:clock-radio-lite/stacked-clock"}
            ordinary_cards = [card for card in cards if card["type"] not in extra_types]
            self.assertEqual(len(ordinary_cards), len(values))
            self.assertEqual({card[field] for card in ordinary_cards}, values)
            settings = {setting["key"]: setting for setting in definitions[key]["settings"]}
            for card in ordinary_cards:
                with self.subTest(name=card["name"]):
                    self.assertEqual(card["type"], f"plugin:clock-radio-lite/{key}")
                    self.assertEqual(card["grid_options"], swipe["grid_options"])
                    self.assertNotIn("hold_action", card)
                    if key == "clock":
                        self.assertEqual(card["time_format"], "24")
                    for option_field in (field, "palette"):
                        self.assertIn(card[option_field],
                                      {option["value"] for option in settings[option_field]["options"]})
                    if card.get("widget") == "weather":
                        self.assertNotIn("entity", card)
            for extra_type in extra_types:
                extra_cards = [card for card in cards if card["type"] == extra_type]
                self.assertEqual(len(extra_cards), 1 if key == "clock" else 0)
                for card in extra_cards:
                    self.assertEqual(card["grid_options"], swipe["grid_options"])
                    self.assertEqual(card["palette"], "scheduled")
                    self.assertEqual(card["time_format"], "24")
        self.assertEqual(sections[0]["cards"][1],
                         {"type": "separator", "separator_style": "space", "height": 40})
        # Matching card position and height centers the clock and portrait widget together.
        self.assertEqual(len(sections[0]["cards"]), 2)
        self.assertEqual(len(sections[1]["cards"]), 2)
        self.assertEqual(sections[0]["cards"][0]["grid_options"],
                         sections[1]["cards"][0]["grid_options"])
        self.assertEqual(sections[0]["cards"][1], sections[1]["cards"][1])

    def test_full_screen_clock_view_swipes_between_full_faces(self):
        template = json.loads((ROOT / "assets/templates/standby.json").read_text())
        view = next(view for view in template["views"] if view["path"] == "full-screen-clock")
        self.assertEqual(view["max_columns"], 1)
        self.assertEqual(template["screen"], [962, 601])
        self.assertEqual(view["ui_scale"], 100)
        self.assertEqual(view["margins"], {"top": 0, "right": 0, "bottom": 0, "left": 0})
        self.assertEqual(view["spacing"], {"cards": 0, "sections": 0})
        self.assertNotIn("header", view)
        self.assertEqual(len(view["sections"]), 1)
        self.assertEqual(len(view["sections"][0]["cards"]), 2)
        swipe = next(card for card in view["sections"][0]["cards"] if card["type"] == "swipe")
        self.assertEqual(swipe["type"], "swipe")
        self.assertTrue(swipe["loop"])
        self.assertIs(swipe["show_dots"], False)
        self.assertEqual(swipe["grid_options"], {"columns": 12, "rows": 10})
        self.assertEqual({(card["type"], card.get("face")) for card in swipe["cards"]},
                         {("plugin:clock-radio-lite/full-screen-clock", "full-analog"),
                          ("plugin:clock-radio-lite/full-screen-clock", "full-digital"),
                          ("plugin:clock-radio-lite/full-screen-clock", "digital-square"),
                          ("plugin:clock-radio-lite/wide-clock", "analog"),
                          ("plugin:clock-radio-lite/wide-clock", "digital"),
                          ("plugin:clock-radio-lite/green-clock", None),
                          ("plugin:clock-radio-lite/flip-clock", None),
                          ("plugin:clock-radio-lite/heart-clock", None),
                          ("plugin:clock-radio-lite/stacked-full-clock", None)})
        self.assertEqual(len(swipe["cards"]), 9)
        definitions = {card["key"]: card for card in self.manifest["dashboard"]["cards"]}
        for card in swipe["cards"]:
            with self.subTest(face=card["name"]):
                self.assertEqual(card["grid_options"], swipe["grid_options"])
                self.assertEqual(card["palette"], "scheduled")
                self.assertEqual(card["time_format"], "24")
                definition = definitions[card["type"].split("/")[-1]]
                self.assertEqual(definition["size"], swipe["grid_options"])
                asset = json.loads((ROOT / "assets" / definition["template"]).read_text())
                vector = asset.get("child", asset)
                self.assertEqual(vector["view_box"], [962, 560])
                self.assertEqual(vector["fit"], "contain")

    def test_full_screen_return_strip_is_outside_and_above_clock_carousel(self):
        template = json.loads((ROOT / "assets/templates/standby.json").read_text())
        view = next(v for v in template["views"] if v["path"] == "full-screen-clock")
        strip, swipe = view["sections"][0]["cards"]
        self.assertEqual(strip["type"], "separator")
        self.assertEqual(strip["separator_style"], "line")
        self.assertNotIn("name", strip)
        self.assertEqual(strip["icon"], "mdi:gesture-swipe-horizontal")
        self.assertEqual(strip["alignment"], "center")
        self.assertEqual(swipe["type"], "swipe")
        self.assertNotIn(strip, swipe["cards"])
        for row_height, name_size in ((48, 13.5), (56, 14.5)):
            strip_height = 2 * strip["spacing"] + max(22, name_size * 1.5)
            self.assertGreaterEqual(strip_height, 40)
            height = strip_height + swipe["grid_options"]["rows"] * row_height
            self.assertLessEqual(height, 601)

    def test_echo_show_8_views_fit_without_changing_independent_swipes(self):
        template = json.loads((ROOT / "assets/templates/standby.json").read_text())
        width, height = template["screen"]
        clock, full = template["views"]
        self.assertEqual(clock["column_widths"], [3, 2])
        self.assertEqual([s["column"] for s in clock["sections"]], [0, 1])
        for view in (clock, full):
            self.assertEqual(view["ui_scale"], 100)
            self.assertEqual(view["margins"], dict.fromkeys(("top", "right", "bottom", "left"), 0))
            self.assertEqual(view["spacing"], {"cards": 0, "sections": 0})
            for section in view["sections"]:
                footprint = 0
                for card in section["cards"]:
                    if card["type"] == "swipe":
                        footprint += card["grid_options"]["rows"] * 56
                    else:
                        footprint += card.get("height", 2 * card.get("spacing", 0) + 22)
                self.assertLessEqual(footprint, height)
                self.assertGreaterEqual(footprint, height - 1)
        widths = [width * weight / sum(clock["column_widths"]) for weight in clock["column_widths"]]
        self.assertAlmostEqual(widths[0], 577.2)
        self.assertAlmostEqual(widths[1], 384.8)
        self.assertGreaterEqual(min(widths), 240)  # KS must retain the requested columns.
        widget = split_cards()["widget.json"]["child"]["children"][0]
        scale = min(widths[1] / widget["view_box"][0], 560 / widget["view_box"][1])
        self.assertGreater(scale * widget["view_box"][1], 559)

    def test_clock_view_round_dial_uses_available_height(self):
        card = split_cards()["clock.json"]
        radius = float(card["let"]["radius"][1:])
        center = float(card["let"]["center"][1:])
        ring = next(op for op in card["ops"] if op.get("visible") == "=!square")
        line = ring["ops"][0]["ops"][0]
        scope = {"center": center, "radius": radius}
        x = eval(line["x1"][1:], {"__builtins__": {}}, scope)
        y = eval(line["y1"][1:], {"__builtins__": {}}, scope)
        distances = []
        for item in ring["items"]:
            angle = math.radians(item * 6)
            point = (center + (x - center) * math.cos(angle) - (y - center) * math.sin(angle),
                     center + (x - center) * math.sin(angle) + (y - center) * math.cos(angle))
            distances.append(math.hypot(point[0] - center, point[1] - center))
        self.assertTrue(all(abs(d - radius) < 1e-6 for d in distances))
        self.assertGreater(2 * radius / card["view_box"][1], .97)
        self.assertLess(radius + 3, center)
        numerals = [op for op in card["ops"] if op.get("text") in ("12", "3", "6", "9")]
        numeral_distances = []
        for op in numerals:
            x, y = (eval(op[key][1:], {"__builtins__": {}}, scope)
                    if isinstance(op[key], str) else op[key] for key in ("x", "y"))
            numeral_distances.append(math.hypot(x - center, y - center))
        self.assertTrue(all(abs(d - numeral_distances[0]) < 1e-6 for d in numeral_distances))

    def test_full_screen_dials_are_round_or_square_without_clipping(self):
        card = split_cards()["full-screen-clock.json"]
        scope = {
            "radius": float(card["let"]["radius"][1:]),
            "sin": lambda angle: math.sin(math.radians(angle)),
            "cos": lambda angle: math.cos(math.radians(angle)),
            "sqrt": math.sqrt,
            "pow": pow,
        }
        rings = [op for op in card["ops"] if op["type"] == "repeat"]
        self.assertEqual(len(rings), 2)
        for ring in rings:
            line = ring["ops"][0]
            points = []
            for item in ring["items"]:
                scope["item"] = item
                points.append(tuple(eval(line[key][1:], {"__builtins__": {}}, scope)
                                    for key in ("x1", "y1")))
            for axis, size in enumerate(card["view_box"]):
                with self.subTest(ring=ring["visible"], axis=axis):
                    low, high = min(p[axis] for p in points), max(p[axis] for p in points)
                    self.assertGreater(low, size * .01)
                    self.assertLess(high, size * .99)
                    if ring["visible"] == "=square" or axis == 1:
                        self.assertGreater(high - low, size * .95)
                    self.assertAlmostEqual((low + high) / 2, size / 2)
            if ring["visible"] == "=!square":
                radius = scope["radius"] * card["view_box"][1] / 550
                for point in points:
                    self.assertAlmostEqual(math.hypot(point[0] - 481, point[1] - 280), radius)
        hands = [op for op in card["ops"] if op["type"] == "line"]
        self.assertEqual(len(hands), 3)
        for second in range(60):
            scope["seconds"] = second
            scope["now"] = SimpleNamespace(hour=second % 12, minute=second)
            for hand, (x, y, length) in zip(hands, (("x2", "y2", .54),
                                                   ("x2", "y2", .84),
                                                   ("x1", "y1", 1))):
                with self.subTest(second=second, hand=hand["visible"], length=length):
                    point = tuple(eval(hand[key][1:], {"__builtins__": {}}, scope) for key in (x, y))
                    self.assertAlmostEqual(math.hypot(point[0] - 481, point[1] - 280), radius * length)

    def test_wide_analog_dial_is_circular(self):
        card = json.loads((ROOT / "assets/cards/wide-clock.json").read_text())
        ring = next(op for op in card["ops"] if op["type"] == "repeat")
        scope = {
            "sin": lambda angle: math.sin(math.radians(angle)),
            "cos": lambda angle: math.cos(math.radians(angle)),
        }
        points = []
        for item in ring["items"]:
            scope["item"] = item
            point = tuple(eval(ring["ops"][0][key][1:], {"__builtins__": {}}, scope)
                          for key in ("x1", "y1"))
            points.append(point)
            self.assertAlmostEqual(math.hypot(point[0] - 481, point[1] - 280), 259)
        self.assertAlmostEqual(max(p[0] for p in points) - min(p[0] for p in points),
                               max(p[1] for p in points) - min(p[1] for p in points))

    def test_full_screen_analog_numerals_follow_a_circle(self):
        for name in ("full-screen-clock.json", "wide-clock.json", "green-clock.json"):
            with self.subTest(card=name):
                card = json.loads((ROOT / "assets/cards" / name).read_text())
                scope = {"radius": 268}
                numerals = [op for op in card.get("child", card)["ops"]
                            if op.get("text") in ("12", "3", "6", "9")]
                self.assertEqual(len(numerals), 4)
                distances = []
                for numeral in numerals:
                    x, y = (eval(numeral[key][1:], {"__builtins__": {}}, scope)
                            if isinstance(numeral[key], str) else numeral[key] for key in ("x", "y"))
                    distances.append(math.hypot(x - 481, y - 280))
                    self.assertGreater(y - numeral["size"] / 2, 0)
                    self.assertLess(y + numeral["size"] / 2, 560)
                for distance in distances[1:]:
                    self.assertAlmostEqual(distance, distances[0])

    def test_wide_clock_uses_optional_live_weather_and_alarm(self):
        card = json.loads((ROOT / "assets/cards/wide-clock.json").read_text())
        self.assertEqual(card["view_box"], [962, 560])
        weather_ops = [op for op in card["ops"] if op.get("visible") == "=!analog && weatherReady"]
        self.assertEqual(len(weather_ops), 1)
        self.assertIn("entity.attributes.temperature", weather_ops[0]["text"])
        definition = next(c for c in self.manifest["dashboard"]["cards"] if c["key"] == "wide-clock")
        settings = {setting["key"]: setting for setting in definition["settings"]}
        self.assertEqual(settings["entity"]["domains"], ["weather"])
        self.assertEqual(settings["alarm_entity"]["domains"], ["sensor"])
        self.assertEqual({o["value"] for o in settings["face"]["options"]}, {"analog", "digital"})

    def test_wide_alarm_icon_and_time_share_a_line(self):
        card = json.loads((ROOT / "assets/cards/wide-clock.json").read_text())
        icon = next(op for op in card["ops"] if op.get("icon") == "mdi:alarm")
        text = next(op for op in card["ops"] if op.get("text") == "=alarmTime")
        self.assertEqual(icon["cy"], text["y"])
        self.assertEqual(text["baseline"], "middle")
        self.assertEqual(icon["cx"], "=analog ? 214 - analogAlarmWidth - 25.5 : 798")
        self.assertEqual(text["x"], "=analog ? 214 : 824")
        self.assertEqual(text["align"], "=analog ? 'end' : 'start'")
        self.assertGreater(824, 798 + icon["size"] / 2)
        self.assertEqual(text["size"], "=len(alarmTime) > 5 ? 22 : 32")
        self.assertEqual(icon["visible"], text["visible"])
        self.assertEqual(card["let"]["analogAlarmWidth"],
                         "=alarmReady ? len(alarmTime) * (len(alarmTime) > 5 ? 12 : 16) - (len(alarmTime) > 5 ? 2 : 0) : 0")
        date = next(op for op in card["ops"] if op.get("text") == "=upper(weekdayShort)")
        date_x = float(date["x"].split("?", 1)[1].split(":", 1)[0].strip())
        self.assertEqual((481 - 259) - 214, date_x - (481 + 259))
        for value in ("06:00", "6:00 AM", "12:00 AM"):
            width = len(value) * (12 if len(value) > 5 else 16) - (2 if len(value) > 5 else 0)
            icon_x = eval(icon["cx"].split("?", 1)[1].split(":", 1)[0].strip(),
                          {"__builtins__": {}}, {"analogAlarmWidth": width})
            with self.subTest(alarm=value):
                self.assertGreater(icon_x - icon["size"] / 2, 0)
                self.assertAlmostEqual(214 - width - (icon_x + icon["size"] / 2), 8)

    def test_wide_digital_details_follow_time_size(self):
        card = json.loads((ROOT / "assets/cards/wide-clock.json").read_text())
        clock = next(op for op in card["ops"] if op.get("text") == "=clockTime")
        date = [op for op in card["ops"] if op.get("text") in
                ("=upper(weekdayShort)", "=str(now.day)")]
        weather = next(op for op in card["ops"] if op.get("visible") == "=!analog && weatherReady")
        icon = next(op for op in card["ops"] if op.get("icon") == "mdi:alarm")
        alarm = next(op for op in card["ops"] if op.get("text") == "=alarmTime")
        self.assertEqual(clock["size"], "=timeSize")
        self.assertEqual(card["let"]["timeSize"],
                         "=len(clockTime) > 7 ? 145 : len(clockTime) > 5 ? 160 : 245")
        self.assertEqual([op["y"] for op in date], ["=analog ? 280 : dateY"] * 2)
        self.assertEqual(icon["cy"], "=analog ? 280 : alarmY")
        self.assertEqual(alarm["y"], icon["cy"])
        self.assertEqual(weather["y"], "=(dateY + alarmY) / 2")
        for value, size in (("10:12", 245), ("6:12 AM", 160), ("12:12 AM", 145)):
            scope = {"timeSize": size}
            date_y = eval(card["let"]["dateY"][1:], {"__builtins__": {}}, scope)
            alarm_y = eval(card["let"]["alarmY"][1:], {"__builtins__": {}}, scope)
            temperature_y = eval(weather["y"][1:], {"__builtins__": {}},
                                 {"dateY": date_y, "alarmY": alarm_y})
            with self.subTest(time=value):
                self.assertGreaterEqual(temperature_y - date_y, 32)
                self.assertGreaterEqual(alarm_y - temperature_y, (32 + icon["size"]) / 2)
                self.assertLess(date_y, clock["y"])
                self.assertGreater(alarm_y, clock["y"])
        self.assertEqual(eval(card["let"]["dateY"][1:], {}, {"timeSize": 245}), 196)
        self.assertEqual(eval(card["let"]["alarmY"][1:], {}, {"timeSize": 245}), 347)

    def test_full_screen_square_alarm_is_centered_below_time(self):
        card = split_cards()["full-screen-clock.json"]
        icon = next(op for op in card["ops"] if op.get("icon") == "mdi:alarm")
        text = next(op for op in card["ops"] if op.get("text") == "=alarmTime")
        clock = next(op for op in card["ops"]
                     if op.get("text") == "=clockTime" and op.get("visible") == "=square")
        self.assertEqual(icon["cy"], text["y"])
        self.assertEqual(text["align"], "=square ? 'center' : 'end'")
        self.assertEqual(text["baseline"], "middle")
        self.assertEqual(icon["visible"], text["visible"])
        for value in ("06:00", "6:00 AM", "12:00 PM"):
            scope = {"alarmTime": value, "len": len}
            x_icon = eval(icon["cx"].split("?", 1)[1].split(":", 1)[0].strip(),
                          {"__builtins__": {}}, scope)
            x_text = eval(text["x"].split("?", 1)[1].split(":", 1)[0].strip(),
                          {"__builtins__": {}}, scope)
            estimated_width = len(value) * 14
            left = x_icon - icon["size"] / 2
            right = x_text + estimated_width / 2
            with self.subTest(alarm=value):
                self.assertAlmostEqual((left + right) / 2, card["view_box"][0] / 2)
                self.assertAlmostEqual(x_text - estimated_width / 2 - (x_icon + icon["size"] / 2), 8)
        self.assertGreater(430, clock["y"] + 260 / 2)
        self.assertLess(430 + icon["size"] / 2, card["view_box"][1])
        self.assertEqual(text["size"], "=square ? 24 : 32")
        self.assertEqual(icon["cx"].rsplit(":", 1)[1].strip(), "196 - roundAlarmWidth - 20.5")
        self.assertEqual(text["x"].rsplit(":", 1)[1].strip(), "196")

    def test_small_round_digital_alarm_is_below_seconds(self):
        card = split_cards()["clock.json"]
        icon = next(op for op in card["ops"] if op.get("icon") == "mdi:alarm")
        alarm = next(op for op in card["ops"] if op.get("text") == "=alarmTime")
        seconds = next(op for op in card["ops"] if op.get("text") == "=pad(seconds, 2)")
        self.assertEqual(icon["cy"], alarm["y"])
        self.assertEqual(icon["cy"], "=alarmY")
        self.assertIn("digital && !square ? 430 : 35", card["let"]["alarmY"])
        self.assertEqual(alarm["align"], "=alarmCentered ? 'center' : 'start'")
        self.assertEqual(alarm["baseline"], "middle")
        self.assertEqual(icon["visible"], "=alarmReady")
        self.assertEqual(alarm["visible"], icon["visible"])
        self.assertGreater(430 - icon["size"] / 2, seconds["y"] + seconds["size"] / 2)
        self.assertLess(430 + icon["size"] / 2, 275 + 268)
        self.assertEqual(icon["cx"].rsplit(":", 1)[1].strip(), "center - 235")
        self.assertEqual(alarm["x"].rsplit(":", 1)[1].strip(), "center - 216")
        for value in ("06:00", "6:00 AM", "12:00 AM"):
            scope = {"alarmTime": value, "len": len}
            x_icon = eval(icon["cx"].split("?", 1)[1].split(":", 1)[0].strip(),
                          {"__builtins__": {}}, scope)
            x_text = float(alarm["x"].split("?", 1)[1].split(":", 1)[0].strip())
            estimated_width = len(value) * 14
            with self.subTest(alarm=value):
                self.assertAlmostEqual(
                    (x_icon - icon["size"] / 2 + x_text + estimated_width / 2) / 2, 275)
                self.assertAlmostEqual(
                    x_text - estimated_width / 2 - (x_icon + icon["size"] / 2), 8)

    def test_small_numbered_analog_alarm_is_above_six(self):
        card = split_cards()["clock.json"]
        icon = next(op for op in card["ops"] if op.get("icon") == "mdi:alarm")
        alarm = next(op for op in card["ops"] if op.get("text") == "=alarmTime")
        six = next(op for op in card["ops"] if op.get("text") == "6")
        self.assertEqual(card["let"]["alarmBelowSix"],
                         "=config.face == 'analog' || config.face == 'analog-round' || config.face == 'full-analog'")
        self.assertEqual(card["let"]["alarmCentered"],
                         "=alarmBelowSix || digital")
        self.assertEqual(card["let"]["alarmY"],
                         "=config.face == 'analog-round' ? 428 : alarmBelowSix || square ? 390 : digital && !square ? 430 : 35")
        self.assertEqual(icon["cy"], "=alarmY")
        self.assertEqual(alarm["y"], icon["cy"])
        self.assertEqual(icon["visible"], "=alarmReady")
        self.assertEqual(alarm["visible"], icon["visible"])
        six_y = eval(six["y"][1:], {"__builtins__": {}}, {"radius": 268})
        self.assertGreater(six_y - six["size"] / 2, 390 + icon["size"] / 2)
        self.assertLess(six_y - six["size"] / 2 - (390 + icon["size"] / 2), 15)

    def test_small_round_analog_alarm_is_above_six(self):
        card = split_cards()["clock.json"]
        repeat = next(op for op in card["ops"] if op.get("type") == "repeat"
                      and op["ops"][0].get("visible") == "=config.face == 'analog-round'")
        group = repeat["ops"][0]
        numeral = group["ops"][0]
        self.assertIn(6, repeat["items"])
        self.assertEqual(group["rotate"], "=item * 30")
        self.assertEqual(numeral["text"], "=str(item == 0 ? 12 : item)")
        six_y = 2 * 275 - eval(numeral["y"][1:], {"__builtins__": {}}, {"radius": 268})
        icon = next(op for op in card["ops"] if op.get("icon") == "mdi:alarm")
        alarm = next(op for op in card["ops"] if op.get("text") == "=alarmTime")
        self.assertEqual(icon["cy"], "=alarmY")
        self.assertEqual(alarm["y"], icon["cy"])
        self.assertEqual(alarm["align"], "=alarmCentered ? 'center' : 'start'")
        self.assertEqual(icon["visible"], alarm["visible"])
        self.assertGreater(six_y - numeral["size"] / 2, 428 + icon["size"] / 2)
        self.assertLess(six_y - numeral["size"] / 2 - (428 + icon["size"] / 2), 15)

    def test_small_square_digital_alarm_is_below_time(self):
        card = split_cards()["clock.json"]
        icon = next(op for op in card["ops"] if op.get("icon") == "mdi:alarm")
        alarm = next(op for op in card["ops"] if op.get("text") == "=alarmTime")
        clock = next(op for op in card["ops"]
                     if op.get("text") == "=clockTime" and op.get("visible") == "=square")
        self.assertIn("|| square", card["let"]["digital"])
        self.assertEqual(card["let"]["alarmCentered"], "=alarmBelowSix || digital")
        self.assertIn("alarmBelowSix || square ? 390", card["let"]["alarmY"])
        self.assertEqual(icon["cy"], "=alarmY")
        self.assertEqual(alarm["y"], icon["cy"])
        self.assertEqual(alarm["align"], "=alarmCentered ? 'center' : 'start'")
        self.assertEqual(icon["visible"], alarm["visible"])
        self.assertGreater(390 - icon["size"] / 2, clock["y"] + 150 / 2)
        self.assertLess(390 + icon["size"] / 2, card["view_box"][1])
        for value in ("06:00", "6:00 AM", "12:00 AM"):
            scope = {"alarmTime": value, "len": len}
            x_icon = eval(icon["cx"].split("?", 1)[1].split(":", 1)[0].strip(),
                          {"__builtins__": {}}, scope)
            x_text = float(alarm["x"].split("?", 1)[1].split(":", 1)[0].strip())
            estimated_width = len(value) * 14
            with self.subTest(alarm=value):
                self.assertAlmostEqual(
                    (x_icon - icon["size"] / 2 + x_text + estimated_width / 2) / 2, 275)

    def test_round_full_screen_clocks_align_alarm_and_date_at_dial_sides(self):
        full = split_cards()["full-screen-clock.json"]
        icon = next(op for op in full["ops"] if op.get("icon") == "mdi:alarm")
        alarm = next(op for op in full["ops"] if op.get("text") == "=alarmTime")
        self.assertEqual(icon["cy"], "=square ? 430 : 280.0")
        self.assertEqual(alarm["y"], icon["cy"])
        self.assertEqual(icon["cx"].rsplit(":", 1)[1].strip(), "196 - roundAlarmWidth - 20.5")
        self.assertEqual(alarm["x"].rsplit(":", 1)[1].strip(), "196")
        self.assertEqual(full["let"]["roundAlarmWidth"],
                         "=alarmReady ? len(alarmTime) * 16 + (len(alarmTime) > 5 ? 8 : 0) : 0")
        self.assertEqual(alarm["size"], "=square ? 24 : 32")
        dates = [op for op in full["ops"] if op.get("text") in
                 ("=upper(weekdayShort)", "=str(now.day)")]
        self.assertEqual(len(dates), 2)
        for date in dates:
            self.assertEqual(date["visible"], "=!square")
            self.assertEqual(date["y"], 280)
            self.assertGreater(date["x"], 481 + 268 * 560 / 550)
            self.assertEqual(date["baseline"], "middle")
        day = next(op for op in dates if op["text"] == "=str(now.day)")
        self.assertEqual(day["size"], 32)
        self.assertEqual(alarm["weight"], day["weight"])
        weekday = next(op for op in dates if op["text"] == "=upper(weekdayShort)")
        radius = 268 * 560 / 550
        self.assertAlmostEqual((481 - radius) - 196, weekday["x"] - (481 + radius))
        for value in ("06:00", "6:00 AM", "12:00 AM"):
            width = len(value) * 16 + (8 if len(value) > 5 else 0)
            with self.subTest(alarm=value):
                icon_x = eval(icon["cx"].rsplit(":", 1)[1].strip(),
                              {"__builtins__": {}}, {"roundAlarmWidth": width})
                self.assertGreater(icon_x - icon["size"] / 2, 0)
                self.assertAlmostEqual(196 - width - (icon_x + icon["size"] / 2), 8)

        green = json.loads((ROOT / "assets/cards/green-clock.json").read_text())
        alarm = next(op for op in green["child"]["ops"] if op.get("text") == "=alarmTime")
        icon = next(op for op in green["child"]["ops"] if op.get("icon") == "mdi:alarm")
        date = next(op for op in green["child"]["ops"] if op.get("text") == "=todayLabel")
        self.assertEqual((icon["cx"], icon["cy"]), ("=202 - alarmWidth - 25", 280))
        self.assertEqual((alarm["x"], alarm["y"], alarm["align"]), (202, 280, "end"))
        self.assertEqual(alarm["x"] + date["x"], 962)
        self.assertEqual(icon["visible"], alarm["visible"])
        self.assertEqual(date["y"], 280)
        self.assertGreater(date["x"], 658 + 184 / 2)
        self.assertIn("len(todayLabel)", date["size"])
        self.assertEqual(green["let"]["alarmWidth"],
                         "=alarmReady ? len(alarmTime) * 15 + (len(alarmTime) > 5 ? 8 : 0) : 0")
        for value in ("06:00", "6:00 AM", "12:00 AM"):
            width = len(value) * 15 + (8 if len(value) > 5 else 0)
            icon_x = eval(icon["cx"][1:], {"__builtins__": {}}, {"alarmWidth": width})
            with self.subTest(alarm=value):
                self.assertGreater(icon_x - icon["size"] / 2, 0)
                self.assertAlmostEqual(202 - width - (icon_x + icon["size"] / 2), 10)

    def test_alarm_enabled_clock_cards_support_morning_alarm_indicator(self):
        definitions = {card["key"]: card for card in self.manifest["dashboard"]["cards"]}
        rules = []
        for key in ("standby", "clock", "full-screen-clock", "wide-clock", "green-clock", "flip-clock", "heart-clock"):
            with self.subTest(card=key):
                settings = {setting["key"]: setting for setting in definitions[key]["settings"]}
                self.assertEqual(settings["alarm_entity"]["domains"], ["sensor"])
                card = json.loads((ROOT / "assets" / definitions[key]["template"]).read_text())
                self.assertEqual(card["let"]["alarmAt"],
                                 "=config.alarm_entity ? state(config.alarm_entity) : data.alarm.next")
                ready = card["let"]["alarmReady"]
                rules.append(ready)
                self.assertIn("date(alarmAt, 'yyyy-MM-dd') != ''", ready)
                self.assertIn("minutes_until(alarmAt) >= 0", ready)
                self.assertIn("days_until(alarmAt) <= 1", ready)
                self.assertIn("num(date(alarmAt, 'HH')) < 12", ready)
                vector = card["child"] if key == "green-clock" else card
                ops = [op for op in vector["ops"] if op.get("visible") == "=alarmReady"]
                self.assertEqual({op["type"] for op in ops}, {"text", "icon"})
                self.assertEqual(next(op for op in ops if op["type"] == "text")["text"], "=alarmTime")
        self.assertEqual(len(set(rules)), 1)

    def test_stacked_clock_has_only_two_large_time_rows(self):
        definitions = {c["key"]: c for c in self.manifest["dashboard"]["cards"]}
        definition = definitions["stacked-clock"]
        settings = {s["key"]: s for s in definition["settings"]}
        self.assertEqual(definitions["stacked-full-clock"]["settings"], definition["settings"])
        self.assertEqual(set(settings), {"palette", "time_format"})
        self.assertEqual(settings["time_format"]["default"], "24")
        self.assertEqual({o["value"] for o in settings["time_format"]["options"]}, {"24", "12", "automatic"})
        card = json.loads((ROOT / "assets" / definition["template"]).read_text())
        self.assertEqual(card["view_box"], [560, 560])
        self.assertEqual(card["fit"], "contain")
        self.assertIn("config.palette == 'scheduled'", card["let"]["night"])
        self.assertIn("config.time_format == '12'", card["let"]["twelve"])
        self.assertIn("automatic12", card["let"]["twelve"])
        self.assertIn("time(now)", card["let"]["automatic12"])
        self.assertEqual(card["let"]["hour"], "=twelve ? pad((now.hour + 11) % 12 + 1, 2) : pad(now.hour, 2)")
        self.assertEqual(card["let"]["minute"], "=pad(now.minute, 2)")
        twelve_expr, twentyfour_expr = card["let"]["hour"][1:].split("?", 1)[1].split(":", 1)
        for value in range(24):
            scope = {"now": SimpleNamespace(hour=value), "pad": lambda number, width: str(number).zfill(width)}
            with self.subTest(hour=value):
                self.assertEqual(eval(twelve_expr.strip(), {"__builtins__": {}}, scope),
                                 str(value % 12 or 12).zfill(2))
                self.assertEqual(eval(twentyfour_expr.strip(), {"__builtins__": {}}, scope),
                                 str(value).zfill(2))
        self.assertEqual([op["type"] for op in card["ops"]], ["rect", "text", "text"])
        hour, minute = card["ops"][1:]
        self.assertEqual([hour["text"], minute["text"]], ["=hour", "=minute"])
        self.assertEqual([hour["fill"], minute["fill"]], ["=hourColor", "=minuteColor"])
        self.assertEqual([hour["x"], minute["x"]], [280, 280])
        self.assertLess(hour["y"], minute["y"])
        self.assertGreaterEqual(hour["size"], 300)
        self.assertEqual(hour["size"], minute["size"])
        full = json.loads((ROOT / "assets" / definitions["stacked-full-clock"]["template"]).read_text())
        self.assertEqual(full["view_box"], [962, 560])
        self.assertEqual(full["fit"], "contain")
        self.assertEqual(full["let"], card["let"])
        self.assertEqual([op["text"] for op in full["ops"][1:]], ["=hour", "=minute"])
        for small_op, full_op in zip(card["ops"][1:], full["ops"][1:]):
            self.assertEqual({**small_op, "x": 481}, full_op)

    def test_heart_clock_themes_and_pulsing(self):
        definitions = {c["key"]: c for c in self.manifest["dashboard"]["cards"]}
        definition = definitions["heart-clock"]
        settings = {s["key"]: s for s in definition["settings"]}
        themes = [option["value"] for option in settings["theme"]["options"]]
        self.assertEqual(themes, ["bubblegum", "lofi", "aqua", "mint", "honey", "blush", "cinnamon"])
        self.assertTrue(settings["animate"]["default"])
        self.assertEqual({o["value"] for o in settings["time_format"]["options"]}, {"24", "12", "automatic"})
        card = json.loads((ROOT / "assets" / definition["template"]).read_text())
        self.assertEqual(card["view_box"], [962, 560])
        self.assertEqual(card["fit"], "contain")
        for index, theme in enumerate(themes[1:], 1):
            self.assertIn(f"config.theme == '{theme}' ? {index}", card["let"]["themeIndex"])
        for key in ("dark", "light"):
            expression = card["let"][key]
            colors = ast.literal_eval(expression[1:expression.index("]") + 1])
            self.assertEqual(len(colors), len(themes))
            self.assertEqual(len(set(colors)), len(themes))
        pulse = card["channels"]["pulse"]
        self.assertEqual(pulse["while"], "=config.animate != false")
        self.assertTrue(pulse["wave"])
        self.assertLess(pulse["min"], pulse["max"])
        repeat = next(op for op in card["ops"] if op["type"] == "repeat")
        self.assertEqual(repeat["items"], sorted(repeat["items"], reverse=True))
        self.assertGreaterEqual(len(repeat["items"]), 5)
        heart = repeat["ops"][0]
        self.assertEqual(heart["origin"], [481, 280])
        self.assertIn("anim.pulse", heart["scale"])
        self.assertEqual(heart["ops"][0]["type"], "path")
        self.assertEqual(heart["ops"][0]["fill"], "=rings[index]")
        self.assertTrue(any(op.get("text") == "=clockTime" for op in card["ops"]))
        template = json.loads((ROOT / "assets/templates/standby.json").read_text())
        clock_view = template["views"][0]
        self.assertNotIn("plugin:clock-radio-lite/heart-clock", json.dumps(clock_view))

    def test_flip_clock_themes_time_and_transitions(self):
        definition = next(c for c in self.manifest["dashboard"]["cards"] if c["key"] == "flip-clock")
        settings = {s["key"]: s for s in definition["settings"]}
        themes = [o["value"] for o in settings["theme"]["options"]]
        self.assertEqual(themes, ["black", "ivory", "cream", "sky", "matcha",
                                  "sakura", "lilac", "peach", "honey"])
        self.assertEqual(settings["time_format"]["default"], "24")
        self.assertEqual({o["value"] for o in settings["time_format"]["options"]},
                         {"24", "12", "automatic"})
        card = json.loads((ROOT / "assets" / definition["template"]).read_text())
        self.assertEqual(card["view_box"], [962, 560])
        self.assertEqual(card["fit"], "contain")
        for index, theme in enumerate(themes[1:], 1):
            self.assertIn(f"config.theme == '{theme}' ? {index}", card["let"]["themeIndex"])
        for key in ("background", "panel"):
            self.assertEqual(len(card["let"][key].split("['", 1)[1].split("']", 1)[0].split("', '")), 9)
        self.assertIn("config.palette == 'scheduled'", card["let"]["night"])
        self.assertIn("config.time_format == '12'", card["let"]["twelve"])
        self.assertIn("automatic12", card["let"]["twelve"])
        self.assertIn("time(now)", card["let"]["automatic12"])
        self.assertIn("now.hour % 12", card["let"]["hour"])
        self.assertIn("pad(now.hour, 2)", card["let"]["hour"])
        self.assertIn("pad(now.minute, 2)", card["let"]["minute"])
        self.assertIn("(now.minute + 59) % 60", card["let"]["previousMinute"])
        self.assertIn("(now.hour + 23) % 24", card["let"]["previousHour"])
        for field in ("hour", "minute"):
            self.assertEqual(card["channels"][field + "Flip"]["follow"], f"=now.{field} % 2")
            flap = next(op for op in card["ops"] if op.get("type") == "group"
                        and f"anim.{field}Flip" in op.get("visible", ""))
            self.assertIn("clip", flap)
            self.assertEqual(flap["ops"][1]["text"], f"=previous{field.title()}")

    def test_green_clock_palette_hands_and_date(self):
        card = json.loads((ROOT / "assets/cards/green-clock.json").read_text())
        self.assertEqual(card["type"], "box")
        self.assertEqual(card["fill"], "=background")
        vector = card["child"]
        self.assertIn("now.hour >= 22 || now.hour < 7", card["let"]["night"])
        self.assertIn("'#000000'", card["let"]["background"])
        self.assertIn("'#9DBF83'", card["let"]["background"])
        numerals = [op for op in vector["ops"] if op.get("text") in ("12", "3", "6", "9")]
        self.assertEqual([op["text"] for op in numerals], ["12", "3", "6", "9"])
        self.assertTrue(all(op["weight"] == "light" and op["fill"] == "=numerals" for op in numerals))
        groups = [op for op in vector["ops"] if op["type"] == "group"]
        self.assertEqual(len(groups), 3)
        self.assertEqual(groups[-1]["visible"], "=config.seconds")
        self.assertIn("=todayLabel", json.dumps(vector["ops"]))
        self.assertIn("danish ? danishWeekdaysShort[now.weekday - 1]", card["let"]["todayLabel"])
        self.assertIn(": date(now, 'EEE MMM') + ' ' + str(now.day)", card["let"]["todayLabel"])
        settings = next(c["settings"] for c in self.manifest["dashboard"]["cards"] if c["key"] == "green-clock")
        formats = next(s for s in settings if s["key"] == "time_format")
        self.assertEqual(formats["default"], "24")
        self.assertEqual({o["value"] for o in formats["options"]}, {"24", "12", "automatic"})
        self.assertEqual(card["let"]["alarmTime"],
                         "=config.time_format == '24' ? date(alarmAt, 'HH:mm') : config.time_format == '12' ? date(alarmAt, 'h:mm a') : time(alarmAt)")

    def test_clock_time_format_defaults_and_overrides(self):
        definitions = {card["key"]: card for card in self.manifest["dashboard"]["cards"]}
        for key in ("standby", "clock", "full-screen-clock", "wide-clock"):
            with self.subTest(card=key):
                settings = {setting["key"]: setting for setting in definitions[key]["settings"]}
                setting = settings["time_format"]
                self.assertEqual(setting["default"], "24")
                self.assertEqual({option["value"] for option in setting["options"]},
                                 {"automatic", "12", "24"})
                template = json.loads((ROOT / "assets" / definitions[key]["template"]).read_text())
                expression = template["let"]["clockTime"]
                self.assertIn("config.time_format == '24' ? date(now, 'HH:mm')", expression)
                self.assertIn("config.time_format == '12' ? date(now, 'h:mm a') : time(now)", expression)
        wide = json.loads((ROOT / "assets/cards/wide-clock.json").read_text())
        self.assertIn("config.time_format == '24' ? date(alarmAt, 'HH:mm')", wide["let"]["alarmTime"])
        self.assertIn("config.time_format == '12' ? date(alarmAt, 'h:mm a') : time(alarmAt)",
                      wide["let"]["alarmTime"])

    def test_compact_calendar_starts_on_sunday(self):
        source = json.loads((ROOT / "assets/cards/standby.json").read_text())
        self.assertIn("compact ? 36 : 35", source["let"]["monthOffset"])
        self.assertEqual(source["let"]["danishWeekdays"][1:],
                         "['mandag', 'tirsdag', 'onsdag', 'torsdag', 'fredag', 'lørdag', 'søndag']")
        labels = next(op for op in source["ops"] if op["type"] == "repeat"
                      and op["items"] == [1, 2, 3, 4, 5, 6, 7])
        self.assertIn("danish ? (compact ? ['SØ', 'MA', 'TI', 'ON', 'TO', 'FR', 'LØ'][index] : ['MA', 'TI', 'ON', 'TO', 'FR', 'LØ', 'SØ'][index])",
                      labels["ops"][0]["text"])
        self.assertIn("(compact ? '2023-01-0' : '2024-01-0') + item", labels["ops"][0]["text"])
        for day in range(1, 32):
            for weekday in range(1, 8):
                offset = (weekday - day + 36) % 7
                self.assertEqual((offset + day - 1) % 7, weekday % 7)

    def test_views_use_swipe_navigation(self):
        template = json.loads((ROOT / "assets/templates/standby.json").read_text())
        views = {view["path"]: view for view in template["views"]}
        for view in views.values():
            with self.subTest(view=view["path"]):
                self.assertNotIn("header", view)

        def check_no_navigation(value):
            if isinstance(value, dict):
                self.assertNotEqual(value.get("type"), "navigation")
                self.assertNotEqual(value.get("action"), "navigate")
                for child in value.values():
                    check_no_navigation(child)
            elif isinstance(value, list):
                for child in value:
                    check_no_navigation(child)

        check_no_navigation(template)

    def test_music_queue_uses_followed_player_and_plays_selected_item(self):
        definitions = {card["key"]: card for card in self.manifest["dashboard"]["cards"]}
        self.assertEqual(definitions["music-queue"]["template"], "cards/music-queue.json")
        card = json.loads((ROOT / "assets/cards/music-queue.json").read_text())
        empty, queue = card["children"][1:]
        self.assertEqual(empty["visible"], "=len(player.queue ?? []) == 0")
        self.assertEqual(queue["items"], "=slice(player.queue ?? [], 0, 3)")
        self.assertEqual(queue["template"]["tap"],
                         {"action": "player", "command": "play_item", "id": "=item.id"})

    def test_split_card_assets_match_combined_card(self):
        for name, card in split_cards().items():
            with self.subTest(name=name):
                self.assertEqual(json.loads((ROOT / "assets/cards" / name).read_text()), card)
                vector = card["child"]["children"][0] if name == "widget.json" else card
                self.assertEqual(vector["view_box"],
                                 {"clock.json": [550, 550], "widget.json": [385, 560],
                                  "full-screen-clock.json": [962, 560]}[name])

    def test_square_digital_and_large_date_render_independently(self):
        cards = split_cards()
        clock = cards["clock.json"]
        square_ring = next(op for op in clock["ops"] if op.get("visible") == "=square" and op["type"] == "repeat")
        self.assertEqual(square_ring["items"], list(range(60)))
        line = square_ring["ops"][0]["ops"][0]
        self.assertIn("item <= seconds", line["stroke"])
        self.assertIn("config.seconds", line["stroke"])
        square_time = next(op for op in clock["ops"] if op.get("visible") == "=square" and op["type"] == "text")
        self.assertEqual(square_time["text"], "=clockTime")
        self.assertEqual(square_time["size"],
                         "=len(clockTime) > 7 ? 90 : len(clockTime) > 5 ? 100 : 150")
        widget = cards["widget.json"]["child"]["children"][0]["ops"][1]["ops"]
        date = [op for op in widget if op.get("visible") == "=widget == 'large-date'"]
        self.assertEqual([op["text"] for op in date],
                         ["=upper(weekdayName)", "=str(now.day)", "=monthYear"])
        self.assertTrue(all(op["align"] == "center" for op in date))
        for key in ("clock", "standby"):
            settings = next(card["settings"] for card in self.manifest["dashboard"]["cards"] if card["key"] == key)
            face = next(setting for setting in settings if setting["key"] == "face")
            self.assertIn("digital-square", {option["value"] for option in face["options"]})
        for key in ("widget", "standby"):
            settings = next(card["settings"] for card in self.manifest["dashboard"]["cards"] if card["key"] == key)
            widget_setting = next(setting for setting in settings if setting["key"] == "widget")
            self.assertIn("large-date", {option["value"] for option in widget_setting["options"]})

    def test_date_labels_are_confined_to_widget(self):
        source = json.loads((ROOT / "assets/cards/standby.json").read_text())
        cards = split_cards()
        clock_ops = json.dumps(cards["clock.json"]["ops"])
        widget = cards["widget.json"]["child"]["children"][0]
        widget_ops = json.dumps(widget["ops"])
        self.assertNotIn("date(now", clock_ops)
        self.assertNotIn("EEEE, MMMM d", json.dumps(source["ops"]))
        self.assertIn("=upper(weekdayName)", widget_ops)
        self.assertIn("=monthYear", widget_ops)
        self.assertEqual(source["let"]["widget"], "=full ? 'none' : config.widget")
        self.assertEqual(source["let"]["center"], "=widget == 'none' ? 570 : 275")
        date = [op for op in widget["ops"][1]["ops"]
                if op.get("visible") == "=widget == 'date'"]
        self.assertEqual(len(date), 3)
        self.assertTrue(all(op["align"] == "center" and op["x"] == 192.5 for op in date))
        self.assertNotIn("translate", widget["ops"][1])

    def test_portrait_date_uses_height_without_stretching_calendar_circles(self):
        vector = split_cards()["widget.json"]["child"]["children"][0]
        self.assertEqual(vector["fit"], "contain")
        self.assertEqual(vector["view_box"], [385, 560])
        ops = vector["ops"][1]["ops"]
        for choice in ("date", "large-date"):
            labels = [op for op in ops if op.get("visible") == f"=widget == '{choice}'"]
            self.assertEqual([op["y"] for op in labels], [70, 280, 500])
            self.assertTrue(all(op["x"] == 192.5 for op in labels))
            number = labels[1]
            self.assertGreaterEqual(number["size"], 240)
            self.assertGreater(number["y"] - number["size"] / 2, 90)
            self.assertLess(number["y"] + number["size"] / 2, 465)
            self.assertIn("len(monthYear)", labels[2]["size"])
        calendar = next(op for op in ops if op["type"] == "repeat" and len(op["items"]) == 31)
        group = calendar["ops"][0]
        self.assertEqual(group["ops"][0]["type"], "circle")
        self.assertNotIn("scale", group)
        self.assertIn("compact ? 346 : 194", group["translate"])

    def test_widget_automatically_replaces_content_with_current_player(self):
        widget = split_cards()["widget.json"]
        vector, player = widget["child"]["children"]
        self.assertEqual(widget["let"]["mediaVisible"],
                         "=config.mini_player != false && player.active")
        self.assertEqual(vector["visible"], "=!mediaVisible")
        self.assertEqual(player["visible"], "=mediaVisible")
        self.assertEqual(player, json.loads((ROOT / "assets/cards/widget-player.json").read_text()))
        self.assertEqual(vector["view_box"], [385, 560])
        self.assertIs(widget["shell"], False)
        definition = next(c for c in self.manifest["dashboard"]["cards"] if c["key"] == "widget")
        setting = next(s for s in definition["settings"] if s["key"] == "mini_player")
        self.assertIs(setting["default"], True)
        self.assertEqual(setting["type"], "switch")
        # No setting is saved in the template, so existing widget pages also opt in.
        template = json.loads((ROOT / "assets/templates/standby.json").read_text())
        for page in template["views"][0]["sections"][1]["cards"][0]["cards"]:
            self.assertNotIn("mini_player", page)

    def test_widget_player_controls_use_native_media_and_supported_commands(self):
        player = json.loads((ROOT / "assets/cards/widget-player.json").read_text())
        blocks = player["child"]["children"]
        artwork, title, artist, progress, controls, volume = blocks
        self.assertEqual(artwork["src"], "=player.artwork")
        self.assertEqual(title["text"], "=player.title ?? player.name ?? ''")
        self.assertEqual(artist["visible"], "=player.artist != null && player.artist != ''")
        self.assertEqual(progress["visible"], "=player.duration != null")
        self.assertEqual(progress["value"], "=player.progress ?? 0")
        buttons = controls["children"]
        self.assertEqual([b["tap"] for b in buttons],
                         [{"action": "player", "command": c}
                          for c in ("previous", "play_pause", "next")])
        for button, command in zip(buttons, ("previous", "player.playing ? 'pause' : 'play'", "next")):
            supported = command if command.startswith("player.") else repr(command)
            self.assertEqual(button["visible"],
                             f"=len(player.commands) == 0 || contains(player.commands, {supported})")
            self.assertGreaterEqual(button["width"], 48)
            self.assertGreaterEqual(button["height"], 48)
        self.assertEqual(buttons[1]["child"]["icon"], "=player.playing ? 'mdi:pause' : 'mdi:play'")
        self.assertEqual(volume["visible"], "=player.volume != null")
        self.assertEqual(volume["on_change"],
                         {"action": "player", "command": "volume", "volume": "=value"})

    def test_date_names_follow_plugin_language_with_ks_fallback(self):
        source = json.loads((ROOT / "assets/cards/standby.json").read_text())
        self.assertEqual(source["let"]["danishMonths"][1:],
                         "['januar', 'februar', 'marts', 'april', 'maj', 'juni', 'juli', 'august', 'september', 'oktober', 'november', 'december']")
        for field, names, index, pattern in (
            ("weekdayName", "Weekdays", "now.weekday", "EEEE"),
            ("weekdayShort", "WeekdaysShort", "now.weekday", "EEE"),
            ("monthName", "Months", "now.month", "MMMM"),
            ("monthShort", "MonthsShort", "now.month", "MMM"),
        ):
            self.assertEqual(source["let"][field],
                             f"=danish ? danish{names}[{index} - 1] : english ? english{names}[{index} - 1] : date(now, '{pattern}')")
        self.assertEqual(source["let"]["monthYear"],
                         "=danish || english ? monthName + ' ' + str(now.year) : date(now, 'MMMM yyyy')")
        self.assertIn(": date(now, 'yMMMd')", source["let"]["todayDate"])
        self.assertIn("weatherName + ' · ' + todayDate", source["let"]["weatherHeading"])
        for name in ("standby.json", "clock.json", "widget.json", "full-screen-clock.json"):
            with self.subTest(card=name):
                card = json.loads((ROOT / "assets/cards" / name).read_text())
                self.assertEqual(card["let"]["monthName"], source["let"]["monthName"])
                vector = card["child"]["children"][0] if name == "widget.json" else card
                self.assertNotIn("date(now, 'EEEE')", json.dumps(vector["ops"]))
                self.assertNotIn("date(now, 'MMMM", json.dumps(vector["ops"]))
        wide = json.loads((ROOT / "assets/cards/wide-clock.json").read_text())
        self.assertEqual(wide["let"]["weekdayShort"], source["let"]["weekdayShort"])

    def test_language_selector_is_shared_by_all_date_cards(self):
        setting = next(s for s in self.manifest["settings"] if s["key"] == "language")
        self.assertEqual(setting["type"], "select")
        self.assertEqual(setting["default"], "Kiosk Satellite")
        self.assertEqual(setting["options"], ["Kiosk Satellite", "English", "Danish"])
        for definition in self.manifest["dashboard"]["cards"]:
            if definition["key"] in ("music-queue", "flip-clock", "heart-clock", "stacked-clock", "stacked-full-clock"):
                continue
            with self.subTest(card=definition["key"]):
                card = json.loads((ROOT / "assets" / definition["template"]).read_text())
                self.assertEqual(card["let"]["language"], "=data.settings.language ?? 'automatic'")
                self.assertEqual(card["let"]["danish"], "=language == 'da'")
                self.assertEqual(card["let"]["english"], "=language == 'en'")
                self.assertFalse(any(s["key"] == "language" for s in definition["settings"]))

    def test_language_bridge_publishes_defaults_changes_and_restart(self):
        java_home = os.environ.get("JAVA_HOME")
        javac = str(Path(java_home) / "bin/javac") if java_home else "javac"
        java = str(Path(java_home) / "bin/java") if java_home else "java"
        sources = sorted((ROOT / "sdk/src").rglob("*.java")) + sorted((ROOT / "src").rglob("*.java"))
        sources.append(ROOT / "tests/java/LanguageSettingsTest.java")
        with tempfile.TemporaryDirectory(prefix="clock-radio-test-") as classes:
            subprocess.run([javac, "--release", "8", "-Xlint:all", "-Werror",
                            "-d", classes, *map(str, sources)], check=True)
            subprocess.run([java, "-ea", "-cp", classes, "LanguageSettingsTest"], check=True)

    def test_import_file_matches_the_plugin_template(self):
        imported = json.loads((ROOT / "clock-radion-ui.json").read_text())
        self.assertEqual(imported, export_dashboard())
        self.assertIs(imported["dashboard"]["close_button"], False)

    def test_package_matches_review_manifest_and_checksum(self):
        package = build(ROOT, self.manifest["version"])
        with zipfile.ZipFile(package) as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual(archive.read("kiosk-satellite-plugin.json"),
                             (ROOT / "kiosk-satellite-plugin.json").read_bytes())
            self.assertIn("assets/templates/standby.json", archive.namelist())
            self.assertIn("assets/cards/standby.json", archive.namelist())
            self.assertIn("assets/cards/clock.json", archive.namelist())
            self.assertIn("assets/cards/full-screen-clock.json", archive.namelist())
            self.assertIn("assets/cards/wide-clock.json", archive.namelist())
            self.assertIn("assets/cards/green-clock.json", archive.namelist())
            self.assertIn("assets/cards/flip-clock.json", archive.namelist())
            self.assertIn("assets/cards/heart-clock.json", archive.namelist())
            self.assertIn("assets/cards/stacked-clock.json", archive.namelist())
            self.assertIn("assets/cards/stacked-full-clock.json", archive.namelist())
            self.assertIn("assets/cards/widget.json", archive.namelist())
            self.assertIn("assets/cards/music-queue.json", archive.namelist())
            self.assertIn("assets/skins/standby.json", archive.namelist())
            with zipfile.ZipFile(io.BytesIO(archive.read("plugin.jar"))) as code:
                self.assertEqual(code.namelist(), ["classes.dex"])
                dex = code.read("classes.dex")
                self.assertTrue(dex.startswith(b"dex\n"))
                self.assertIn(b"LanguageSettings", dex)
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

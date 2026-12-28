#!/usr/bin/env python3
"""Derive the independent cards from the backwards-compatible combined card."""
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FULL_SCREEN_SIZE = (962, 560)
WIDGET_SIZE = (385, 560)
ROUND_TIME_SIZE = "=len(clockTime) > 7 ? 90 : len(clockTime) > 5 ? 110 : 150"


def landscape_hand(group, stretch=False):
    line = copy.deepcopy(group["ops"][0])
    angle = group["rotate"][1:]
    width, height = FULL_SCREEN_SIZE
    scale_x = (width if stretch else height) / 550
    for end in ("1", "2"):
        y = line[f"y{end}"]
        distance = f"({y[1:] if isinstance(y, str) else y} - 275)"
        line[f"x{end}"] = f"={width / 2} - {distance} * sin({angle}) * {scale_x}"
        line[f"y{end}"] = f"={height / 2} + {distance} * cos({angle}) * {height / 550}"
    if "visible" in group:
        line["visible"] = group["visible"]
    return line


def full_screen_card(clock):
    card = copy.deepcopy(clock)
    width, height = FULL_SCREEN_SIZE
    card["view_box"] = list(FULL_SCREEN_SIZE)
    card["fit"] = "contain"
    card["let"]["roundAlarmShift"] = "=alarmReady && len(alarmTime) > 5 ? 25 : 0"
    drawing = []
    labels = []
    for op in card["ops"][1:]:
        if op["type"] not in ("text", "icon", "circle"):
            if op["type"] == "repeat":
                group = op["ops"][0]
                if group["ops"][0]["type"] == "text":
                    continue
                op["ops"] = [landscape_hand(group, stretch=op.get("visible") == "=square")]
            elif op["type"] == "group":
                op = landscape_hand(op)
            drawing.append(op)
            continue
        for key, scale in (("x", width / 550), ("cx", width / 550),
                           ("y", height / 550), ("cy", height / 550)):
            if key in op:
                value = op[key]
                op[key] = f"=({value[1:]}) * {scale}" if isinstance(value, str) else value * scale
        if op.get("text") in ("12", "3", "6", "9"):
            dx, dy = {"12": (0, -1), "3": (1, 0), "6": (0, 1), "9": (-1, 0)}[op["text"]]
            op["x"] = width / 2 if not dx else f"={width / 2} {'+' if dx > 0 else '-'} radius * 0.68 * {height / 550}"
            op["y"] = height / 2 if not dy else f"={height / 2} {'+' if dy > 0 else '-'} radius * 0.68 * {height / 550}"
        elif op.get("text") == "=clockTime":
            op["size"] = ("=len(clockTime) > 7 ? 140 : len(clockTime) > 5 ? 170 : 260"
                          if op.get("visible") == "=square" else
                          ROUND_TIME_SIZE)
            op["y"] = height / 2
        elif op.get("text") == "=pad(seconds, 2)":
            op["y"] = height * .75
        elif op.get("icon") == "mdi:alarm":
            # Vector text has no width measurement; estimate the time's width to center the pair.
            op["cx"] = f"=square ? {width / 2} - (len(alarmTime) * 14 + 8) / 2 : 45 - roundAlarmShift"
            op["cy"] = f"=square ? 430 : {height / 2}"
        elif op.get("text") == "=alarmTime":
            op["x"] = f"=square ? {width / 2 + 16.5} : 70 - roundAlarmShift"
            op["y"] = f"=square ? 430 : {height / 2}"
            op["align"] = "=square ? 'center' : 'start'"
            op["size"] = "=square ? 24 : 32"
        labels.append(op)
    labels.extend([
        {"type": "text", "x": 766, "y": height / 2, "baseline": "middle",
         "size": "=clamp(120 / max(1, len(weekdayShort)), 14, 32)",
         "weight": "semibold", "fill": "=accent",
         "text": "=upper(weekdayShort)", "visible": "=!square"},
        {"type": "text", "x": 860, "y": height / 2, "baseline": "middle",
         "size": 32, "weight": "semibold", "fill": "=primary",
         "text": "=str(now.day)", "visible": "=!square"},
    ])
    card["ops"] = [
        {"type": "rect", "x": 0, "y": 0, "w": width, "h": height, "fill": "#000000"},
        *drawing,
        *labels,
    ]
    return card


def portrait_widget_ops(ops):
    width, _ = WIDGET_SIZE
    for op in ops:
        visible = op.get("visible")
        text = op.get("text")
        if op["type"] == "repeat":
            if op["items"] == list(range(1, 8)):
                label = op["ops"][0]
                label.update(x=f"={width / 14} + index * {width / 7}",
                             y="=compact ? 300 : 132", size="=compact ? 20 : 22")
            else:
                group = op["ops"][0]
                group["translate"] = (
                    f"=[{width / 14} + ((index + monthOffset) % 7) * {width / 7}, "
                    "(compact ? 346 : 194) + floor((index + monthOffset) / 7) * (compact ? 34 : 58)]"
                )
                group["ops"][0]["r"] = "=compact ? 18 : 22"
                group["ops"][1]["size"] = "=compact ? 22 : 30"
        elif visible == "=calendar":
            op.update(x=16, y="=compact ? 250 : 40", baseline="middle",
                      size="=clamp(500 / max(1, len(monthName)), 16, compact ? 24 : 32)")
        elif visible in ("=widget == 'date'", "=widget == 'large-date'"):
            op["x"] = width / 2
            if text == "=upper(weekdayName)":
                op.update(y=70, size="=clamp(500 / max(1, len(weekdayName)), 16, widget == 'large-date' ? 44 : 40)")
            elif text == "=str(now.day)":
                op.update(y=280, size=270 if visible == "=widget == 'large-date'" else 240)
            else:
                op.update(y=500, size="=clamp(500 / max(1, len(monthYear)), 14, 32)")
        elif visible == "=compact":
            if text == "=weekdayShort":
                op.update(x=width / 2 - 6, y=42, size=28)
            elif text == "=monthShort":
                op.update(x=width / 2 + 6, y=42, size=28)
            else:
                op.update(x=width / 2, y=145, size=154)
        elif text == "=weatherHeading":
            op.update(x=16, y=60, size="=clamp(500 / max(1, len(weatherHeading)), 12, 24)")
        elif op["type"] == "icon":
            op.update(cx=46, cy=315, size=60)
        elif visible == "=weatherReady":
            op.update(x=16, y=190, size=88)
        elif visible == "=widget == 'weather'":
            op.update(x=16, y=410, size=28)
        else:
            op.update(x=16, y=495, size=26)
    return ops


def split_cards():
    source = json.loads((ROOT / "assets/cards/standby.json").read_text(encoding="utf-8"))
    boundary = next(
        index for index, op in enumerate(source["ops"])
        if op.get("visible") == "=calendar" and op.get("text") == "=upper(monthName)"
    )
    clock = copy.deepcopy(source)
    clock["view_box"] = [550, 550]
    clock["let"]["center"] = "=275"
    clock["let"]["radius"] = "=268"
    clock["ops"] = clock["ops"][:boundary]
    for op in clock["ops"]:
        if op.get("text") in ("12", "6"):
            op["y"] = f"=275 {'-' if op['text'] == '12' else '+'} radius * 0.68"
        if op.get("text") == "=clockTime" and op.get("visible") == "=digital && !square":
            op.update(size=ROUND_TIME_SIZE, y=275)
        if op.get("text") == "=pad(seconds, 2)":
            op["y"] = 375

    full_screen = full_screen_card(clock)
    clock["let"]["alarmBelowSix"] = "=config.face == 'analog' || config.face == 'analog-round' || config.face == 'full-analog'"
    clock["let"]["alarmCentered"] = "=alarmBelowSix || digital"
    clock["let"]["alarmY"] = "=config.face == 'analog-round' ? 428 : alarmBelowSix || square ? 390 : digital && !square ? 430 : 35"
    for op in clock["ops"]:
        if op.get("icon") == "mdi:alarm":
            # Approximate text width because the vector renderer cannot measure it.
            op["cx"] = "=alarmCentered ? 275 - (len(alarmTime) * 14 + 8) / 2 : center - 235"
            op["cy"] = "=alarmY"
        elif op.get("text") == "=alarmTime":
            op["x"] = "=alarmCentered ? 291.5 : center - 216"
            op["y"] = "=alarmY"
            op["align"] = "=alarmCentered ? 'center' : 'start'"

    widget = copy.deepcopy(source)
    widget["view_box"] = list(WIDGET_SIZE)
    widget["let"]["widget"] = "=config.widget"
    widget["ops"] = [
        {"type": "rect", "x": 0, "y": 0, "w": WIDGET_SIZE[0], "h": WIDGET_SIZE[1], "fill": "#000000"},
        {"type": "group", "ops": portrait_widget_ops(widget["ops"][boundary:])},
    ]
    widget.pop("shell")
    variables = widget.pop("let")
    variables["mediaVisible"] = "=config.mini_player != false && player.active"
    widget["visible"] = "=!mediaVisible"
    player = json.loads((ROOT / "assets/cards/widget-player.json").read_text(encoding="utf-8"))
    widget = {
        "type": "box",
        "shell": False,
        "fill": "#000000",
        "let": variables,
        "child": {"type": "stack", "children": [widget, player]},
    }
    return {
        "clock.json": clock,
        "widget.json": widget,
        "full-screen-clock.json": full_screen,
    }


if __name__ == "__main__":
    for name, card in split_cards().items():
        (ROOT / "assets/cards" / name).write_text(
            json.dumps(card, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )

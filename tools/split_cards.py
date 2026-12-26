#!/usr/bin/env python3
"""Derive the independent cards from the backwards-compatible combined card."""
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def landscape_hand(group):
    line = copy.deepcopy(group["ops"][0])
    angle = group["rotate"][1:]
    for end in ("1", "2"):
        y = line[f"y{end}"]
        distance = f"({y[1:] if isinstance(y, str) else y} - 275)"
        line[f"x{end}"] = f"=480 - {distance} * sin({angle}) * {960 / 550}"
        line[f"y{end}"] = f"=240 + {distance} * cos({angle}) * {480 / 550}"
    if "visible" in group:
        line["visible"] = group["visible"]
    return line


def full_screen_card(clock):
    card = copy.deepcopy(clock)
    card["view_box"] = [960, 480]
    card["fit"] = "contain"
    card["let"]["radius"] = "=262"
    drawing = []
    labels = []
    for op in card["ops"][1:]:
        if op["type"] not in ("text", "icon", "circle"):
            if op["type"] == "repeat":
                group = op["ops"][0]
                if group["ops"][0]["type"] == "text":
                    continue
                op["ops"] = [landscape_hand(group)]
            elif op["type"] == "group":
                op = landscape_hand(op)
            drawing.append(op)
            continue
        for key, scale in (("x", 960 / 550), ("cx", 960 / 550),
                           ("y", 480 / 550), ("cy", 480 / 550)):
            if key in op:
                value = op[key]
                op[key] = f"=({value[1:]}) * {scale}" if isinstance(value, str) else value * scale
        if op.get("text") == "=clockTime":
            op["size"] = "=len(clockTime) > 7 ? 140 : len(clockTime) > 5 ? 170 : 260"
            op["y"] = 240
        elif op.get("text") == "=pad(seconds, 2)":
            op["y"] = 370
        labels.append(op)
    card["ops"] = [
        {"type": "rect", "x": 0, "y": 0, "w": 960, "h": 480, "fill": "#000000"},
        *drawing,
        *labels,
    ]
    return card


def split_cards():
    source = json.loads((ROOT / "assets/cards/standby.json").read_text(encoding="utf-8"))
    boundary = next(
        index for index, op in enumerate(source["ops"])
        if op.get("visible") == "=calendar" and op.get("text") == "=upper(date(now, 'MMMM'))"
    )
    clock = copy.deepcopy(source)
    clock["view_box"] = [550, 550]
    clock["let"]["center"] = "=275"
    clock["ops"] = clock["ops"][:boundary]
    for op in clock["ops"]:
        if op.get("text") == "=clockTime" and op.get("visible") == "=digital && !square":
            op["size"] = "=len(clockTime) > 5 ? 66 : 91"

    widget = copy.deepcopy(source)
    widget["view_box"] = [550, 550]
    widget["let"]["widget"] = "=config.widget"
    widget["ops"] = [
        {"type": "rect", "x": 0, "y": 0, "w": 550, "h": 550, "fill": "#000000"},
        {"type": "group", "translate": [-590, 0], "ops": widget["ops"][boundary:]},
    ]
    return {
        "clock.json": clock,
        "widget.json": widget,
        "full-screen-clock.json": full_screen_card(clock),
    }


if __name__ == "__main__":
    for name, card in split_cards().items():
        (ROOT / "assets/cards" / name).write_text(
            json.dumps(card, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )

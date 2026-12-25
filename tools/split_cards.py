#!/usr/bin/env python3
"""Derive the independent cards from the backwards-compatible combined card."""
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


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
    return {"clock.json": clock, "widget.json": widget}


if __name__ == "__main__":
    for name, card in split_cards().items():
        (ROOT / "assets/cards" / name).write_text(
            json.dumps(card, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )

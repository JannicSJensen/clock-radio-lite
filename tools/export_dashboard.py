#!/usr/bin/env python3
"""Export an importable dashboard from the plugin's StandBy template."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def export_dashboard():
    manifest = json.loads((ROOT / "kiosk-satellite-plugin.json").read_text(encoding="utf-8"))
    entry = next(entry for entry in manifest["dashboard"]["templates"] if entry["key"] == "standby")
    template = json.loads((ROOT / "assets" / entry["template"]).read_text(encoding="utf-8"))
    plugin_id = manifest["id"]
    skin = f"plugin:{plugin_id}/{entry['skin']}"
    return {
        "format": "kiosk-satellite-dashboard",
        "version": 1,
        "app": manifest["minAppVersion"],
        "entities": True,
        "skin": skin,
        "plugins": [plugin_id],
        "dashboard": {
            "schema": 1,
            "title": manifest["name"],
            "skin": skin,
            "background": {"type": "color", "color": "#000000"},
            "close_button": False,
            "idle_return": {"view": template["views"][0]["path"], "seconds": 120},
            **template,
        },
    }


if __name__ == "__main__":
    print(json.dumps(export_dashboard(), indent=2))

# Clock Radio Lite

A prototype native Kiosk Satellite bedside dashboard, separate from the
Clock Radio app. This files-only plugin runs no executable plugin code.

## Screenshots

Browser previews rendered from the plugin's vector clock card. Kiosk Satellite
may render the fonts and layout differently. The indicator row now represents
the single swipe sequence of all 17 layouts; the bottom navigation dock is
removed.

| Clock view | Preview |
| --- | --- |
| Analog | ![Analog clock with month calendar](docs/screenshots/analog-calendar.png) |
| Analog, round | ![Round analog clock with month calendar](docs/screenshots/analog-round.png) |
| Digital | ![Digital clock with month calendar](docs/screenshots/digital-calendar.png) |
| Full-screen analog | ![Full-screen analog clock with date](docs/screenshots/full-analog.png) |
| Full-screen digital | ![Full-screen digital clock with date](docs/screenshots/full-digital.png) |

## Installation

[![Install in Kiosk Satellite](https://kiosksatellite.com/img/badges/plugin-add.svg)](https://kiosksatellite.com/redirect/plugin/?repository=JannicSJensen/clock-radio-lite)

Requires Kiosk Satellite **2026.12.16 or newer** and Android 7.0 or newer.

1. In **Settings > Plugin Manager**, turn on **Enable Plugins**.
2. Choose **Add plugin**, enter
   `https://github.com/JannicSJensen/clock-radio-lite`, and choose **Preview**.
3. Review it, choose **Trust and install**, and enable **Clock Radio Lite**.
4. Open **Native Dashboards > Start from template** and select **Clock Radio
   StandBy** under Plugins. Create a new dashboard and keep the existing
   default while previewing it. Select the offered StandBy skin if desired.
5. Swipe horizontally or tap the dots to change layouts. Press and hold the
   clock to open **Controls**, with alarm shortcuts, KS's Music Library and an
   upcoming calendar; use **Back to clock** to return.

If you installed the earlier developer ZIP, uninstall it before installing
from GitHub: KS does not change a plugin's installation source in place.
Uninstalling deletes the plugin's settings. Existing dashboards are not replaced;
the card and skin return when the plugin is installed and enabled again.

KS checks repository plugins for new releases. Updates require your review and
**Trust and update**; they do not install automatically. A dashboard created
from the template is your editable copy: updating the plugin updates its
card and skin assets, but does not replace or migrate your dashboard.
If you created a dashboard with an earlier version, create another from the
updated template to remove the dock and fix the small clock. Your existing
dashboard stays intact; updating the plugin alone does not change it.

## Clock views and settings

The dashboard comes with **17 presets**. **Calendar**, **Date + calendar**,
**Date**, **Weather** and **Clock only** each include analog, round analog and
digital faces. **Clock only** also includes the two full-screen faces, which
don't use a side widget.

To show local conditions, edit the three **Weather** pages in the Swipe card
and set **Weather entity** on each. They show the current conditions
and today's high and low when the entity provides a daily forecast. Without a
weather entity, the clock still works. The Controls calendar follows KS
**Settings > Calendar**; the media player follows the player selected in KS.

You can still change any card's face, widget, time format and seconds in the
editor. The new presets use **Clock colors > Red night (22:00 to 07:00)**, based
on the kiosk's local time. Each card can also stay in **Day** or **Red night**.
Existing cards without a color setting stay in Day mode.

The Swipe card and its clock pages are each nine rows tall. On a smaller
screen, adjust the row count on both the Swipe card and every page to fit.

The faces use the original app's black background, white numerals and hands,
orange seconds hand, red date/calendar accents, and dim weekend days. Clock
and calendar follow the kiosk's local time. The KS **Clock Radio StandBy**
skin supplies the black and dark card palette with the original teal media
accent; select it in the dashboard's **Skin** setting if it is not already
active.

This uses Kiosk Satellite's horizontal Swipe card instead of the old app's
separate vertical swipes. It doesn't reproduce the full-screen
analog center labels or the old app's alarm and snooze overlays.
KS vector typography and layout differ from the web app, so the faces are not
pixel-identical.
KS remains responsible for alarm execution and its ringing, Snooze and Stop
screens. Home Assistant-backed Clock Radio alarms are separate from the
native alarms shown by KS.

## Privacy

The plugin contains only dashboard assets and makes no network requests. KS
contacts GitHub for installation and update checks. KS reads a selected weather
entity from Home Assistant and handles calendar and media data for its own cards.

## Development and releases

Run `python3 -m unittest discover -s tests -v` and
`python3 tools/build.py 0.4.1`. The latter makes the ZIP, checksum and release
manifest in `dist/`. Local ZIP installation is for development only.

For a release, update the manifest, changelog and build command version, commit
and push, then publish the matching `v`-prefixed tag as a GitHub release. The
GitHub Actions workflow builds and attaches all three assets; KS requires
Actions-uploaded assets for repository installation.

`clock-radio-standby.json` is the importable version of the template. After
editing `assets/templates/standby.json`, regenerate it with
`python3 tools/export_dashboard.py > clock-radio-standby.json`.
`clock-radio-lite.json` is an older plugin-free single-view draft. Creating a
dashboard from the template is recommended. Designed against the
[KS documentation](https://kiosksatellite.com/docs/native-dashboards/); layout,
swiping and alarm shortcuts still need checking on the target kiosk.

# Clock Radio Lite

A prototype native Kiosk Satellite bedside dashboard, separate from the
Clock Radio app. Kiosk Satellite draws the dashboard assets; a small Java
settings bridge shares the plugin's language choice with its cards.

## Clock previews

These illustrative previews are generated from the current clock and widget
vectors, not captured on a kiosk. Kiosk Satellite's fonts, sizing and layout
may differ. Clock and widget pages can be combined independently.

### Clock view with widgets

| Clock and example widget | Preview |
| --- | --- |
| Analog and Calendar | ![Analog clock with month calendar](docs/screenshots/analog-calendar.png) |
| Analog and Date and calendar | ![Analog clock with date and Sunday-first calendar](docs/screenshots/analog-date-calendar.png) |
| Round Analog and Date and calendar | ![Round analog clock with date and calendar](docs/screenshots/analog-round-date-calendar.png) |
| Digital and Date | ![Digital clock with date](docs/screenshots/digital-date.png) |
| Square Digital and Large Date | ![Square digital clock with large date](docs/screenshots/square-digital-date.png) |
| Full Analog and Calendar | ![Full analog clock with month calendar](docs/screenshots/full-analog-widget.png) |
| Full Digital and Calendar | ![Full digital clock with month calendar](docs/screenshots/full-digital-widget.png) |

### Full-screen Clock view

These older previews do not show the expanded landscape artwork introduced
in 0.18.8. The full-screen template targets the Echo Show 5's 5.5-inch touch
LCD (960×480 px; KS's Echo Show 5 preset is 787×393 logical pixels).
The dots are hidden; swipe across the icon strip above the full-screen clock
to return to the Clock view.

| Clock | Preview |
| --- | --- |
| Full Analog | ![Full-screen analog clock with example next alarm](docs/screenshots/full-analog.png) |
| Full Digital | ![Full-screen digital clock with example next alarm](docs/screenshots/full-digital.png) |
| Full Square Digital | ![Full-screen square digital clock with example next alarm](docs/screenshots/full-square-digital.png) |
| Wide Analog | ![Wide analog clock with date and example next alarm](docs/screenshots/wide-analog.png) |
| Wide Digital | ![Wide digital clock with date and example weather and next alarm](docs/screenshots/wide-digital.png) |
| Green Analog | ![Green analog clock with date and example next alarm](docs/screenshots/green-analog.png) |

## Installation

[![Install in Kiosk Satellite](https://kiosksatellite.com/img/badges/plugin-add.svg)](https://kiosksatellite.com/redirect/plugin/?repository=JannicSJensen/clock-radio-lite)

Requires Kiosk Satellite **2026.12.30 or newer** and Android 7.0 or newer.

1. In **Settings > Plugin Manager**, turn on **Enable Plugins**.
2. Choose **Add plugin**, enter
   `https://github.com/JannicSJensen/clock-radio-lite`, and choose **Preview**.
3. Review it, choose **Trust and install**, and enable **Clock Radio Lite**.
4. Open **Native Dashboards > Start from template** and select **Clock Radio
   StandBy** under Plugins. Create a new dashboard and keep the existing
   default while previewing it. Select the offered StandBy skin if desired.
5. In **Settings > Native Dashboards > User Interface**, enable **Dashboard
   carousel** and set its direction to **Horizontal**. This setting is off by
   default and is required to move between views.
6. On the Clock view, swipe the empty space above or below the widget to switch to
   **Full-screen Clock**. Swipe across the icon strip above the full-screen
   clock to return. Swiping the clock or widget itself changes
   that section's pages instead.
7. In the dashboard editor, open **Dashboard settings > Close button** and
   turn off **Show close button**. This applies to every view. Kiosk Satellite
   does not carry this setting over from templates; the import file already
   has it turned off. Back still closes a dashboard opened over another page.

If you installed the earlier developer ZIP, uninstall it before installing
from GitHub: KS does not change a plugin's installation source in place.
Uninstalling deletes the plugin's settings. Existing dashboards are not replaced;
the card and skin return when the plugin is installed and enabled again.

KS checks repository plugins for new releases. Updates require your review and
**Trust and update**; they do not install automatically. A dashboard created
from the template is your editable copy: updating the plugin updates its
card and skin assets, but does not replace or migrate your dashboard.
If you created a dashboard with an earlier version, create another from the
updated template or delete its Alarms and Music Player views in the dashboard
editor. Your existing dashboard stays intact; updating the plugin alone does
not change it. To hide dots on an existing dashboard, edit each Swipe card and
set **Page dots** to **Off**. To add Green Analog to an existing dashboard, add the
**Clock Radio green analog** card to its Full-screen Clock Swipe card, or
create a new dashboard from the updated template.
To align the widget with the clock on an existing dashboard, remove the space
separator above the widget, set the widget Swipe card and each of its pages to
the same number of rows as the clock (10 in the template), and set the space
separator below it to 40 px.

## Clock views and settings

The **Clock** view has two sections: six clock faces on the left and six
widget choices on the right. Swipe either independently to combine any face
with a calendar, date and calendar, date, large date, weather or an empty widget.
When the kiosk's player has an active track, the right-hand area automatically
shows a mini-player instead of the selected widget. It follows **Settings >
Media Player > Player**, just like KS's built-in player, without a Home Assistant
entity. Choose the kiosk's own player there to control music on this device.
The mini-player shows available artwork, title, artist and progress, with
supported previous, play/pause and next controls and a volume slider when
available. It stays visible while paused so playback can be resumed, and the
selected widget returns when the player clears its track. A stopped external
player that retains a loaded track can keep it visible.
Turn off **Show mini-player while media is active** on each widget page to keep
that page's normal content. Existing widget cards gain this behavior after
updating the plugin; no dashboard import is required.
Choose **Square Digital** and **Large Date** for the rounded-square seconds
ring and large centered date, or **Analog** and **Date and calendar** for the
analog clock and Sunday-first calendar. Set both cards to **Red night** for red at any
time, or leave them scheduled for red from 22:00 to 07:00. The
**Full-screen Clock** view has its own swipe section for the full analog,
full digital, square digital, wide analog, wide digital and Green Analog
faces. Green Analog has a green daytime background with dark numerals and
light hands; its scheduled night palette is red on black. The wide and Green
Analog faces show the date; wide digital can also show the current temperature.

To show the next morning alarm on each full-screen face, edit each page in
the Full-screen Clock Swipe card and select its **Next alarm timestamp
sensor**. Kiosk Satellite does not expose its native alarms directly to
plugin cards: use the kiosk's Home Assistant ESPHome **Next alarm** sensor,
which can include Android alarms from other apps. The icon and time appear
when that next alarm is upcoming and falls before noon today or tomorrow.
They are hidden if it is missing, unavailable, invalid, in the past or at
another time. The sensor only reports the next alarm overall, so an earlier
afternoon or evening alarm can hide a later morning alarm. Set **Weather
entity** on Wide Digital to show its current temperature.

Clock cards default to **24-hour** time. **Time format** can also be set to
**12-hour** or **Automatic (device)** on each clock page; Automatic follows
Android's device time format, not Kiosk Satellite's separate clock or alarm
settings. Existing pages with an explicitly saved time format keep it. If a
clock still shows AM/PM after updating, edit that page and select **24-hour**.
The same setting controls the next-alarm time.

To show local conditions, edit the **Weather** page in the right Swipe card
and set **Weather entity**. It shows the current conditions
and today's high and low when the entity provides a daily forecast. Without a
weather entity, the clock still works.

You can still change any card's face, widget, time format and seconds in the
editor. The new presets use **Clock colors > Red night (22:00 to 07:00)**, based
on the kiosk's local time. Each card can also stay in **Day** or **Red night**.
Existing cards without a color setting stay in Day mode.
In **Settings > Plugin Manager > Clock Radio Lite > Language**, choose
**Kiosk Satellite** (the default) to follow KS's built-in language, or choose
**Danish** or **English** to override weekday and month names across all plugin
cards. This does not change KS's interface language or Home Assistant's weather
condition text. After updating from 0.18.11, select **Danish** to keep Danish
date names. Existing dashboards use the setting without needing to be recreated.

The Clock view's clock and widget Swipe cards and their pages are ten rows
tall, with a 40 px separator below each for view navigation. Keep both Swipe
cards at the same height and vertical position to align their centers. On a
shorter screen, reduce both Swipe cards and all their pages to the same number
of rows if the separators are off-screen.
The bare full-screen carousel was device-tested at **12 columns and 11 rows**.
The template now reserves one row for a **48 px icon-only swipe strip** above
the carousel, so the Swipe card and **all six pages** use **12 columns and
10 rows**. This keeps the default view from getting taller and makes the
return gesture easier to start. The strip is a separate, non-interactive
Separator card without a text label: swipe it to change views, or swipe the
clock to change faces.
The full-screen card definitions use the same ten-row default size.
The template retains a 9 px space below the Swipe card, 100% UI scale, zero
margins and zero card spacing. All six faces scale proportionally inside their cards, rather
than stretching to match a different aspect ratio. Full Analog, Full Digital
and Wide Analog use circular dials sized to the available height, leaving
space at the sides. Green Analog's numerals also follow a circle. The Full
Square Digital ring remains a rounded rectangle by design.
Existing dashboards are not migrated: create one from the updated template or
replace it from `clock-radion-ui.json`. To edit one manually, replace the first
three Full-screen Clock pages with **Clock Radio full-screen clock**, selecting
Full analog, Full digital and Full square digital. Keep Wide Analog, Wide
Digital and Green Analog. Set the Swipe card and **all six pages** to ten
rows. Add a Separator **above** the Swipe card with **Style > Line**, no name,
**Icon > mdi:gesture-swipe-horizontal**, **Alignment > Center** and
**Spacing > 13 px** (48 px total at the default text scale). Keep the space
separator below it at 9 px and the view's UI scale,
margins and card spacing as above. Put the return strip before the Swipe card
in the section's card list, not inside its pages. Updating the plugin alone
does not add this strip to an existing dashboard; import `clock-radion-ui.json`,
create a new dashboard from the template, or apply these edits manually.
Adjust matching page sizes for other displays.
In the remote editor, choose **Viewport > This kiosk** for the live device's
logical dimensions. The template retains the **Echo Show 5** preset
(787×393 logical pixels) for preview; that preset and the panel's 960×480
physical pixels do not determine the device-tested row count. Replacing a
dashboard from a file retains its creation size; selecting a viewport changes
only the preview. Check the live dashboard after closing the editor: its
Header, Footer and Add card/section controls are not part of the clock view.
For other displays, resize the Swipe card and all six pages together; fixed
grid rows do not automatically fill every kiosk viewport.
On narrow screens KS may stack the Clock view's sections; adjust the view's
column widths if needed.

The Clock view has no extra top margin by default, to improve positioning on
Echo Show 5. Existing dashboards retain their previous margin: open the Clock
view's **View settings > Margins > Top** and change it from 64 to 0.
Adjust this fixed offset as needed for your screen; it does not automatically
center the layout.

Most faces use the original app's black background, white numerals and hands,
orange seconds hand, red date/calendar accents, and dim weekend days. Clock
and calendar follow the kiosk's local time. The KS **Clock Radio StandBy**
skin supplies the black and dark card palette with the original teal media
accent; select it in the dashboard's **Skin** setting if it is not already
active.

This uses two Kiosk Satellite horizontal Swipe cards instead of the old app's
separate vertical swipes. It doesn't reproduce the old app's alarm and snooze
overlays.
KS vector typography and layout differ from the web app, so the faces are not
pixel-identical.
Use Kiosk Satellite's built-in alarm and music features; the template no longer
has separate views for them. The legacy music queue card remains available for
existing dashboards.

## Privacy

The plugin's settings bridge makes no network requests and only publishes the
chosen language to its own cards. KS
contacts GitHub for installation and update checks. KS reads a selected weather
entity and optional next-alarm sensor from Home Assistant and handles calendar
and media data for its own cards.

## Development and releases

Install JDK 17 and Android SDK build-tools and a platform (for example,
`sdkmanager "platforms;android-35" "build-tools;35.0.0"`), with `ANDROID_HOME`
pointing to the SDK. Run `python3 -m unittest discover -s tests -v` and
`python3 tools/build.py 0.18.16`. The latter makes the ZIP, checksum and release
manifest in `dist/`. Local ZIP installation is for development only.

For a release, update the manifest, changelog and build command version, commit
and push, then publish the matching `v`-prefixed tag as a GitHub release. The
GitHub Actions workflow builds and attaches all three assets; KS requires
Actions-uploaded assets for repository installation.

`sdk/src` contains only the compile-time SDK 1 interface signatures used by the
settings bridge, matching the [plugin SDK](https://github.com/jxlarrea/kiosk-satellite-plugins).
They are not packaged; KS supplies the actual interfaces at runtime.

`clock-radion-ui.json` is the importable version of the template. After
editing `assets/templates/standby.json`, regenerate it with
`python3 tools/export_dashboard.py > clock-radion-ui.json`.
After editing the combined vector card, regenerate the independent cards with
`python3 tools/split_cards.py`.
Creating a dashboard from the template is recommended. Designed against the
[KS documentation](https://kiosksatellite.com/docs/native-dashboards/); layout
and swiping still need checking on the target kiosk.

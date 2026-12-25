# Clock Radio Lite

A prototype native Kiosk Satellite bedside dashboard, separate from the
Clock Radio app. This files-only plugin runs no executable plugin code.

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

These previews approximate the larger layout on an 8:5 screen. The dots are
illustrative; swipe below them to change dashboard views.

| Clock | Preview |
| --- | --- |
| Full Analog | ![Full-screen analog clock without a widget](docs/screenshots/full-analog.png) |
| Full Digital | ![Full-screen digital clock without a widget](docs/screenshots/full-digital.png) |
| Full Square Digital | ![Full-screen square digital clock without a widget](docs/screenshots/full-square-digital.png) |
| Wide Analog | ![Wide analog clock with date and example next alarm](docs/screenshots/wide-analog.png) |
| Wide Digital | ![Wide digital clock with date and example weather and next alarm](docs/screenshots/wide-digital.png) |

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
6. On the Clock and Full-screen Clock views, swipe the empty space below the
   clock or widget to switch between **Clock**, **Full-screen Clock**, **Alarms**
   and **Music**. On the other views, swipe outside controls. Swiping the clock
   or widget itself changes that section's pages instead.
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
updated template to get the new views. Your existing dashboard stays intact;
updating the plugin alone does not change it.

## Clock views and settings

The **Clock** view has two sections: six clock faces on the left and six
widget choices on the right. Swipe either independently to combine any face
with a calendar, date and calendar, date, large date, weather or an empty widget.
Choose **Square Digital** and **Large Date** for the rounded-square seconds
ring and large centered date, or **Analog** and **Date and calendar** for the
analog clock and Sunday-first calendar. Set both cards to **Red night** for red at any
time, or leave them scheduled for red from 22:00 to 07:00. The
**Full-screen Clock** view has its own swipe section for the full analog,
full digital, square digital, wide analog and wide digital faces. The wide
faces show the date and can also show the next alarm; wide digital can show
the current temperature.

For either wide face, edit its page in the Full-screen Clock Swipe card and
select **Next alarm timestamp sensor** to show the next alarm. Kiosk Satellite
does not expose its native alarms directly to plugin cards: use the kiosk's
Home Assistant ESPHome **Next alarm** sensor, which can include Android alarms
from other apps. The alarm is hidden when the sensor is missing, unavailable,
invalid or in the past. Set **Weather entity** on Wide Digital to show its
current temperature. Both fields are optional; the previews show example data.

To show local conditions, edit the **Weather** page in the right Swipe card
and set **Weather entity**. It shows the current conditions
and today's high and low when the entity provides a daily forecast. Without a
weather entity, the clock still works. The media player follows the player
selected in KS.

The **Alarms** view displays the kiosk's built-in alarms, including disabled
ones. The Time Alarm card's plus sets the time and repeat days. For an alarm's
tone or music, choose **Edit alarms, tone & music**, then select the alarm in
KS's full-screen Alarms view. You can also tap an existing alarm's row on the
card. The **Music** option appears when Music Assistant, Home Assistant or Sonos
is configured. These are not Home Assistant-backed Clock Radio alarms.
**Music Player** provides the native player and Music Library.

You can still change any card's face, widget, time format and seconds in the
editor. The new presets use **Clock colors > Red night (22:00 to 07:00)**, based
on the kiosk's local time. Each card can also stay in **Day** or **Red night**.
Existing cards without a color setting stay in Day mode.

The Clock view's Swipe cards and their pages are ten rows tall; the Full-screen
Clock Swipe card and pages are twelve rows tall, with no top or bottom margin
and a smaller navigation swipe area. On a smaller screen, reduce the row count
on each Swipe card and every page so the empty swipe areas below them remain
visible. A round clock fills the available height without stretching; it will
not fill the width of a landscape display.
On narrow screens KS may stack the Clock view's sections; adjust the view's
column widths if needed.

The Clock view has a 64 px top margin to move the layout toward the center on
an Echo Show 8. Adjust **View settings > Margins > Top** for your screen; this
is a fixed offset, not automatic vertical centering. On smaller screens, reduce
it if the cards or swipe area no longer fit.

The faces use the original app's black background, white numerals and hands,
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
KS remains responsible for alarm execution and its ringing, Snooze and Stop
screens. Home Assistant-backed Clock Radio alarms are separate from the
native alarms shown by KS.

## Music

The Music Player uses the player selected under KS **Settings > Media Player >
Player**. Its native card shows artwork, playback controls and volume; tap the
artwork or title for Now Playing. The queue card shows up to three tracks from
the current item and lets you tap one to play. Some players, including Home
Assistant speakers, do not provide a queue.

Choose **Browse music** to open KS Music Library, where you can select a source
and speaker, browse radio, search, play music and manage the queue. For Music
Assistant, configure its server and token under **Settings > Media Player >
Music Assistant**. Other supported sources include Home Assistant speakers and
Sonos; available browsing and queue features depend on the source. Library
browsing opens in KS's full-screen library rather than inside the dashboard.
It does not import the original Clock Radio app's saved radio presets.

## Privacy

The plugin contains only dashboard assets and makes no network requests. KS
contacts GitHub for installation and update checks. KS reads a selected weather
entity and optional next-alarm sensor from Home Assistant and handles calendar
and media data for its own cards.

## Development and releases

Run `python3 -m unittest discover -s tests -v` and
`python3 tools/build.py 0.15.0`. The latter makes the ZIP, checksum and release
manifest in `dist/`. Local ZIP installation is for development only.

For a release, update the manifest, changelog and build command version, commit
and push, then publish the matching `v`-prefixed tag as a GitHub release. The
GitHub Actions workflow builds and attaches all three assets; KS requires
Actions-uploaded assets for repository installation.

`clock-radion-ui.json` is the importable version of the template. After
editing `assets/templates/standby.json`, regenerate it with
`python3 tools/export_dashboard.py > clock-radion-ui.json`.
After editing the combined vector card, regenerate the independent cards with
`python3 tools/split_cards.py`.
Creating a dashboard from the template is recommended. Designed against the
[KS documentation](https://kiosksatellite.com/docs/native-dashboards/); layout,
swiping and alarm controls still need checking on the target kiosk.

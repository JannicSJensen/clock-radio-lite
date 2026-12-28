# Clock Radio Lite

A prototype native Kiosk Satellite bedside dashboard, separate from the
Clock Radio app. Kiosk Satellite draws the dashboard assets; a small Java
bridge shares the language choice and the kiosk's next alarm with its cards.

## Clock previews

These static illustrations show the newer faces with example times and, where
supported, an example alarm. They are not kiosk screenshots; Kiosk Satellite's
fonts, sizing and animation may differ. The older images in `docs/screenshots`
show earlier layouts and alarm positions.

| Clock and view | Illustration |
| --- | --- |
| Flip Clock — both views | ![Black flip clock with alarm below the panels](docs/previews/flip-clock.svg) |
| Heart Tunnel — full-screen | ![Bubblegum heart tunnel with alarm below the time](docs/previews/heart-tunnel.svg) |
| Stacked Numerals — Clock view | ![Small stacked hour and minute](docs/previews/stacked-numerals-small.svg) |
| Stacked Numerals — full-screen | ![Full-screen stacked hour and minute](docs/previews/stacked-numerals.svg) |

The template targets the **Amazon Echo Show 8 (1st generation)** at the
reported **962×601 logical pixels** (1280×800 physical pixels at 1.33× scale).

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
For the Echo Show 8 layout introduced in 0.18.17, create a new dashboard from
the template or import `clock-radion-ui.json` as a new dashboard. Keep the old
dashboard for comparison: updating the plugin does not change saved column
widths, margins, spacing or navigation strips. Manual edits are described below.

## Clock views and settings

The **Clock** view has two sections: eight clock faces on the left and six
widget choices on the right. Swipe either independently to combine any face
with a calendar, date and calendar, date, large date, weather or an empty widget.
Its **60/40 column split** gives the circular clock room to use almost all of
the available height, with a tall date/calendar canvas on the right. Both
sections have zero outer margins and spacing; the round faces scale uniformly,
not into ovals.

### Clock faces

The template includes these pages. Swipe a clock to change faces; the widget
selection stays independent.

| Clock view | Description | Alarm position |
| --- | --- | --- |
| Analog, Full Analog | Numbered analog clock with a circular dial. | Inside the dial, above 6. |
| Round Analog | Analog hands with all hour numerals around a circular dial. | Inside the dial, above 6. |
| Digital, Full Digital | Digital time inside a circular seconds ring. | Below the seconds. |
| Square Digital | Digital time inside a rounded-square seconds ring. | Inside the ring, below the time. |
| Flip Clock | Split-flap hour and minute panels with animated changes. | Below the panels. |
| Stacked Numerals | Large hour and minute on separate rows. | No alarm indicator. |

| Full-screen Clock view | Description | Alarm position |
| --- | --- | --- |
| Full Analog, Full Digital | Round analog or digital clock with date. | Outside the dial at 9 o'clock; date is at 3. |
| Full Square Digital | Digital time with a rounded-square seconds ring. | Inside the ring, below the time. |
| Wide Analog | Round analog clock with date. | Outside the dial at 9 o'clock; date is at 3. |
| Wide Digital | Large digital time with the date aligned to its top and optional temperature. | Aligned to the bottom of the time. |
| Green Analog | Oversized analog numerals with date. | To the left of the clock; date is to the right. |
| Flip Clock | The split-flap clock, filling the full-screen card. | Below the panels. |
| Heart Tunnel | Digital clock over an optionally animated heart tunnel. | Below the time. |
| Stacked Numerals | Large hour and minute on separate rows. | No alarm indicator. |

The round digital clocks show seconds below the time when **Show seconds** is
enabled. On the small numbered analog clocks, the alarm appears just above 6;
on the small round digital clocks it appears below the seconds. The alarm
remains visible when seconds are turned off. Full-screen Wide Digital shows its
alarm beneath the date and optional temperature. On the round full-screen
faces, the alarm and date sit at matching distances on opposite sides.

Choose **Square Digital** and **Large Date** for the rounded-square seconds
ring and large centered date, or **Analog** and **Date and calendar** for the
analog clock and Sunday-first calendar. Set both cards to **Red night** for red at any
time, or leave them scheduled for red from 22:00 to 07:00. The
Full-screen Clock view has its own swipe section. Green Analog has a green
daytime background with dark numerals and light hands; its scheduled night
palette is red on black.

**Flip Clock** shows the hours and minutes on split-flap panels with a short
animated transition. Edit the card to choose Black, Ivory, Cream, Sky, Matcha,
Sakura, Lilac, Peach or Honey, and optionally schedule red night colors. The
same card works in either swipe section. Existing dashboards can add the
**Clock Radio flip clock** card to each Swipe card, or use a new dashboard from
the updated template.

**Heart Tunnel** is a full-screen clock with Bubblegum, Lofi, Aqua, Mint,
Honey, Blush and Cinnamon themes. Its hearts pulse slowly; turn off **Animate
hearts** in the card settings for a still image. The template schedules red
night colors; select **Theme** under **Night colors** to keep the chosen theme
at night. Existing dashboards can add **Clock Radio heart tunnel** to the
Full-screen Clock Swipe card or use a new dashboard from the template.

**Stacked Numerals** displays the hour above the minute in orange and blue,
or in red at night. It uses the device's available font and shows no other
indicators. In 12-hour mode both rows remain two digits, without an AM/PM
label. On an existing dashboard, add **Clock Radio stacked numerals** to the
Clock Swipe card and **Clock Radio full-screen stacked numerals** to the
Full-screen Clock Swipe card, or create one from the updated template.

### Widgets and mini-player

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

### Next alarm

All clock faces except **Stacked Numerals** can show a next-morning alarm icon
and time. By default they follow the kiosk's own next alarm through Kiosk
Satellite, without requiring Home Assistant. The indicator is display-only:
use Kiosk Satellite's alarm controls to set, change or dismiss an alarm.

To use a different source, edit each clock page and select its **Next alarm
timestamp sensor**. The sensor must provide a valid date and time as its state.
For example, the kiosk's Home Assistant ESPHome **Next alarm** sensor can
include Android alarms from other apps. A selected sensor always takes
precedence over the kiosk alarm, even when unavailable; clear the selection to
follow the kiosk alarm again.

The icon and time appear only when the next alarm is upcoming and falls before
12:00 noon today or tomorrow. They are hidden if it is missing, unavailable,
invalid, in the past or at another time. Each source reports the next alarm
overall, so an earlier afternoon or evening alarm can hide a later morning
alarm. The alarm time follows that page's **Time format** setting.

### Sunrise before an alarm

Kiosk Satellite already provides a sunrise alarm, independently of this plugin:

1. Open **Settings > Alarms > Manage alarms**, select or create a kiosk alarm,
   and turn on its **Sunrise** switch.
2. Under **Settings > Alarms**, choose **Sunrise length** (1, 5, 10, 15, 20,
   25 or 30 minutes; 30 is the default). Optionally enable **Sunrise on new
   alarms** for future alarms; existing alarms keep their own switch.

Before that kiosk alarm rings, KS gradually brightens the screen. On its alarm
view, the glow changes from deep red to warm white. That view covers the
dashboard, so the Clock Radio Lite face is not shown during the glow. If a
supported KS screensaver has **Let alarms take over** enabled, the screensaver
stays visible and only its brightness rises instead. On the alarm's own view,
touching the screen reveals **Stop**; pressing it during sunrise also skips
that alarm's ring. See [Kiosk Satellite's sunrise guide](https://kiosksatellite.com/docs/alarms/#sunrise)
for the screensaver and dismissal behavior.

Sunrise follows **Kiosk Satellite alarms only**, not a selected Home Assistant
next-alarm sensor or an alarm from another Android app. The selected sensor can
therefore display a different time from the kiosk alarm that starts the sunrise.
This uses the kiosk's screen, not an external lamp or Home Assistant light.
Test a short sunrise and alarm on the actual device before relying on it; screen
brightness and wake behavior depend on the kiosk and its settings.

### Time, weather and other settings

Clock cards default to **24-hour** time. **Time format** can also be set to
**12-hour** or **Automatic (device)** on each clock page; Automatic follows
Android's device time format, not Kiosk Satellite's separate clock or alarm
settings. Existing pages with an explicitly saved time format keep it. If a
clock still shows AM/PM after updating, edit that page and select **24-hour**.

To show local conditions, edit the **Weather** page in the right Swipe card
and set **Weather entity**. It shows the current conditions
and today's high and low when Kiosk Satellite supplies a daily forecast with
both values for today. If either value is missing, the high/low line is hidden.
Set **Weather entity** on Wide Digital separately to show its current
temperature. Without a weather entity, the clock still works.

Available settings vary by card: the editor offers face or widget selection,
time format, seconds, themes and alarm or weather sources where supported.
Template pages use **Red night (22:00 to 07:00)**, based on the kiosk's local
time. Cards can instead stay in their daytime colors or **Red night**.
Existing cards without a color setting stay in Day mode.
In **Settings > Plugin Manager > Clock Radio Lite > Language**, choose
**Kiosk Satellite** (the default) to follow KS's built-in language, or choose
**Danish** or **English** to override weekday and month names across all plugin
cards. This does not change KS's interface language or Home Assistant's weather
condition text. After updating from 0.18.11, select **Danish** to keep Danish
date names. Existing dashboards use the setting without needing to be recreated.

Both views use **100% UI scale**, zero margins on all four sides and zero card
and section spacing. Every Swipe card and all of its pages use **12 columns
and 10 rows**. On the Echo Show 8's regular grid, ten rows are **560 logical
pixels**. A 40 px gesture strip brings each view to **600 px**, within the
601 px viewport. Extra margins, spacing or a bottom separator can make it
taller again.

The Clock view keeps a **40 px space separator below each Swipe card** for
view navigation. Its column widths are **60% clock / 40% widget**
(`column_widths: [3, 2]`); the sections are in columns 0 and 1. Keep the clock
and widget Swipe cards at the same height and vertical position. The date
and calendar artwork uses a 385×560 portrait canvas rather than a square.

The Full-screen Clock view has a **40 px icon-only return strip above** its
Swipe card and no separator below it. The strip is a separate, non-interactive
Separator card: swipe it to change views, or swipe the clock to change faces.
To edit an existing strip, use **Style > Line**, no name,
**Icon > mdi:gesture-swipe-horizontal**, **Alignment > Center** and
**Spacing > 9 px** (40 px total at the default text scale). Keep it before the
Swipe card in the section's card list, not inside its pages.

All nine full-screen faces use a **962×560 canvas**, matching their card area
after the return strip rather than the old 960×480 aspect ratio. Stacked
Numerals centers the same proportions in both views.
Full Analog, Full Digital and Wide Analog have circular dials sized to the
available height, naturally leaving space at the sides. Green Analog's
numerals also follow a circle. Full Square Digital keeps its rounded
rectangle by design.

For older dashboards, use **Clock Radio full-screen clock** for the first
three Full-screen Clock pages, selecting Full analog, Full digital and Full
square digital; keep Wide Analog, Wide Digital and Green Analog. Apply the
view settings, column widths, ten-row sizes and gesture strips above, or create
a new dashboard from the template. The legacy combined StandBy card is unchanged.

In the remote editor, choose **Viewport > This kiosk** for the live device's
logical dimensions. The template now uses the Echo Show 8's reported
**962×601 logical viewport**, not its 1280×800 physical panel resolution.
Replacing a dashboard from a file retains its creation size; selecting a
viewport changes only the preview. Check the live dashboard after closing the editor: its
Header, Footer and Add card/section controls are not part of the clock view.
For other displays, resize each Swipe card and all its pages together; fixed
grid rows do not automatically fill every kiosk viewport. On a shorter screen,
reduce matching row counts so the gesture strips stay on-screen.
On narrow screens KS may stack the Clock view's sections; adjust the view's
column widths if needed.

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

The plugin's bridge makes no network requests. It uses the `host.read`
capability to follow the kiosk's own next alarm and publishes it and the chosen
language to its cards. KS contacts GitHub for installation and update checks.
KS reads a selected weather entity and optional next-alarm sensor from Home
Assistant and handles calendar and media data for its own cards.

## Development and releases

Install JDK 17 and Android SDK build-tools and a platform (for example,
`sdkmanager "platforms;android-35" "build-tools;35.0.0"`), with `ANDROID_HOME`
pointing to the SDK. Run `python3 -m unittest discover -s tests -v` and
`python3 tools/build.py 0.18.32`. The latter makes the ZIP, checksum and release
manifest in `dist/`. Local ZIP installation is for development only.

For a release, update the manifest, changelog and build command version, commit
and push, then publish the matching `v`-prefixed tag as a GitHub release. The
GitHub Actions workflow builds and attaches all three assets; KS requires
Actions-uploaded assets for repository installation.

`sdk/src` contains only the compile-time SDK 1 interface signatures used by the
bridge, matching the [plugin SDK](https://github.com/jxlarrea/kiosk-satellite-plugins).
They are not packaged; KS supplies the actual interfaces at runtime.

`clock-radion-ui.json` is the importable version of the template. After
editing `assets/templates/standby.json`, regenerate it with
`python3 tools/export_dashboard.py > clock-radion-ui.json`.
After editing the combined vector card, regenerate the independent cards with
`python3 tools/split_cards.py`.
Creating a dashboard from the template is recommended. Designed against the
[KS documentation](https://kiosksatellite.com/docs/native-dashboards/); layout
and swiping still need checking on the target kiosk.

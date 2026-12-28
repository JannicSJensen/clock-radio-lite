# Changelog

## 0.18.32

- Document how to use Kiosk Satellite's built-in sunrise alarms alongside the
  dashboard, including alarm sources, screensaver behavior and limitations.

## 0.18.31

- Align round full-screen alarms as close to the dial as the date.

## 0.18.30

- Match the round full-screen alarm text size to the date.

## 0.18.29

- Align the Wide Digital date and alarm with the top and bottom of the time.

## 0.18.28

- Center the alarm below the time on the small Square Digital clock.

## 0.18.27

- Place the alarm above 6 on the small Round Analog clock.
- Update the clock and alarm documentation with new face illustrations.

## 0.18.26

- Place the alarm above 6 on the small numbered analog clocks.

## 0.18.25

- Place the alarm below the seconds on the small round digital clocks.

## 0.18.24

- Place the alarm and date beside the round full-screen clock faces.

## 0.18.23

- Center the alarm indicator below the time on Full Square Digital.

## 0.18.22

- Align the Wide Digital alarm icon and time on the same line.

## 0.18.21

- Add a minimal stacked-numerals clock to both Clock and Full-screen Clock
  swipes, with 12/24-hour options and scheduled red night colors.

## 0.18.20

- Add a full-screen heart tunnel clock with seven themes, optional animation,
  red night colors and the existing next-morning alarm indicator.

## 0.18.19

- Add a split-flap clock to both Clock and Full-screen Clock swipes, with nine
  color themes, animated changes, optional red night colors and morning alarm.
- Existing dashboards can add the new flip clock card without replacing their layout.

## 0.18.18

- Show the kiosk's own next alarm on clock faces without Home Assistant.
  A selected next-alarm sensor still takes precedence.

## 0.18.17

- Target the Echo Show 8 (1st generation) at 962×601 logical pixels.
- Use a 60/40 clock/widget split with zero margins and spacing. Keep the
  independent swipes, matching ten-row pages and 40 px gesture strips.
- Enlarge the Clock view's circular dials and digital text, and redesign the
  date/calendar widgets for a tall 385×560 canvas without stretching circles.
- Resize all six clock-only faces to 962×560 with uniform round geometry.
  Keep the icon-only return strip at 40 px and remove the extra bottom space,
  so both views occupy 600 logical pixels on the regular grid.
- Regenerate the importable dashboard. Existing saved layouts need the new
  template/import or manual edits; the legacy combined StandBy card is unchanged.

## 0.18.16

- Automatically show a mini-player in the Clock view's right-hand widget area
  while the kiosk's followed player has an active track, including while paused.
- Show artwork, track and artist, progress, supported previous/play-pause/next
  controls and volume when available. Restore the selected widget when idle.
- Add a per-widget switch to disable the automatic mini-player without changing
  the independent clock/widget swipes or existing dashboard layout.

## 0.18.15

- Remove the "Swipe to Clock" text from the full-screen return strip while
  retaining its swipe icon and touch area.

## 0.18.14

- Add a labelled, finger-sized "Swipe to Clock" strip above the full-screen
  clock carousel, outside its page-swipe area.
- Reserve one clock row for the return strip: match the Swipe card, all six
  pages and card defaults at ten rows without enlarging the view.

## 0.18.13

- Make Full Analog, Full Digital and Wide Analog dials circular, including
  their tick marks and hand movements. Keep Full Square Digital unchanged.
- Arrange Green Analog's large numerals on a circle and fit Full Digital's
  time inside its circular seconds ring.
- Use the device-tested 12-column, 11-row size for the full-screen Swipe card,
  all six clock pages and the corresponding card defaults.
- Regenerate the dashboard import and replace preview-based sizing guidance
  with the confirmed live-device configuration.

## 0.18.12

- Add a plugin-wide Language selector: follow Kiosk Satellite (default), or
  override date names with Danish or English across all clock and widget cards.
- Replace the always-Danish behavior with a small native settings bridge;
  select Danish after updating to retain Danish date names.

## 0.18.11

- Show Danish weekday and month names in calendars, date widgets and clock
  cards regardless of the kiosk's language.

## 0.18.10

- Preserve the proportions of all six full-screen clock faces when the kiosk
  gives their cards an area that isn't exactly 2:1.

## 0.18.9

- Match the Echo Show 5 preset's exact 787x393 logical viewport. Give every
  full-screen page eight gapless rows (384 px) and a 9 px view-navigation
  strip, with no scrolling or large unused area on that preset.
- Clarify that editor controls enlarge the preview canvas and that dashboards
  created on a larger kiosk need the Echo Show 5 viewport selected.

## 0.18.8

- Fill the Echo Show 5's landscape display with all six full-screen clock
  faces, including dedicated wide analog, digital and rounded-rectangle
  digital artwork. Keep a small blank strip for view navigation.
- Align the widget's card with the clock and center the Date text.

## 0.18.7

- Center the widget vertically while keeping blank areas for view swipes.

## 0.18.6

- Shorten the widget Swipe card and make its blank view-navigation area larger
  and visible on an Echo Show 5, while keeping the clock's size.

## 0.18.5

- Hide Swipe card page dots on the clock, widget and full-screen clock.

## 0.18.4

- Enlarge the Square Digital time and seconds ring further.

## 0.18.3

- Enlarge the Square Digital clock and its time for easier reading.

## 0.18.2

- Size all full-screen clock pages for the shorter Echo Show 5 display and
  keep the Green Analog face visible without cropping.

## 0.18.1

- Remove the Clock view's extra top margin to improve positioning on Echo Show 5.

## 0.18.0

- Add a full-screen Green Analog face with oversized numerals, a date,
  optional seconds and next-morning alarm, and a red night palette.

## 0.17.0

- Add an optional morning alarm indicator to all full-screen clock faces.
  The wide clocks now use the same today-or-tomorrow morning rule.

## 0.16.1

- Default clock cards and new template pages to 24-hour time, independently
  of Android's device time format.

## 0.16.0

- Remove the Alarms and Music Player views from newly created dashboards;
  use Kiosk Satellite's built-in alarm and music features instead.

## 0.15.0

- Add wide full-screen analog and digital clocks with the date, optional
  weather and an optional Home Assistant next-alarm sensor.
- Restyle the Date and calendar widget with a two-color date and Sunday-first
  calendar to match the original clock.

## 0.14.0

- Enlarge the Full-screen Clock view's three faces and reserve a smaller
  swipe area below them for dashboard navigation.

## 0.13.0

- Add Square Digital to the Full-screen Clock view.

## 0.12.0

- Enlarge the Clock view's clock and widget swipe cards and adjust the top
  margin to keep them near the center on an Echo Show 8.

## 0.11.0

- Add a square digital clock with a seconds ring and a centered large-date
  widget, inspired by the original Clock Radio layout.

## 0.10.3

- Add a shortcut from the Alarms view to KS's full alarm editor for choosing
  an alarm tone or music.

## 0.10.2

- Move the Clock view down toward the center on an Echo Show 8 with a
  configurable top margin.

## 0.10.1

- Remove the overlapping date from the full analog and digital clock faces.
- Include the new Full-screen Clock view merged after 0.10.0.

## 0.10.0

- Replace the calendar and alarm shortcuts with Kiosk Satellite's live Time
  Alarm list, including alarm controls. Requires Kiosk Satellite 2026.12.30.

## 0.9.2

- Hide the dashboard close button in the import file and document how to hide
  it for dashboards created from the template.

## 0.9.1

- Remove the visible view headers and provide an empty swipe area below the
  clock and widget for navigation between views.

## 0.9.0

- Replace the clock's swipe instruction with a small `...` swipe area on every
  view.

## 0.8.1

- Remove the Settings view.

## 0.8.0

- Replace view-navigation buttons and clock hold shortcuts with swipe-only
  navigation. Enable Kiosk Satellite's dashboard carousel to switch views.
- Add a swipe area above the clock, leaving the two inner swipe cards independent.

## 0.7.0

- Make Kiosk Satellite's Music Library the main music browsing entry point.
- Show the followed player's queue on the Music Player view, with tap to play
  and an empty or unsupported queue message.

## 0.6.0

- Replace the combined controls view with Alarms, Music Player and Settings
  views, with navigation between them and back to the clock.
- Keep Kiosk Satellite's native alarm and music controls; explain how to
  configure the dashboard and kiosk in Settings.

## 0.5.0

- Split the clock view into independently swipeable clock and widget sections.
- Keep the original combined card for existing dashboards.

## 0.4.1

- Fix clock pages appearing tiny inside the Swipe card by sizing each page.
- Remove the bottom dock; swipe through all layouts and hold the clock for controls.

## 0.4.0

- Add all 17 clock layouts to the template and import file, grouped by widget.
- Add the red night palette with a 22:00–07:00 option, improve the date widgets,
  and show weather highs and lows when today's forecast is available.

## 0.3.0

- Publish as a Kiosk Satellite repository plugin with verified release assets.
- Add a native dashboard template with five swipeable clock views.

## 0.2.0

- Prototype five clock faces, configurable widgets and a Swipe dashboard.

# Clock Radio Lite

## Architecture

- This is a Kiosk Satellite native dashboard plugin, not the Clock Radio app.
  A minimal Java bridge publishes the global language setting as
  `data.settings.language`; KS still renders every card from JSON assets.
  `kiosk-satellite-plugin.json` registers its skin, card definitions,
  settings and dashboard template; the corresponding JSON assets are drawn by
  Kiosk Satellite. Preserve the existing `standby` card for dashboards created
  with earlier versions.
- The StandBy template has a Clock view with independent clock and widget Swipe
  sections and a Full-screen Clock view. Each swipe and its
  pages have matching row sizes. View navigation requires KS's horizontal
  dashboard carousel; the full-screen return strip is outside the clock Swipe card.
  The skin supplies the dashboard palette, while the vector cards calculate their own clock colors,
  local time, calendar and optional Home Assistant weather.
- Template-created dashboards are editable copies: plugin updates do not migrate
  existing dashboards. Layout, swiping and controls need verification on a
  target kiosk; browser screenshots show the earlier combined card.
- The target is an Echo Show 8 (1st generation): 962x601 logical pixels,
  1280x800 physical pixels at 1.33x scale. At 100% UI scale the regular grid's
  ten rows are 560 px; keep each view's gesture strip at 40 px for a 600 px
  footprint, with zero margins/spacing and no extra bottom separator.
  The Clock view uses 60/40 columns and a 385x560 portrait widget; all
  clock-only vectors use 962x560. Preserve uniform scaling of round geometry.
  The return strip must be outside the Swipe card, so it does not change faces.

## Development

- Run all tests: `python3 -m unittest discover -s tests -v`.
- Tests and builds require JDK 17 and an Android SDK with a platform and
  build-tools, selected by `ANDROID_HOME`. `sdk/src` holds compile-only SDK 1
  signatures; never package those interfaces in `plugin.jar`.
- Run one test: `python3 -m unittest discover -s tests -p 'test_plugin.py' -k test_import_file_matches_the_plugin_template -v`.
- Build the local package: `python3 tools/build.py VERSION`, where `VERSION`
  exactly matches the manifest version. Output goes to ignored `dist/`; the
  ZIP, checksum and copied manifest are release assets.
- `assets/cards/standby.json` is the source for the split clock and widget
  vectors. After changing it, run `python3 tools/split_cards.py` and commit the
  generated card assets. The splitter locates its boundary using the widget's
  calendar heading operation; update it if that operation changes.
- The generated widget wraps its vector and `assets/cards/widget-player.json`
  in mutually exclusive layers. Regenerate after editing the mini-player too;
  use KS's `player` context and actions, not a fixed Home Assistant entity.
- After changing the dashboard template or relevant manifest fields, regenerate
  the tracked import file with
  `python3 tools/export_dashboard.py > clock-radion-ui.json`.
- Keep manifest settings, template page values and vector expressions aligned.
  The tests check generated assets, template navigation and options, the import
  file, and package contents.

## Releases

Update the manifest version, changelog and README build command together. Commit
and push, then publish the matching `v`-prefixed tag as a GitHub release. The
release workflow builds and attaches the ZIP, checksum and manifest; Kiosk
Satellite repository installation requires GitHub Actions-uploaded assets.

Reference: [Kiosk Satellite native dashboards](https://kiosksatellite.com/docs/native-dashboards/)
and [plugin SDK](https://github.com/jxlarrea/kiosk-satellite-plugins).

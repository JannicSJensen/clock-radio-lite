# Clock Radio Lite

## Architecture

- This is a files-only Kiosk Satellite native dashboard plugin, not the Clock
  Radio app. `kiosk-satellite-plugin.json` registers its skin, card definitions,
  settings and dashboard template; the corresponding JSON assets are drawn by
  Kiosk Satellite. Preserve the existing `standby` card for dashboards created
  with earlier versions.
- The StandBy template has a clock view with independent clock and widget Swipe
  sections, plus Alarms, Music Player and Settings views. Each swipe and its
  pages have matching row sizes. View navigation requires KS's horizontal
  dashboard carousel; the clock header is a swipe target outside the Swipe cards.
  The skin supplies the dashboard palette, while the vector cards calculate their own clock colors,
  local time, calendar and optional Home Assistant weather.
- Template-created dashboards are editable copies: plugin updates do not migrate
  existing dashboards. Layout, swiping and controls need verification on a
  target kiosk; browser screenshots show the earlier combined card.

## Development

- Run all tests: `python3 -m unittest discover -s tests -v`.
- Run one test: `python3 -m unittest discover -s tests -p 'test_plugin.py' -k test_import_file_matches_the_plugin_template -v`.
- Build the local package: `python3 tools/build.py VERSION`, where `VERSION`
  exactly matches the manifest version. Output goes to ignored `dist/`; the
  ZIP, checksum and copied manifest are release assets.
- `assets/cards/standby.json` is the source for the split clock and widget
  vectors. After changing it, run `python3 tools/split_cards.py` and commit the
  generated card assets. The splitter locates its boundary using the combined
  card's full-clock date operation; update it if that operation changes.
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

# Changelog

## [1.0.1] - 2026-12-22

### Fixed
- Removed accidentally included shell commands and duplicated Python code that prevented the quirk from loading (PR #1 by dhzl84).
- Verified Python syntax; the original quirk logic is unchanged.

## [1.0.0] - 2026-12-06

### Added
- Custom ZHA quirk for TS0505B (_TZ3210_iystcadi).
- Tuya-specific 0xE1 RGB command support.
- RGB hue, saturation and brightness control.
- RGB and white light mode switching.
- Standard Home Assistant light control integration.
- Installation and troubleshooting documentation.

### Fixed
- White LEDs remaining active in RGB mode.
- Unwanted white LEDs when adjusting RGB brightness.

### Known limitations
- Smooth transitions are not supported.
- RGB mode defaults after Home Assistant restart.
- Other firmware versions remain untested.

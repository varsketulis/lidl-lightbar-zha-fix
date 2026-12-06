# Lidl Light Bar ZHA Fix

Custom ZHA quirk for the Lidl Livarno Lux TS0505B
RGB+CCT Zigbee light bar.

## Problem

The white LEDs remain active when selecting RGB colors,
resulting in washed-out colors. Changing brightness
can also activate the white LEDs.

Power cycling only provides a temporary solution.

## Solution

This custom quirk uses the Tuya-specific Zigbee
command 0xE1 to control RGB hue, saturation and
brightness simultaneously.

Standard ZHA commands are translated into compatible
commands while preserving white light control.

## Tested hardware

| Component | Details |
|---|---|
| Device | Lidl Livarno Lux Light Bar |
| Model | TS0505B |
| Manufacturer | _TZ3210_iystcadi |
| Firmware | 0x00000042 |
| Coordinator | SONOFF ZBDongle-E |
| Home Assistant | 2026.4.4 |
| Installation | Docker / Container |
| Integration | ZHA |

## Features

- RGB color control without unwanted white LEDs.
- RGB brightness adjustment.
- On/off control.
- White color temperature control.
- Switching between RGB and white light.
- Standard Home Assistant light controls.
- No hardware modifications required.
- No migration to Zigbee2MQTT required.

## Installation

1. Back up your Home Assistant configuration.
2. Create a folder named `custom_zha_quirks`
   inside your Home Assistant configuration directory.
3. Download `lidl_lightbar.py` from this repository.
4. Place the file inside `custom_zha_quirks`.
5. Add the following to `configuration.yaml`:

```yaml
zha:
  enable_quirks: true
  custom_quirks_path: /config/custom_zha_quirks/
```

If a `zha:` section already exists, merge the settings
instead of creating a duplicate section.

6. Validate your Home Assistant configuration.
7. Restart Home Assistant.
8. Test color and brightness controls.

## Docker installation

From your Docker host, enter the Home Assistant
container:

```bash
docker exec -it homeassistant bash
```

The configuration directory is usually `/config`.

Adjust the container name and configuration path
if your installation uses different values.

## Verification

Open the device in Home Assistant:

Settings > Devices & services > Devices >
Your light bar > Manage Zigbee device

The standard Color cluster should be replaced
by `LidlColorCluster`.

## Technical details

The quirk uses Zigbee cluster `0x0300`
and command `0xE1`.

| Parameter | Range | Type |
|---|---|---|
| Hue | 0-359 | uint16 |
| Saturation | 0-1000 | uint16 |
| Brightness | 0-1000 | uint16 |

## Known limitations

- Smooth transitions are not implemented.
- RGB mode is the default after a Home Assistant restart.
- Compatibility with other TS0505B variants is untested.
- Future ZHA updates may require code adjustments.

## Uninstallation

1. Remove `lidl_lightbar.py` from `custom_zha_quirks`.
2. Restart Home Assistant.

## Related issues

- [ZHA Issue #1567](https://github.com/zigpy/zha-device-handlers/issues/1567)

## Credits

Developed and tested by varsketulis

This is an unofficial community workaround and
is not affiliated with Lidl, Tuya or Home Assistant.

## License

Apache License 2.0

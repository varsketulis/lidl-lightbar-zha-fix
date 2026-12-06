cat > /config/custom_zha_quirks/lidl_lightbar.py <<'PY'
import colorsys
import zigpy.types as t

from zigpy.zcl import foundation
from zigpy.zcl.clusters.lighting import Color
from zigpy.zcl.clusters.general import LevelControl, OnOff
from homeassistant.util.color import color_xy_to_RGB, color_RGB_to_xy

try:
    from zhaquirks.clusters import CustomCluster
    from zhaquirks.builder import QuirkBuilder
except ImportError:
    from zigpy.quirks import CustomCluster
    from zigpy.quirks.v2 import QuirkBuilder


def success(result):
    return result is not None and result[1] == foundation.Status.SUCCESS


class LidlColorCluster(CustomCluster, Color):
    rgb_mode = True
    last_hs = None
    last_level = None

    class ServerCommandDefs(Color.ServerCommandDefs):
        tuya_rgb_brightness = foundation.ZCLCommandDef(
            id=0xE1,
            schema={
                "hue": t.uint16_t,
                "saturation": t.uint16_t,
                "brightness": t.uint16_t,
            },
            is_manufacturer_specific=False,
        )

    def get_hs(self):
        if self.last_hs is not None:
            return self.last_hs
        x = self.get("current_x")
        y = self.get("current_y")
        if x and y:
            r, g, b = color_xy_to_RGB(x / 65535, y / 65535)
            h, s, _ = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            return round(h * 360) % 360, round(s * 1000)
        return 240, 1000

    def get_level(self):
        return self.last_level or self.endpoint.in_clusters[8].get("current_level") or 127

    async def send_rgb(self, hue, saturation, level):
        level = max(1, min(254, int(level)))
        hue = int(hue) % 360
        saturation = max(0, min(1000, int(saturation)))

        result = await super().command(
            0xE1,
            hue=hue,
            saturation=saturation,
            brightness=round(level * 1000 / 254),
        )

        if success(result):
            self.rgb_mode = True
            self.last_hs = (hue, saturation)
python /config/custom_zha_quirks/lidl_lightbar.pyvel()gs, **kwargs))
aviete:/config# deivdocker exec homeassistant cat /config/custom_zha_quirks/lidl_lightbar.pylidl_lightbar.py
import colorsys
import zigpy.types as t

from zigpy.zcl import foundation
from zigpy.zcl.clusters.lighting import Color
from zigpy.zcl.clusters.general import LevelControl, OnOff
from homeassistant.util.color import color_xy_to_RGB, color_RGB_to_xy

try:
    from zhaquirks.clusters import CustomCluster
    from zhaquirks.builder import QuirkBuilder
except ImportError:
    from zigpy.quirks import CustomCluster
    from zigpy.quirks.v2 import QuirkBuilder


def success(result):
    return result is not None and result[1] == foundation.Status.SUCCESS


class LidlColorCluster(CustomCluster, Color):
    rgb_mode = True
    last_hs = None
    last_level = None

    class ServerCommandDefs(Color.ServerCommandDefs):
        tuya_rgb_brightness = foundation.ZCLCommandDef(
            id=0xE1,
            schema={
                "hue": t.uint16_t,
                "saturation": t.uint16_t,
                "brightness": t.uint16_t,
            },
            is_manufacturer_specific=False,
        )

    def get_hs(self):
        if self.last_hs is not None:
            return self.last_hs
        x = self.get("current_x")
        y = self.get("current_y")
        if x and y:
            r, g, b = color_xy_to_RGB(x / 65535, y / 65535)
            h, s, _ = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            return round(h * 360) % 360, round(s * 1000)
        return 240, 1000

    def get_level(self):
        return self.last_level or self.endpoint.in_clusters[8].get("current_level") or 127

    async def send_rgb(self, hue, saturation, level):
        level = max(1, min(254, int(level)))
        hue = int(hue) % 360
        saturation = max(0, min(1000, int(saturation)))

        result = await super().command(
            0xE1,
            hue=hue,
            saturation=saturation,
            brightness=round(level * 1000 / 254),
        )

        if success(result):
            self.rgb_mode = True
            self.last_hs = (hue, saturation)
            self.last_level = level

            r, g, b = colorsys.hsv_to_rgb(
                hue / 360, saturation / 1000, 1
            )
            x, y = color_RGB_to_xy(
                round(r * 255), round(g * 255), round(b * 255)
            )
            self._update_attribute(0x0003, round(x * 65535))
            self._update_attribute(0x0004, round(y * 65535))
            self._update_attribute(0x0008, 1)
            self.endpoint.in_clusters[8]._update_attribute(0, level)

        return result

    async def command(self, command_id, *args, **kwargs):
        if command_id == 0x07:
            x = args[0] if args else kwargs["color_x"]
            y = args[1] if len(args) > 1 else kwargs["color_y"]

            r, g, b = color_xy_to_RGB(x / 65535, y / 65535)
            h, s, _ = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)

            return await self.send_rgb(
                round(h * 360), round(s * 1000), self.get_level()
            )

        if command_id == 0x06:
            h = args[0] if args else kwargs["hue"]
            s = args[1] if len(args) > 1 else kwargs["saturation"]
            return await self.send_rgb(
                round(h * 360 / 254),
                round(s * 1000 / 254),
                self.get_level(),
            )

        result = await super().command(command_id, *args, **kwargs)

        if command_id == 0x0A and success(result):
            self.rgb_mode = False

        return result


class LidlLevelCluster(CustomCluster, LevelControl):
    async def command(self, command_id, *args, **kwargs):
        color = self.endpoint.in_clusters[0x0300]

        if command_id in (0x00, 0x04) and color.rgb_mode:
            level = int(args[0] if args else kwargs["level"])
            onoff = self.endpoint.in_clusters[6]

            if level == 0 and command_id == 0x04:
                return await onoff.off()

            if command_id == 0x04 and not onoff.get("on_off"):
                result = await onoff.raw_on()
                if not success(result):
                    return result

            hue, saturation = color.get_hs()
            return await color.send_rgb(hue, saturation, level)

        return await super().command(command_id, *args, **kwargs)


class LidlOnOffCluster(CustomCluster, OnOff):
    async def raw_on(self):
        result = await super().command(0x01)
        if success(result):
            self._update_attribute(0, True)
        return result

    async def command(self, command_id, *args, **kwargs):
        result = await super().command(command_id, *args, **kwargs)

        if command_id == 0x01 and success(result):
            color = self.endpoint.in_clusters[0x0300]
            if color.rgb_mode:
                hue, saturation = color.get_hs()
                return await color.send_rgb(
                    hue, saturation, color.get_level()
                )

        return result


(
    QuirkBuilder("_TZ3210_iystcadi", "TS0505B")
    .replaces(LidlColorCluster)
    .replaces(LidlLevelCluster)
    .replaces(LidlOnOffCluster)
    .add_to_registry()
)

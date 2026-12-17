#!/usr/bin/env python3
"""Offline source, shape and readability regression checks for the Blueglass preset."""

from collections import Counter
import re
import unittest
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
MAIN = ROOT / "TMessagesProj/src/main"
JAVA = MAIN / "java/org/telegram"
ACTION = JAVA / "ui/ActionBar"
RAW = (ACTION / "BlueglassPalette.java").read_text()
MAP = (ACTION / "BlueglassTheme.java").read_text()
THEME = (ACTION / "Theme.java").read_text()
MESSAGE = (ACTION / "MessageDrawable.java").read_text()
COLORS = {name: int(value, 16) for name, value in re.findall(
    r"static final int (\w+) = (0x[\da-f]+);", RAW, re.I)}
VALUES = ("WALLPAPER_TOP", "WALLPAPER_MID", "WALLPAPER_BOTTOM", "WALLPAPER_HAZE")
BUBBLES = ("IN_BUBBLE", "OUT_BUBBLE", "IN_BUBBLE_SELECTED", "OUT_BUBBLE_SELECTED")


def rgb(color):
    return tuple((color >> shift) & 255 for shift in (16, 8, 0))


def mix(top, bottom):
    weight = (top >> 24) / 255
    return tuple(a * weight + b * (1 - weight) for a, b in zip(rgb(top), rgb(bottom)))


def luminance(channels):
    def linear(channel):
        value = channel / 255
        return value / 12.92 if value <= .04045 else ((value + .055) / 1.055) ** 2.4
    return sum(weight * linear(value) for weight, value in zip((.2126, .7152, .0722), channels))


def contrast(a, b):
    lo, hi = sorted((luminance(a), luminance(b)))
    return (hi + .05) / (lo + .05)


class BlueglassTests(unittest.TestCase):
    def assert_ratio(self, ink, surface, minimum):
        ratio = contrast(rgb(COLORS[ink]), surface)
        self.assertGreaterEqual(ratio, minimum, f"{ink}: {ratio:.2f} < {minimum} on {surface}")

    def test_text_metadata_reply_and_links_in_every_bubble_state(self):
        for background in VALUES:
            for bubble in BUBBLES:
                surface = mix(COLORS[bubble], COLORS[background])
                with self.subTest(background=background, bubble=bubble):
                    for ink in ("TEXT", "MESSAGE_LINK", "REPLY_NAME"):
                        self.assert_ratio(ink, surface, 4.5)
                    time = "IN_TIMESTAMP" if bubble.startswith("IN_") else "OUT_TIMESTAMP"
                    self.assert_ratio(time, surface, 4.5)
                    self.assert_ratio("REPLY_LINE", surface, 3)

    def test_text_over_opaque_composer_and_header_hold_up_without_blur(self):
        for surface in ("HEADER", "COMPOSER", "SURFACE", "SURFACE_RAISED"):
            with self.subTest(surface=surface):
                for ink in ("TEXT", "SECONDARY", "ACCENT"):
                    self.assert_ratio(ink, rgb(COLORS[surface]), 4.5)
        self.assert_ratio("ON_ACCENT", rgb(COLORS["ACCENT"]), 4.5)

    def test_background_tints_not_copied_screenshot_and_wallpaper_is_not_downloading(self):
        self.assertNotEqual(COLORS["IN_BUBBLE"], COLORS["OUT_BUBBLE"])
        for surface in (COLORS["IN_BUBBLE"], COLORS["OUT_BUBBLE"]):
            self.assertTrue(200 <= surface >> 24 < 255)
        wallpaper = (ACTION / "BlueglassWallpaper.java").read_text()
        self.assertIn("new LinearGradient", wallpaper)
        self.assertIn("canvas.drawPath", wallpaper)
        self.assertNotRegex(wallpaper, r"\bBitmap(?:Drawable|Factory)?\b|https?://|FileInputStream")
        self.assertIn("if (!overrideTheme && currentTheme.isBlueglass())", THEME)

    def test_palette_keys_declared_once_and_platform_default_state_not_overwritten(self):
        known = set(re.findall(r"public static final int (key_\w+)", THEME))
        assignments = re.findall(r"set\(colors,.*?\);", MAP, re.S)
        used = Counter(re.findall(r"\bkey_\w+\b", "\n".join(assignments)))
        self.assertGreaterEqual(len(used), 150)
        self.assertFalse(set(used) - known)
        self.assertTrue(all(count == 1 for count in used.values()))
        self.assertTrue({"key_chat_inBubbleSelected", "key_chat_outBubbleSelected", "key_chat_inTimeText",
                         "key_chat_outTimeText", "key_chat_messageLinkIn", "key_chat_messageLinkOut"} <= set(used))
        self.assertIn("fallback.clone()", MAP)

    def test_native_selection_registration_restore_and_copy_are_code_only(self):
        registered = THEME.split("themeInfo.name = BlueglassPalette.THEME_KEY;", 1)[1].split(
            'String themesString = themeConfig.getString("themes2", null);', 1)[0]
        self.assertIn("themeInfo.blueglass = true", registered)
        self.assertIn("themes.add(themeInfo)", registered)
        self.assertIn("themesDict.put(themeInfo.getKey(), themeInfo)", registered)
        self.assertNotIn("themeInfo.assetName =", registered)
        self.assertNotIn("themeInfo.pathToFile =", registered)
        self.assertIn("this.blueglass = other.blueglass;", THEME)
        self.assertIn("if (isBlueglass()) return true;", THEME)
        self.assertIn('if ("Blue".equals(name))', THEME)
        self.assertIn('else if (info.isMonet() || info.isBlueglass())', THEME)
        for file in ("values", "values-ru"):
            tree = ElementTree.parse(MAIN / f"res/{file}/blueglass.xml")
            title = tree.find("string[@name='BlueglassThemeName']")
            self.assertTrue(title is not None and title.text)

    def test_sync_and_async_selection_uses_same_owned_palette_and_never_uploads_it(self):
        self.assertIn("if (info.isBlueglass()) return BlueglassTheme.createColors();", THEME)
        self.assertEqual(THEME.count("if (themeInfo.isBlueglass() || themeInfo.pathToFile != null || themeInfo.assetName != null)"), 2)
        self.assertEqual(THEME.count('editor.putString("theme", themeInfo.getKey());'), 2)
        self.assertIn("generation != applyThemeGeneration", THEME)
        self.assertEqual(THEME.count("if (!themeInfo.isBlueglass() && previousTheme == null && save && !switchingNightTheme)"), 3)
        self.assertIn("if (themeInfo.isBlueglass() || getParentActivity() == null", (JAVA/"ui/ThemeActivity.java").read_text())

    def test_code_native_previews_dont_turn_null_paths_into_file_objects(self):
        paths = ["ui/ActionBar/EmojiThemes.java", "ui/PeerColorActivity.java", "ui/ChannelColorActivity.java",
                 "ui/Stories/recorder/PreviewView.java", "ui/Components/Paint/Views/MessageEntityView.java"]
        for path in paths:
            with self.subTest(path=path):
                source = (JAVA / path).read_text()
                self.assertIn("Theme.readBaseThemeColors(themeInfo", source)
                self.assertNotIn("getThemeFileValues(new File(themeInfo.pathToFile), null, wallpaperLink)", source)

    def test_pill_geometry_only_in_supported_chat_mode_and_marks_cached_shape(self):
        check = MESSAGE.split("private boolean usesBlueglassShape()", 1)[1].split("}", 1)[0]
        self.assertIn("currentType == TYPE_TEXT", check)
        self.assertIn("!isCompact()", check)
        self.assertIn("!botButtonsBottom", check)
        self.assertIn("Theme.isBlueglass(resourcesProvider)", check)
        self.assertIn("lastBlueglassShape != blueglassShape", MESSAGE)
        self.assertIn("BlueglassPalette.clampRadius", MESSAGE)
        self.assertIn("chatTheme == null &&", (JAVA/"ui/ChatActivity.java").read_text())
        self.assertNotRegex(MESSAGE, r"SharedConfig\.bubbleRadius\s*=")


if __name__ == "__main__":
    unittest.main()

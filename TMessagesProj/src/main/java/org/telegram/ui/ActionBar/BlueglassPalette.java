package org.telegram.ui.ActionBar;

/** Original, opaque inks plus deliberately bounded glass tints. No Android/IO dependencies. */
public final class BlueglassPalette {
    private BlueglassPalette() {}

    public static final String THEME_KEY = "builtin_blueglass_navy_v1";

    public static final int WALLPAPER_TOP = 0xff233553;
    public static final int WALLPAPER_MID = 0xff31476b;
    public static final int WALLPAPER_BOTTOM = 0xff3d567d;
    public static final int WALLPAPER_HAZE = 0xff50688e;

    public static final int SURFACE = 0xff192a45;
    public static final int SURFACE_RAISED = 0xff233755;
    public static final int HEADER = 0xff233553;
    public static final int PRESSED = 0x337fafd8;
    public static final int SELECTED = 0x4d83b6e6;
    public static final int DIVIDER = 0xff3c506e;

    public static final int IN_BUBBLE = 0xe94b5f80;
    public static final int OUT_BUBBLE = 0xe3334973;
    public static final int IN_BUBBLE_SELECTED = 0xfa506487;
    public static final int OUT_BUBBLE_SELECTED = 0xfa415a82;
    public static final int EDGE = 0x527f98ba;
    public static final int EDGE_SELECTED = 0x789db6d6;
    public static final int COMPOSER = 0xff33496d;
    public static final int COMPOSER_EDGE = 0x80778fb0;

    public static final int TEXT = 0xfff7faff;
    public static final int SECONDARY = 0xffcbd9ed;
    public static final int IN_TIMESTAMP = 0xffdce7f8;
    public static final int OUT_TIMESTAMP = 0xffc6d6ed;
    public static final int ACCENT = 0xffa4cdff;
    public static final int ON_ACCENT = 0xff142b50;
    public static final int MESSAGE_LINK = 0xffd1e8ff;
    public static final int REPLY_NAME = 0xffe0ebfa;
    public static final int REPLY_LINE = 0xffb0c3df;
    public static final int ERROR = 0xffffa7a5;
    public static final int POSITIVE = 0xff94d9c5;

    public static final float BUBBLE_RADIUS_DP = 24f;
    public static final float BUBBLE_STROKE_DP = .65f;

    public static float messageRadiusDp(int configuredRadius) {
        return configuredRadius == 17 ? BUBBLE_RADIUS_DP : Math.max(0, configuredRadius);
    }

    public static float clampRadius(float width, float height, float radius) {
        return Math.max(0, Math.min(radius, Math.min(width, height) / 2f));
    }
}

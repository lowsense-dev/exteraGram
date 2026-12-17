package org.telegram.ui.ActionBar;

import android.graphics.Canvas;
import android.graphics.ColorFilter;
import android.graphics.LinearGradient;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.PixelFormat;
import android.graphics.Rect;
import android.graphics.Shader;
import android.graphics.drawable.Drawable;

/** A static sky gradient with original wisps; no bitmap, remote wallpaper or device blur required. */
final class BlueglassWallpaper extends Drawable {
    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG | Paint.DITHER_FLAG);
    private final Shader sky = new LinearGradient(.18f, 0, .66f, 1,
            new int[]{BlueglassPalette.WALLPAPER_TOP, BlueglassPalette.WALLPAPER_MID, BlueglassPalette.WALLPAPER_BOTTOM},
            new float[]{0f, .52f, 1f}, Shader.TileMode.CLAMP);

    private final Path[] wisps = {
            wisp(-.12f, .17f, .36f, .26f, .68f, .33f, 1.16f, .36f, .043f),
            wisp(-.10f, .32f, .20f, .30f, .44f, .38f, 1.10f, .40f, .038f),
            wisp(-.18f, .43f, .36f, .53f, .62f, .47f, 1.14f, .57f, .055f),
            wisp(-.10f, .65f, .36f, .73f, .74f, .65f, 1.12f, .74f, .053f),
            wisp(-.12f, .86f, .26f, .82f, .69f, .88f, 1.17f, .85f, .046f)
    };
    private final Shader[] haze = {
            band(.18f, .39f, 0x36), band(.29f, .43f, 0x27), band(.41f, .61f, 0x34),
            band(.64f, .78f, 0x34), band(.81f, .94f, 0x28)
    };
    private int alpha = 255;

    private static Path wisp(float x0, float y0, float x1, float y1, float x2, float y2,
            float x3, float y3, float thickness) {
        Path path = new Path();
        path.moveTo(x0, y0);
        path.cubicTo(x1, y1, x2, y2, x3, y3);
        path.cubicTo(x2, y2 + thickness, x1, y1 + thickness * .3f, x0, y0 + thickness);
        path.close();
        return path;
    }

    private static Shader band(float from, float to, int opacity) {
        int transparent = BlueglassPalette.WALLPAPER_HAZE & 0x00ffffff;
        return new LinearGradient(0, from, .08f, to,
                new int[]{transparent, transparent | (opacity << 24), transparent},
                new float[]{0f, .58f, 1f}, Shader.TileMode.CLAMP);
    }

    @Override public void draw(Canvas canvas) {
        Rect bounds = getBounds();
        if (bounds.isEmpty() || alpha == 0) return;
        int saved = canvas.save();
        canvas.clipRect(bounds);
        if (alpha != 255) canvas.saveLayerAlpha(bounds.left, bounds.top, bounds.right, bounds.bottom, alpha);
        canvas.translate(bounds.left, bounds.top);
        canvas.scale(bounds.width(), bounds.height());
        paint.setShader(sky);
        canvas.drawRect(0, 0, 1, 1, paint);
        for (int i = 0; i < wisps.length; i++) {
            paint.setShader(haze[i]);
            canvas.drawPath(wisps[i], paint);
        }
        canvas.restoreToCount(saved);
    }

    @Override public void setAlpha(int alpha) {
        if (this.alpha != alpha) {
            this.alpha = alpha;
            invalidateSelf();
        }
    }

    @Override public int getAlpha() { return alpha; }

    @Override public void setColorFilter(ColorFilter colorFilter) {
        paint.setColorFilter(colorFilter);
        invalidateSelf();
    }

    @Override public int getOpacity() { return alpha == 255 ? PixelFormat.OPAQUE : PixelFormat.TRANSLUCENT; }
}

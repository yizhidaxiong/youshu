# -*- coding: utf-8 -*-
"""重新生成安卓自适应图标前景 / 启动图标（修复桌面图标被遮罩裁切、放大）。

问题根因：旧版 ic_launcher_foreground.png 把整张 1254px 的 logo（含蓝色圆角底板）
按「满 108dp 画布」绘制。自适应图标只有中间约 72dp 可见（安全区 66dp 圆），
于是成品只剩中间约 2/3 的放大局部，桌面图标被严重裁切/缩放异常。

修复方式：把 logo 里的白色图形（柱状图箭头 + 「有数」二字）单独抠出，作为自适应
图标前景层，按 66dp 安全圆居中摆放（内容宽约 52dp），底色交给渐变背景层；
任何形状的启动器遮罩（圆 / 方 / 圆角方 / 水滴）都能完整显示。

同时生成启动页图标 splash_logo.png（白色画布居中的完整 logo 圆角底板）。
"""
import os
import numpy as np
from PIL import Image

ROOT = "E:/有数"
LOGO = os.path.join(ROOT, "logo.png")
AND = "E:/youshu/android/app/src/main/res"
DENS = {"mdpi": 1.0, "hdpi": 1.5, "xhdpi": 2.0, "xxhdpi": 3.0, "xxxhdpi": 4.0}

# 自适应图标规范：画布 108dp，可见遮罩 72dp，保证完全可见的安全区直径 66dp
CANVAS_DP = 108.0
CONTENT_W_DP = 52.0     # 白色内容宽：对角线约 70dp，完整落在 72dp 圆形遮罩内


def white_content(logo):
    """从 logo 中提取白色前景（柱状图 + 箭头 + 有数），保留抗锯齿 alpha。"""
    a = np.asarray(logo.convert("RGBA")).astype(np.float32) / 255.0
    rgb, al = a[..., :3], a[..., 3]
    mn = rgb.min(axis=2)                       # 纯白 ≈ 1；品牌蓝 R/G 很低
    t = np.clip((mn - 0.62) / (0.92 - 0.62), 0.0, 1.0)
    alpha = (t * t * (3 - 2 * t)) * al         # smoothstep，去蓝边
    out = np.zeros_like(a)
    out[..., :3] = 1.0                         # 纯白
    out[..., 3] = alpha
    return Image.fromarray((out * 255 + 0.5).astype(np.uint8), "RGBA")


def fit_center(src, canvas_px, target_w_px):
    """把 src（按 alpha 有效范围裁切）等比缩放到 target_w_px，居中贴到透明画布。"""
    bbox = src.getchannel("A").point(lambda v: 255 if v > 6 else 0).getbbox()
    crop = src.crop(bbox)
    scale = target_w_px / crop.width
    w, h = max(1, round(crop.width * scale)), max(1, round(crop.height * scale))
    crop = crop.resize((w, h), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (canvas_px, canvas_px), (255, 255, 255, 0))
    canvas.paste(crop, ((canvas_px - w) // 2, (canvas_px - h) // 2), crop)
    return canvas


def main():
    logo = Image.open(LOGO).convert("RGBA")
    content = white_content(logo)
    for d, k in DENS.items():
        px = round(CANVAS_DP * k)
        fg = fit_center(content, px, CONTENT_W_DP * k)
        out = os.path.join(AND, "mipmap-" + d, "ic_launcher_foreground.png")
        fg.save(out, optimize=True)
        print("fg ", d, fg.size, "->", out)

    # 启动页图标：288dp 画布（compat splash 与系统 SplashScreen 都按该尺寸绘制），
    # 中间放完整 logo 圆角底板，占画布约 56%（≈161dp），不裁切、不拉伸。
    pad_canvas = 288
    for d, k in (("xxhdpi", 2.0),):
        px = round(pad_canvas * k)  # 576px @xxhdpi => 288dp
        inner = round(px * 0.56)
        tile = logo.copy()
        bbox = tile.getchannel("A").point(lambda v: 255 if v > 6 else 0).getbbox()
        tile = tile.crop(bbox).resize((inner, inner), Image.Resampling.LANCZOS)
        canvas = Image.new("RGBA", (px, px), (255, 255, 255, 0))
        canvas.paste(tile, ((px - inner) // 2, (px - inner) // 2), tile)
        out = os.path.join(AND, "drawable-" + d, "splash_logo.png")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        canvas.save(out, optimize=True)
        print("splash_logo", d, canvas.size, "->", out)


if __name__ == "__main__":
    main()

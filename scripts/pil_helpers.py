#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Small Pillow + numpy helpers for the 2K cute-wallpaper compositing pipeline.

These are the building blocks used by the 01/02/03 posters: radial light sprites,
soft brushed ellipses/strokes, additive/screen/multiply blends, text sprites and
preview saving. Everything works at full 2560x1440; call them from a build script
that you can re-run deterministically.

    from pil_helpers import *
    base = Image.open("base.png").convert("RGB")
    glow = new_layer(base.size)
    brushed_ellipse(glow, 1280, 720, 420, 300, (255, 220, 180), 60, blur=48)
    base = add_blend(base, glow, 0.8)
    paste_center(base, text_sprite("DREAM POP!", r"C:\\Windows\\Fonts\\georgiai.ttf", 120,
                                    (152, 150, 202, 134)), 1700, 600)
    make_preview(base, "preview.jpg")
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

Image.MAX_IMAGE_PIXELS = None
RGBA = "RGBA"


def new_layer(size):
    return Image.new(RGBA, size, (0, 0, 0, 0))


def paste_center(layer, sprite, cx, cy):
    """Alpha-composite a sprite centered at (cx, cy), safely clipping at canvas edges."""
    W, H = layer.size
    x = int(round(cx - sprite.width / 2.0))
    y = int(round(cy - sprite.height / 2.0))
    sx0, sy0 = max(0, -x), max(0, -y)
    dx0, dy0 = max(0, x), max(0, y)
    sx1 = min(sprite.width, W - x)
    sy1 = min(sprite.height, H - y)
    if sx1 <= sx0 or sy1 <= sy0:
        return
    crop = sprite.crop((sx0, sy0, sx1, sy1))
    layer.alpha_composite(crop, (dx0, dy0))


def radial_sprite(size, color, alpha=255, power=2.0, sx=1.0, sy=1.0):
    """Soft round glow with a smooth falloff. size = square canvas side in pixels."""
    size = int(size)
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    c = (size - 1) / 2.0
    d = np.sqrt(((xx - c) * sx) ** 2 + ((yy - c) * sy) ** 2) / max(1e-3, c)
    v = np.clip(1.0 - d, 0.0, 1.0) ** float(power)
    arr = np.zeros((size, size, 4), np.uint8)
    arr[..., 0], arr[..., 1], arr[..., 2] = color[:3]
    arr[..., 3] = (v * float(alpha)).astype(np.uint8)
    return Image.fromarray(arr, RGBA)


def _rgba_np(im):
    return np.asarray(im.convert(RGBA)).astype(np.float32)


def add_blend(base, layer, strength=1.0):
    """Linear Dodge / Add. RGB += layer.rgb * layer.alpha * strength. Returns RGB image."""
    b = np.asarray(base.convert("RGB")).astype(np.float32)
    l = _rgba_np(layer)
    a = l[..., 3:4] / 255.0 * float(strength)
    out = np.clip(b + l[..., :3] * a, 0, 255)
    return Image.fromarray(out.astype(np.uint8), "RGB")


def screen_blend(base, layer, strength=1.0):
    """Screen with layer alpha (light glows, stars, reflections). Returns RGB image."""
    b = np.asarray(base.convert("RGB")).astype(np.float32) / 255.0
    l = _rgba_np(layer)
    a = l[..., 3:4] / 255.0 * float(strength)
    s = l[..., :3] / 255.0
    out = b + a * (s - b * s)
    return Image.fromarray(np.clip(out * 255.0, 0, 255).astype(np.uint8), "RGB")


def multiply_blend(base, layer, strength=1.0):
    """Multiply a (usually tint-coloured) RGBA layer over base, weighted by strength."""
    b = np.asarray(base.convert("RGB")).astype(np.float32) / 255.0
    l = _rgba_np(layer)
    a = l[..., 3:4] / 255.0 * float(strength)
    m = l[..., :3] / 255.0
    out = b * (1.0 - a + m * a)
    return Image.fromarray(np.clip(out * 255.0, 0, 255).astype(np.uint8), "RGB")


def tint_blend_rgba(base_rgba, layer, strength=1.0, mode="multiply"):
    """Same as multiply/screen/add but keeps base alpha (useful for cut-out sprites)."""
    b = _rgba_np(base_rgba)
    l = _rgba_np(layer)
    a = l[..., 3:4] / 255.0 * float(strength)
    ba = b[..., 3:4] / 255.0
    b_rgb = b[..., :3] / 255.0
    s = l[..., :3] / 255.0
    if mode == "multiply":
        rgb = b_rgb * (1.0 - a + s * a)
    elif mode == "screen":
        rgb = b_rgb + a * (s - b_rgb * s)
    else:  # add
        rgb = np.clip(b_rgb + s * a, 0, 1)
    out = np.concatenate([np.clip(rgb, 0, 1) * 255.0, b[..., 3:4]], axis=2)
    return Image.fromarray(out.astype(np.uint8), RGBA)


def brushed_ellipse(layer, cx, cy, rx, ry, color, alpha, angle=0, blur=16):
    """Soft elliptical glow/highlight dab; angle in degrees (clockwise in screen space)."""
    pad = int(blur * 3 + abs(rx - ry) * 0.2 + 4)
    w = int(rx * 2 + 6 + pad * 2)
    h = int(ry * 2 + 6 + pad * 2)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).ellipse([pad + 3, pad + 3, pad + 3 + rx * 2, pad + 3 + ry * 2],
                                 fill=int(max(0, min(255, alpha))))
    if angle:
        mask = mask.rotate(float(angle), resample=Image.BICUBIC, expand=True)
    if blur > 0:
        mask = mask.filter(ImageFilter.GaussianBlur(float(blur)))
    spr = Image.new(RGBA, mask.size, (0, 0, 0, 0))
    spr.paste(tuple(color[:3]) + (255,), (0, 0), mask)
    paste_center(layer, spr, cx, cy)


def brushed_stroke(layer, points, width, color, alpha, blur=6):
    """Soft highlight stroke through points; round caps + smooth blur."""
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    pad = int(width * 2 + blur * 3 + 4)
    x0, y0 = int(min(xs)) - pad, int(min(ys)) - pad
    x1, y1 = int(max(xs)) + pad, int(max(ys)) + pad
    w, h = max(1, x1 - x0), max(1, y1 - y0)
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    pts = [(x - x0, y - y0) for x, y in points]
    for i in range(len(pts) - 1):
        d.line([pts[i], pts[i + 1]], fill=int(alpha), width=int(width))
    for (x, y) in pts:
        d.ellipse([x - width / 2, y - width / 2, x + width / 2, y + width / 2], fill=int(alpha))
    if blur > 0:
        mask = mask.filter(ImageFilter.GaussianBlur(float(blur)))
    spr = Image.new(RGBA, (w, h), (0, 0, 0, 0))
    spr.paste(tuple(color[:3]) + (255,), (0, 0), mask)
    layer.alpha_composite(spr, (max(0, x0), max(0, y0)))


def text_sprite(text, font_path, size, fill=(255, 255, 255, 255), stroke_width=0,
                stroke_fill=None, line_spacing=0, anchor_center=False):
    """Render text to a transparent RGBA sprite (with optional outline)."""
    font = ImageFont.truetype(font_path, int(size))
    tmp = Image.new(RGBA, (10, 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    bbox = d.multiline_textbbox((0, 0), text, font=font, stroke_width=int(stroke_width),
                                spacing=int(line_spacing), align="center" if anchor_center else "left")
    pad = int(stroke_width) + 4
    w = max(1, bbox[2] - bbox[0] + pad * 2)
    h = max(1, bbox[3] - bbox[1] + pad * 2)
    spr = Image.new(RGBA, (int(w), int(h)), (0, 0, 0, 0))
    d = ImageDraw.Draw(spr)
    d.multiline_text((pad - bbox[0], pad - bbox[1]), text, font=font, fill=fill,
                     stroke_width=int(stroke_width), stroke_fill=stroke_fill or fill,
                     spacing=int(line_spacing), align="center" if anchor_center else "left")
    return spr


def gradient(size, top=(12, 18, 40), bottom=(5, 8, 20)):
    """Vertical linear gradient background."""
    W, H = size
    t = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    a = np.array(top, np.float32)[None, None, :]
    b = np.array(bottom, np.float32)[None, None, :]
    arr = a * (1 - t) + b * t
    arr = np.repeat(arr, W, axis=1)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


def vignette(img, strength=0.35):
    """Darken edges gently; returns RGB."""
    W, H = img.size
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    v = np.clip(1.0 - strength * np.clip(d - 0.35, 0, 1) ** 1.6, 0, 1)
    a = np.asarray(img.convert("RGB")).astype(np.float32) * v[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")


def make_preview(img, path, size=(1600, 900), quality=90):
    """Save a 16:9 JPEG preview (also makes quick visual checks cheap)."""
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    im = img.convert("RGB")
    if size:
        im = im.resize(size, Image.LANCZOS)
    im.save(path, quality=int(quality))
    return path


if __name__ == "__main__":
    # Tiny smoke test: writes helpers_demo.jpg next to this script.
    here = os.path.dirname(os.path.abspath(__file__))
    base = gradient((1280, 720), (28, 32, 74), (7, 10, 26))
    glow = new_layer(base.size)
    brushed_ellipse(glow, 640, 360, 300, 160, (255, 214, 170), 90, blur=42)
    base = add_blend(base, glow, 0.8)
    star = radial_sprite(160, (255, 244, 220), alpha=240, power=2.2)
    base_rgba = base.convert("RGBA")
    paste_center(base_rgba, star, 980, 180)
    base = base_rgba.convert("RGB")
    base = screen_blend(base, glow, 0.35)
    make_preview(base, os.path.join(here, "_helpers_demo.jpg"), size=(640, 360))
    print("wrote _helpers_demo.jpg")

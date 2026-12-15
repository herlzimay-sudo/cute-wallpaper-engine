#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""White-background cutout helper for anime character / prop sheets.

Why this exists
---------------
Wallpaper Engine hero art is usually generated on a plain white background and
then cut out for composition. Naive "remove every white pixel" deletes white
stockings, lace and eye highlights. This script defaults to a *flood* cutout
(only white connected to the image border becomes transparent), which keeps the
subject's white details intact. Enclosed white holes (e.g. the gap between two
calves) are removed deliberately with ``--clear-enclosed-white`` after you have
inspected them with ``--list-white``.

Examples
--------
    python cutout.py raw.png cut.png --preview cut_on_dark.jpg
    python cutout.py raw.png cut.png --mode key --keep-largest
    python cutout.py raw.png cut.png --list-white
    python cutout.py raw.png cut.png --clear-enclosed-white 930,600,1200,780

Only Pillow + numpy are required (no OpenCV / SciPy).
"""
import argparse
import os
from collections import deque

import numpy as np
from PIL import Image, ImageFilter

Image.MAX_IMAGE_PIXELS = None


def whiteness(rgb, min_bright, max_chroma):
    mn = rgb.min(axis=2)
    mx = rgb.max(axis=2)
    return (mn >= min_bright) & ((mx - mn) <= max_chroma)


def component_labels(mask):
    """Return (labels, comps). 8-connected components of a bool array.

    comps is a list of dicts: {id, area, bbox=(x0,y0,x1,y1)}. labels is int32.
    """
    h, w = mask.shape
    labels = np.zeros((h, w), dtype=np.int32)
    comps = []
    cid = 0
    ys, xs = np.nonzero(mask)
    for y0, x0 in zip(ys.tolist(), xs.tolist()):
        if labels[y0, x0] != 0:
            continue
        cid += 1
        q = deque([(y0, x0)])
        labels[y0, x0] = cid
        area = 0
        minx = maxx = x0
        miny = maxy = y0
        while q:
            y, x = q.popleft()
            area += 1
            if x < minx:
                minx = x
            elif x > maxx:
                maxx = x
            if y < miny:
                miny = y
            elif y > maxy:
                maxy = y
            y1, y2 = max(0, y - 1), min(h, y + 2)
            x1, x2 = max(0, x - 1), min(w, x + 2)
            sub = mask[y1:y2, x1:x2]
            sy, sx = np.nonzero(sub)
            for ny, nx in zip((sy + y1).tolist(), (sx + x1).tolist()):
                if labels[ny, nx] == 0:
                    labels[ny, nx] = cid
                    q.append((ny, nx))
        comps.append({"id": cid, "area": area, "bbox": (minx, miny, maxx, maxy)})
    return labels, comps


def flood_mask(white, seeds_from_border=True):
    """White pixels connected (8-conn) to the image border."""
    h, w = white.shape
    seen = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if white[y, x] and not seen[y, x]:
                seen[y, x] = True
                q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if white[y, x] and not seen[y, x]:
                seen[y, x] = True
                q.append((y, x))
    while q:
        y, x = q.popleft()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                ny, nx = y + dy, x + dx
                if 0 <= ny < h and 0 <= nx < w and white[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    q.append((ny, nx))
    return seen


def smooth_alpha(alpha, feather):
    if feather <= 0:
        return alpha
    a = Image.fromarray(alpha, "L").filter(ImageFilter.GaussianBlur(feather))
    x = np.asarray(a).astype(np.float32)
    # Gentle S-curve so soft teeth from the threshold become a clean antialiased edge.
    x = np.clip((x - 18.0) / (238.0 - 18.0), 0, 1) * 255.0
    return x.astype(np.uint8)


def parse_rects(values):
    rects = []
    for v in values or []:
        parts = [int(p) for p in v.replace(" ", "").split(",")]
        if len(parts) != 4:
            raise SystemExit(f"bad rect (want x0,y0,x1,y1): {v}")
        rects.append(tuple(parts))
    return rects


def main():
    ap = argparse.ArgumentParser(description="White-background cutout for anime art (Pillow + numpy).")
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--mode", choices=["flood", "key"], default="flood",
                    help="flood = only border-connected white becomes transparent (default, preserves white inside subject); "
                         "key = every white pixel becomes transparent")
    ap.add_argument("--min-bright", type=int, default=168, help="white if min(R,G,B) >= this (default 168)")
    ap.add_argument("--max-chroma", type=int, default=32, help="white if max-min <= this (default 32)")
    ap.add_argument("--min-area", type=int, default=0, help="drop foreground components smaller than this (always keeps the largest)")
    ap.add_argument("--keep-largest", action="store_true", help="keep only the largest foreground component")
    ap.add_argument("--clear-enclosed-white", action="append", default=[],
                    help="rect x0,y0,x1,y1. Remove whitish components whose FULL bbox lies inside this rect. "
                         "Repeatable. Inspect with --list-white first!")
    ap.add_argument("--hole-min-area", type=int, default=120, help="minimum area for --clear-enclosed-white components")
    ap.add_argument("--list-white", action="store_true", help="print the largest whitish components (area, bbox, center) and continue")
    ap.add_argument("--feather", type=float, default=0.9, help="alpha smoothing radius (0 disables; default 0.9)")
    ap.add_argument("--fringe-clear", action="store_true", default=True,
                    help="remove leftover near-white fringe at removed holes (default on)")
    ap.add_argument("--no-fringe-clear", dest="fringe_clear", action="store_false")
    ap.add_argument("--preview", help="save a dark-background RGB preview for QA")
    args = ap.parse_args()

    im = Image.open(args.src)
    arr = np.asarray(im.convert("RGBA")).copy()
    h, w = arr.shape[:2]
    rgb = arr[..., :3].astype(np.int16)
    white = whiteness(rgb, args.min_bright, args.max_chroma)

    if args.list_white:
        labels, comps = component_labels(white)
        comps.sort(key=lambda c: -c["area"])
        print(f"white components: {len(comps)} (top 12)")
        for c in comps[:12]:
            x0, y0, x1, y1 = c["bbox"]
            print(f"  area={c['area']:7d} bbox=({x0},{y0},{x1},{y1}) center=({(x0+x1)//2},{(y0+y1)//2})")

    if args.mode == "flood":
        bg = flood_mask(white)
    else:
        bg = white.copy()

    alpha = np.where(bg, 0, 255).astype(np.uint8)

    # Optional removal of enclosed white holes (bbox fully inside a supplied rect).
    if args.clear_enclosed_white:
        rects = parse_rects(args.clear_enclosed_white)
        labels, comps = component_labels(white)
        removed = []
        clear_labels = []
        for c in comps:
            x0, y0, x1, y1 = c["bbox"]
            if c["area"] < args.hole_min_area:
                continue
            for (rx0, ry0, rx1, ry1) in rects:
                if x0 >= rx0 and y0 >= ry0 and x1 <= rx1 and y1 <= ry1:
                    clear_labels.append(c["id"])
                    removed.append(c)
                    break
        if not clear_labels:
            print("[warn] --clear-enclosed-white matched nothing. Run --list-white to choose the rect.")
        for c in removed:
            print(f"[hole] clear area={c['area']} bbox={c['bbox']}")
        if clear_labels:
            hole = np.isin(labels, clear_labels)
            arr[hole, 3] = 0
            alpha[hole] = 0
            if args.fringe_clear:
                hm = Image.fromarray((hole * 255).astype(np.uint8), "L").filter(ImageFilter.MaxFilter(5))
                fringe = (np.asarray(hm) > 0) & (rgb.min(axis=2) >= args.min_bright - 36) & \
                         ((rgb.max(axis=2) - rgb.min(axis=2)) <= args.max_chroma + 8)
                arr[fringe, 3] = 0
                alpha[fringe] = 0

    # Foreground component filtering (use current alpha mask).
    fg = alpha > 0
    if args.keep_largest or args.min_area > 0:
        labels, comps = component_labels(fg)
        comps.sort(key=lambda c: -c["area"])
        keep = set()
        if comps:
            if args.keep_largest:
                keep = {comps[0]["id"]}
            else:
                keep = {c["id"] for c in comps if c["area"] >= args.min_area or c["id"] == comps[0]["id"]}
        drop = ~np.isin(labels, list(keep)) & fg
        alpha[drop] = 0
        print(f"[components] kept {len(keep)} of {len(comps)} foreground pieces")

    alpha = smooth_alpha(alpha, args.feather)
    arr[..., 3] = alpha
    out = Image.fromarray(arr, "RGBA")
    os.makedirs(os.path.dirname(os.path.abspath(args.dst)), exist_ok=True)
    out.save(args.dst)
    print(f"saved {args.dst} ({w}x{h}) alpha>0: {(alpha > 0).mean() * 100:.1f}%")

    if args.preview:
        bg_im = Image.new("RGBA", out.size, (16, 19, 36, 255))
        bg_im.alpha_composite(out)
        bg_im.convert("RGB").save(args.preview, quality=92)
        print(f"preview {args.preview}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tiny Win32 UI driver (Windows only) for the native Wallpaper Engine publish flow.

It is deliberately dumb: fixed screen coordinates, real mouse/keyboard events and
full-screen screenshots. That is exactly what the WE desktop editor needs. Always
take a screenshot after each few actions, because WE has two windows both titled
"Wallpaper UI" (library and editor) and layout coordinates move with DPI/window size.

Requires only Python stdlib + PowerShell (for clipboard & screenshot).

Quick CLI
---------
    python ui.py wins "Wallpaper"            # list visible windows + rects
    python ui.py focus "Wallpaper UI"        # focus first matching window
    python ui.py rect                        # foreground window title/rect
    python ui.py click 852 247              # absolute screen px, left click
    python ui.py key 0x0D                    # Enter
    python ui.py hotkey 0x11 0x56            # Ctrl+V
    python ui.py pastefile desc.txt          # set clipboard from UTF-8 file + Ctrl+V
    python ui.py clipget                     # print clipboard
    python ui.py shot "E:\\work\\shot.png"   # full-screen PNG

As a module
-----------
    import ui
    hwnd, title, rect = ui.find_windows("Wallpaper UI")[0]
    ui.focus_window(hwnd)
    ui.click(123, 456)
    ui.screenshot(r"E:\\work\\shot.png")
"""
import ctypes
import os
import subprocess
import sys
import tempfile
import time
from ctypes import wintypes

if os.name != "nt":
    raise SystemExit("ui.py uses Win32 APIs and only works on Windows")

u = ctypes.windll.user32
VK_CTRL, VK_SHIFT, VK_ALT, VK_ENTER, VK_TAB, VK_ESC, VK_BACK, VK_DELETE = (
    0x11, 0x10, 0x12, 0x0D, 0x09, 0x1B, 0x08, 0x2E)
VK_F5, VK_HOME, VK_END = 0x74, 0x24, 0x23
VK_A, VK_V = 0x41, 0x56


# --------------------------------------------------------------------------- windows
def list_windows():
    """All visible top-level windows: [(hwnd, title, (l,t,r,b)), ...]."""
    out = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
    def _cb(hwnd, _l):
        if u.IsWindowVisible(hwnd):
            n = u.GetWindowTextLengthW(hwnd)
            if n > 0:
                buf = ctypes.create_unicode_buffer(n + 1)
                u.GetWindowTextW(hwnd, buf, n + 1)
                r = wintypes.RECT()
                u.GetWindowRect(hwnd, ctypes.byref(r))
                out.append((hwnd, buf.value, (r.left, r.top, r.right, r.bottom)))
        return True

    u.EnumWindows(_cb, 0)
    return out


def find_windows(title_substr, exact=False):
    q = title_substr.lower()
    res = []
    for hwnd, title, rect in list_windows():
        t = title.lower()
        if (t == q) if exact else (q in t):
            res.append((hwnd, title, rect))
    return res


def find_window(title_substr, exact=False):
    hits = find_windows(title_substr, exact)
    return hits[0] if hits else None


def focus_window(hwnd_or_title):
    """Best-effort foreground activation. Returns (hwnd, title, rect)."""
    if isinstance(hwnd_or_title, str):
        hit = find_window(hwnd_or_title)
        if not hit:
            raise SystemExit(f"no visible window matching {hwnd_or_title!r}")
        hwnd = hit[0]
    else:
        hwnd = int(hwnd_or_title)
    # Alt tap works around the foreground-lock rule on many systems.
    u.keybd_event(VK_ALT, 0, 0, 0)
    u.keybd_event(VK_ALT, 0, 2, 0)
    u.ShowWindow(hwnd, 9)  # SW_RESTORE
    time.sleep(0.25)
    u.SetForegroundWindow(hwnd)
    time.sleep(0.5)
    return foreground()


def foreground():
    hwnd = u.GetForegroundWindow()
    n = u.GetWindowTextLengthW(hwnd)
    buf = ctypes.create_unicode_buffer(n + 1)
    u.GetWindowTextW(hwnd, buf, n + 1)
    r = wintypes.RECT()
    u.GetWindowRect(hwnd, ctypes.byref(r))
    return hwnd, buf.value, (r.left, r.top, r.right, r.bottom)


# --------------------------------------------------------------------------- mouse / keys
def move(x, y):
    u.SetCursorPos(int(x), int(y))
    time.sleep(0.06)


def click(x, y, n=1, button="left"):
    move(x, y)
    down, up = (2, 4) if button == "left" else (8, 16)
    for _ in range(n):
        u.mouse_event(down, 0, 0, 0, 0)
        time.sleep(0.05)
        u.mouse_event(up, 0, 0, 0, 0)
        time.sleep(0.14)


def drag(x1, y1, x2, y2, steps=20):
    move(x1, y1)
    u.mouse_event(2, 0, 0, 0, 0)
    for i in range(1, steps + 1):
        move(x1 + (x2 - x1) * i / steps, y1 + (y2 - y1) * i / steps)
        time.sleep(0.01)
    u.mouse_event(4, 0, 0, 0, 0)


def key(vk, times=1, delay=0.05):
    for _ in range(times):
        u.keybd_event(vk, 0, 0, 0)
        time.sleep(0.03)
        u.keybd_event(vk, 0, 2, 0)
        time.sleep(delay)


def hotkey(*vks):
    for vk in vks:
        u.keybd_event(vk, 0, 0, 0)
        time.sleep(0.03)
    for vk in reversed(vks):
        u.keybd_event(vk, 0, 2, 0)
        time.sleep(0.03)


# --------------------------------------------------------------------------- clipboard / screenshots
def _ps(cmd):
    return subprocess.run(["powershell.exe", "-NoProfile", "-Command", cmd],
                          check=True, capture_output=True)


def set_clipboard(text):
    """Set Unicode clipboard using a UTF-8 temp file (no quote/here-string escaping issues)."""
    fd, path = tempfile.mkstemp(suffix=".txt")
    os.close(fd)
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        p = path.replace("'", "''")
        _ps("Set-Clipboard -Value ([System.IO.File]::ReadAllText('" + p + "', "
            "[System.Text.Encoding]::UTF8))")
        time.sleep(0.2)
    finally:
        try:
            os.remove(path)
        except OSError:
            pass


def get_clipboard():
    r = _ps("[Console]::OutputEncoding=[System.Text.Encoding]::UTF8; Get-Clipboard -Raw")
    try:
        return r.stdout.decode("utf-8")
    except UnicodeDecodeError:
        return r.stdout.decode("mbcs", errors="replace")


def paste_text(text):
    set_clipboard(text)
    hotkey(VK_CTRL, VK_V)


def paste_file(path):
    with open(path, "r", encoding="utf-8") as f:
        paste_text(f.read())


def screenshot(path):
    """Full-screen PNG screenshot (Windows path with backslashes)."""
    path = os.path.abspath(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    cmd = ("Add-Type -AssemblyName System.Windows.Forms,System.Drawing; "
           "$b=[System.Windows.Forms.Screen]::PrimaryScreen.Bounds; "
           "$bmp=New-Object System.Drawing.Bitmap $b.Width,$b.Height; "
           "$g=[System.Drawing.Graphics]::FromImage($bmp); "
           "$g.CopyFromScreen($b.Location,[System.Drawing.Point]::Empty,$b.Size); "
           f"$bmp.Save('{path}');")
    _ps(cmd)


# --------------------------------------------------------------------------- CLI
def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return
    cmd = argv[1]
    if cmd == "click":
        click(int(argv[2]), int(argv[3]), int(argv[4]) if len(argv) > 4 else 1)
    elif cmd == "move":
        move(int(argv[2]), int(argv[3]))
    elif cmd == "drag":
        drag(*[int(a) for a in argv[2:6]])
    elif cmd == "key":
        key(int(argv[2], 0), int(argv[3]) if len(argv) > 3 else 1)
    elif cmd == "hotkey":
        hotkey(*[int(a, 0) for a in argv[2:]])
    elif cmd == "paste":
        paste_text(argv[2])
    elif cmd == "pastefile":
        paste_file(argv[2])
    elif cmd == "clipget":
        print(get_clipboard())
    elif cmd == "shot":
        screenshot(argv[2])
    elif cmd == "wins":
        q = argv[2] if len(argv) > 2 else ""
        for hwnd, title, rect in list_windows():
            if q.lower() in title.lower():
                print(hwnd, repr(title), rect)
    elif cmd == "focus":
        target = argv[2]
        if target.isdigit():
            print(focus_window(int(target)))
        else:
            print(focus_window(target))
    elif cmd == "rect":
        print(foreground())
    else:
        raise SystemExit(f"unknown command: {cmd}")


if __name__ == "__main__":
    main(sys.argv)

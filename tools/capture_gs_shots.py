#!/usr/bin/env python3
"""Automated mGBA screenshot capture tool for Golden Sun (GBA) visual QA.

Launches the patched ROM in mGBA, drives through Title -> Menu -> New Game ->
Name Entry -> Opening Cutscene & Dialogue, and saves PNG screenshots to out_dir.

Usage:
  python tools/capture_gs_shots.py build/patch_check.gba build/shots
"""

from __future__ import annotations

import ctypes
import glob
import os
import pathlib
import subprocess
import sys
import time

user32 = ctypes.windll.user32
WM_KEYDOWN = 0x0100
WM_KEYUP = 0x0101
VK_F12 = 0x7B
VK_RETURN = 0x0D
VK_KEY_A = 0x58  # 'X' default mGBA A button
VK_KEY_B = 0x5A  # 'Z' default mGBA B button
VK_KEY_J = 0x4A  # 'J' custom mGBA A button (fallback)
VK_KEY_K = 0x4B  # 'K' custom mGBA B button (fallback)


def find_mgba_hwnd(pid: int) -> int | None:
    hwnds: list[int] = []
    WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

    def cb(h, _):
        if user32.IsWindowVisible(h):
            p = ctypes.c_ulong()
            user32.GetWindowThreadProcessId(h, ctypes.byref(p))
            if p.value == pid:
                buf = ctypes.create_unicode_buffer(256)
                user32.GetWindowTextW(h, buf, 256)
                if "mGBA" in buf.value:
                    hwnds.append(h)
        return True

    user32.EnumWindows(WNDENUMPROC(cb), 0)
    return hwnds[0] if hwnds else None


def tap(hwnd: int, vk: int, hold: float = 0.12, wait: float = 0.6) -> None:
    user32.PostMessageW(hwnd, WM_KEYDOWN, vk, 0)
    time.sleep(hold)
    user32.PostMessageW(hwnd, WM_KEYUP, vk, 0)
    time.sleep(wait)


def tap_a(hwnd: int, wait: float = 0.8) -> None:
    tap(hwnd, VK_KEY_A, 0.10, 0.15)
    tap(hwnd, VK_KEY_J, 0.10, wait)


def snap(hwnd: int, out_dir: pathlib.Path, label: str) -> pathlib.Path | None:
    before = set(out_dir.glob("*.png"))
    tap(hwnd, VK_F12, 0.10, 0.6)
    after = set(out_dir.glob("*.png")) - before
    if after:
        newest = max(after, key=lambda p: p.stat().st_mtime)
        target = out_dir / f"{label}.png"
        if target.exists():
            target.unlink()
        newest.rename(target)
        print(f"Captured {target.name}")
        return target
    print(f"Warning: no screenshot produced for {label}")
    return None


def main() -> int:
    if len(sys.argv) < 3:
        print("Usage: python tools/capture_gs_shots.py <rom_path> <out_dir>", file=sys.stderr)
        return 1

    rom = str(pathlib.Path(sys.argv[1]).resolve())
    out_dir = pathlib.Path(sys.argv[2]).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in glob.glob(str(out_dir / "*.png")):
        os.remove(old)

    mgba = os.environ.get("MGBA_EXE", r"C:\Program Files\mGBA\mGBA.exe")
    if not os.path.isfile(mgba):
        print(f"mGBA not found at {mgba}. Set MGBA_EXE env var.", file=sys.stderr)
        return 1

    out_fwd = str(out_dir).replace("\\", "/")
    proc = subprocess.Popen([mgba, "-2", "-C", f"screenshotPath={out_fwd}", rom])
    try:
        hwnd = None
        for _ in range(40):
            hwnd = find_mgba_hwnd(proc.pid)
            if hwnd:
                break
            time.sleep(0.25)
        if not hwnd:
            print("Failed to find mGBA window", file=sys.stderr)
            return 1

        # Wait for boot + Camelot / Nintendo logos -> Title screen
        time.sleep(6.5)
        tap(hwnd, VK_RETURN, 0.12, 1.5)
        snap(hwnd, out_dir, "01_title")

        # Press Start -> File Select / Main Menu
        tap(hwnd, VK_RETURN, 0.12, 1.8)
        snap(hwnd, out_dir, "02_file_select")

        # Enter New Game -> Name Entry
        tap_a(hwnd, 1.8)
        tap_a(hwnd, 1.8)
        snap(hwnd, out_dir, "03_name_entry")

        # Confirm default name (Start -> A) -> Opening sequence
        tap(hwnd, VK_RETURN, 0.12, 1.0)
        tap_a(hwnd, 2.5)
        time.sleep(3.5)
        snap(hwnd, out_dir, "04_opening_1")

        # Advance into opening dialogue
        for i in range(6):
            tap_a(hwnd, 1.4)
        snap(hwnd, out_dir, "05_dialogue_1")

        for i in range(6):
            tap_a(hwnd, 1.4)
        snap(hwnd, out_dir, "06_dialogue_2")

        for i in range(8):
            tap_a(hwnd, 1.3)
        snap(hwnd, out_dir, "07_dialogue_3")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            proc.kill()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

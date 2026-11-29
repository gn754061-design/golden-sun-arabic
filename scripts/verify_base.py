#!/usr/bin/env python3
"""Verify a project base ROM against its pinned SHA1 before any build.

Resolution order (highest priority first):
  1. --rom / --sha1
  2. GBA_BASE_ROM / GBA_BASE_SHA1
  3. gba-localization.json at the project root:
     {"base_rom": "roms/base/game.gba", "base_sha1": "<40-hex>"}
  4. exactly one *.gba under roms/base/ (path only; the SHA1 must still be pinned)
"""

import argparse
import hashlib
import json
import os
import pathlib
import re
import sys

CONFIG_NAME = "gba-localization.json"
ROM_DIR = pathlib.Path("roms/base")
CHUNK = 1 << 20
SHA1_RE = re.compile(r"^[0-9a-fA-F]{40}$")


def sha1_of(path: pathlib.Path) -> str:
    h = hashlib.sha1()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(CHUNK), b""):
            h.update(block)
    return h.hexdigest()


def load_project_config(root: pathlib.Path):
    path = root / CONFIG_NAME
    if not path.is_file():
        return None, None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"INVALID {path}: {exc}", file=sys.stderr)
        return None, None
    return data.get("base_rom"), data.get("base_sha1")


def discover_single_rom(root: pathlib.Path):
    directory = root / ROM_DIR
    if not directory.is_dir():
        return None
    roms = sorted(directory.glob("*.gba"))
    return str(roms[0].relative_to(root)) if len(roms) == 1 else None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--rom", help="base ROM path (overrides project config)")
    ap.add_argument("--sha1", help="expected SHA1 (overrides project config)")
    ap.add_argument("--root", default=".", help="project root (default: current directory)")
    args = ap.parse_args()

    root = pathlib.Path(args.root).resolve()
    cfg_rom, cfg_sha = load_project_config(root)

    rom_value = args.rom or os.environ.get("GBA_BASE_ROM") or cfg_rom or discover_single_rom(root)
    sha_value = args.sha1 or os.environ.get("GBA_BASE_SHA1") or cfg_sha

    if not rom_value:
        print("NO BASE ROM RESOLVED.", file=sys.stderr)
        print(f"Pass --rom, set GBA_BASE_ROM, add {CONFIG_NAME}, "
              f"or place exactly one .gba in {ROM_DIR}/.", file=sys.stderr)
        return 1

    if not sha_value:
        print("NO SHA1 PINNED.", file=sys.stderr)
        print(f"Pass --sha1, set GBA_BASE_SHA1, or add base_sha1 to {CONFIG_NAME}.", file=sys.stderr)
        return 1

    if not SHA1_RE.match(sha_value):
        print(f"INVALID SHA1: {sha_value!r} (expected 40 hex chars)", file=sys.stderr)
        return 1

    path = pathlib.Path(rom_value)
    if not path.is_absolute():
        path = (root / path).resolve()

    if not path.is_file():
        print(f"MISSING: {path}", file=sys.stderr)
        return 1

    digest = sha1_of(path)
    if digest.lower() != sha_value.lower():
        print(f"MISMATCH: {path}", file=sys.stderr)
        print(f"  expected {sha_value.lower()}", file=sys.stderr)
        print(f"  actual   {digest}", file=sys.stderr)
        return 2

    print(f"OK {path} sha1={digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

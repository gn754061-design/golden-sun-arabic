#!/usr/bin/env python3
"""Reshape and bidi-order Arabic game text while protecting control codes.

Reads a UTF-8 text or TSV file, processes each tab-separated field
independently, and writes UTF-8 output with no newline translation.
"""

import argparse
import pathlib
import re
import sys

TAG_PATTERN = re.compile(
    r"(\[0x[0-9a-fA-F]{2}\]|\[[A-Za-z0-9_]+\]|\{[^}]+\}|<[^>]+>|\\r\\n|\\n|\\r|\n|\r)"
)


def prepare_arabic_for_game(text: str, reshape, get_display) -> str:
    out = []
    for token in TAG_PATTERN.split(text):
        if not token:
            continue
        if TAG_PATTERN.fullmatch(token):
            out.append(token)
        else:
            out.append(get_display(reshape(token)))
    return "".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--in", dest="src", required=True)
    ap.add_argument("--out", dest="dst", required=True)
    ap.add_argument(
        "--field",
        type=int,
        default=None,
        help="0-based TSV field to process (default: every field)",
    )
    args = ap.parse_args()

    try:
        import arabic_reshaper
        from bidi.algorithm import get_display
    except ImportError as exc:
        print(f"missing dependency: {exc.name} (pip install arabic-reshaper python-bidi)", file=sys.stderr)
        return 3

    src = pathlib.Path(args.src)
    dst = pathlib.Path(args.dst)
    if not src.is_file():
        print(f"MISSING: {src}", file=sys.stderr)
        return 1

    out_lines = []
    for raw in src.read_text(encoding="utf-8").splitlines():
        fields = raw.split("\t")
        picked = range(len(fields)) if args.field is None else [args.field]
        for idx in picked:
            if 0 <= idx < len(fields):
                fields[idx] = prepare_arabic_for_game(fields[idx], arabic_reshaper.reshape, get_display)
        out_lines.append("\t".join(fields))

    text = "\n".join(out_lines) + ("\n" if out_lines else "")
    if "\ufffd" in text:
        print("REFUSING: replacement character U+FFFD in output", file=sys.stderr)
        return 4

    dst.parent.mkdir(parents=True, exist_ok=True)
    with dst.open("w", encoding="utf-8", newline="") as fh:
        fh.write(text)

    verify = dst.read_bytes().decode("utf-8")
    if "\ufffd" in verify:
        print("REFUSING: output is not valid UTF-8 text", file=sys.stderr)
        return 4

    print(f"OK {dst} lines={len(out_lines)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Standard BPS1 (Beat Patch System v1) creator, applier, and verifier.

Produces compact, spec-compliant BPS1 patches compatible with Floating IPS (FLIPS),
Rom Patcher JS, and beat. Properly compresses trailing 0x00 or 0xFF ROM expansion
padding using BPS TargetCopy RLE.

Usage:
  python tools/bps_tool.py create --base <clean.gba> --target <patched.gba> --out patch/golden_sun_ar.bps [--meta "..."]
  python tools/bps_tool.py apply  --base <clean.gba> --patch patch/golden_sun_ar.bps --out build/patch_check.gba
  python tools/bps_tool.py info   --patch patch/golden_sun_ar.bps
"""

from __future__ import annotations

import argparse
import hashlib
import pathlib
import struct
import sys
import zlib


def write_vli(val: int) -> bytes:
    out = bytearray()
    while True:
        x = val & 0x7F
        val >>= 7
        if val == 0:
            out.append(0x80 | x)
            break
        out.append(x)
        val -= 1
    return bytes(out)


def read_vli(stream: bytes, pos: int) -> tuple[int, int]:
    data = 0
    shift = 1
    while True:
        b = stream[pos]
        pos += 1
        data += (b & 0x7F) * shift
        if b & 0x80:
            break
        shift <<= 7
        data += shift
    return data, pos


def create_bps(source: bytes, target: bytes, metadata: bytes = b"") -> bytes:
    src_len = len(source)
    tgt_len = len(target)

    patch = bytearray(b"BPS1")
    patch.extend(write_vli(src_len))
    patch.extend(write_vli(tgt_len))
    patch.extend(write_vli(len(metadata)))
    if metadata:
        patch.extend(metadata)

    out_off = 0
    tgt_off = 0
    common_len = min(src_len, tgt_len)

    # Emit SourceRead / TargetRead runs across overlapping ROM range
    while out_off < common_len:
        if source[out_off] == target[out_off]:
            start = out_off
            while out_off < common_len and source[out_off] == target[out_off]:
                out_off += 1
            length = out_off - start
            patch.extend(write_vli(((length - 1) << 2) | 0))  # SourceRead
        else:
            start = out_off
            while out_off < common_len and source[out_off] != target[out_off]:
                out_off += 1
            length = out_off - start
            patch.extend(write_vli(((length - 1) << 2) | 1))  # TargetRead
            patch.extend(target[start:out_off])

    # Handle expanded ROM area with trailing uniform-byte RLE (handles both 0x00 and 0xFF)
    if out_off < tgt_len:
        pad_byte = target[-1]
        last_non_pad = tgt_len - 1
        while last_non_pad >= out_off and target[last_non_pad] == pad_byte:
            last_non_pad -= 1

        if last_non_pad >= out_off:
            data_len = (last_non_pad + 1) - out_off
            patch.extend(write_vli(((data_len - 1) << 2) | 1))  # TargetRead
            patch.extend(target[out_off : last_non_pad + 1])
            out_off = last_non_pad + 1

        if out_off < tgt_len:
            # Emit one pad byte, then RLE-repeat via TargetCopy
            patch.extend(write_vli(((1 - 1) << 2) | 1))  # TargetRead len=1
            patch.append(pad_byte)
            pad_pos = out_off
            out_off += 1

            remaining = tgt_len - out_off
            if remaining > 0:
                rel = pad_pos - tgt_off
                enc_rel = ((-rel) << 1) | 1 if rel < 0 else (rel << 1)
                patch.extend(write_vli(((remaining - 1) << 2) | 3))  # TargetCopy
                patch.extend(write_vli(enc_rel))
                tgt_off = pad_pos + remaining
                out_off += remaining

    src_crc = zlib.crc32(source) & 0xFFFFFFFF
    tgt_crc = zlib.crc32(target) & 0xFFFFFFFF
    patch.extend(struct.pack("<II", src_crc, tgt_crc))
    patch_crc = zlib.crc32(patch) & 0xFFFFFFFF
    patch.extend(struct.pack("<I", patch_crc))
    return bytes(patch)


def apply_bps(source: bytes, patch: bytes) -> bytes:
    if len(patch) < 16 or patch[:4] != b"BPS1":
        raise ValueError("Invalid BPS1 header")

    pos = 4
    src_len, pos = read_vli(patch, pos)
    tgt_len, pos = read_vli(patch, pos)
    meta_len, pos = read_vli(patch, pos)
    pos += meta_len

    if len(source) != src_len:
        raise ValueError(f"Source size mismatch: expected {src_len:,}, got {len(source):,}")

    output = bytearray(tgt_len)
    out_off = 0
    src_off = 0
    tgt_off = 0
    data_end = len(patch) - 12

    while pos < data_end:
        val, pos = read_vli(patch, pos)
        action = val & 3
        length = (val >> 2) + 1
        if action == 0:  # SourceRead
            output[out_off : out_off + length] = source[out_off : out_off + length]
            out_off += length
        elif action == 1:  # TargetRead
            output[out_off : out_off + length] = patch[pos : pos + length]
            pos += length
            out_off += length
        elif action == 2:  # SourceCopy
            off_val, pos = read_vli(patch, pos)
            rel = (off_val >> 1) * (-1 if (off_val & 1) else 1)
            src_off += rel
            for _ in range(length):
                output[out_off] = source[src_off]
                out_off += 1
                src_off += 1
        elif action == 3:  # TargetCopy
            off_val, pos = read_vli(patch, pos)
            rel = (off_val >> 1) * (-1 if (off_val & 1) else 1)
            tgt_off += rel
            for _ in range(length):
                output[out_off] = output[tgt_off]
                out_off += 1
                tgt_off += 1

    src_crc, tgt_crc, patch_crc = struct.unpack("<III", patch[-12:])
    if (zlib.crc32(source) & 0xFFFFFFFF) != src_crc:
        raise ValueError("Source CRC32 mismatch")
    if (zlib.crc32(output) & 0xFFFFFFFF) != tgt_crc:
        raise ValueError("Target CRC32 mismatch")
    if (zlib.crc32(patch[:-4]) & 0xFFFFFFFF) != patch_crc:
        raise ValueError("Patch CRC32 mismatch")

    return bytes(output)


def cmd_create(args: argparse.Namespace) -> int:
    src = pathlib.Path(args.base).read_bytes()
    tgt = pathlib.Path(args.target).read_bytes()
    patch = create_bps(src, tgt, args.meta.encode("utf-8"))

    # Round-trip verify before writing
    rebuilt = apply_bps(src, patch)
    if rebuilt != tgt:
        print("ERROR: BPS round-trip mismatch!", file=sys.stderr)
        return 1

    out_path = pathlib.Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(patch)

    print(f"OK created {out_path} ({len(patch):,} bytes)")
    print(f"  base   SHA256={hashlib.sha256(src).hexdigest()} CRC32={zlib.crc32(src)&0xFFFFFFFF:08X}")
    print(f"  target SHA256={hashlib.sha256(tgt).hexdigest()} CRC32={zlib.crc32(tgt)&0xFFFFFFFF:08X}")
    print(f"  patch  SHA256={hashlib.sha256(patch).hexdigest()} CRC32={zlib.crc32(patch)&0xFFFFFFFF:08X}")
    return 0


def cmd_apply(args: argparse.Namespace) -> int:
    src = pathlib.Path(args.base).read_bytes()
    patch = pathlib.Path(args.patch).read_bytes()
    rebuilt = apply_bps(src, patch)

    out_path = pathlib.Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(rebuilt)
    print(f"OK applied -> {out_path} ({len(rebuilt):,} bytes)")
    print(f"  target SHA256={hashlib.sha256(rebuilt).hexdigest()} SHA1={hashlib.sha1(rebuilt).hexdigest()} CRC32={zlib.crc32(rebuilt)&0xFFFFFFFF:08X}")
    return 0


def cmd_info(args: argparse.Namespace) -> int:
    patch = pathlib.Path(args.patch).read_bytes()
    if patch[:4] != b"BPS1":
        print("Invalid BPS1 file", file=sys.stderr)
        return 1
    pos = 4
    src_len, pos = read_vli(patch, pos)
    tgt_len, pos = read_vli(patch, pos)
    meta_len, pos = read_vli(patch, pos)
    meta = patch[pos : pos + meta_len].decode("utf-8", errors="replace")
    src_crc, tgt_crc, patch_crc = struct.unpack("<III", patch[-12:])
    valid = (zlib.crc32(patch[:-4]) & 0xFFFFFFFF) == patch_crc
    print(f"File:        {args.patch} ({len(patch):,} bytes)")
    print(f"Source Size: {src_len:,} bytes | CRC32: {src_crc:08X}")
    print(f"Target Size: {tgt_len:,} bytes | CRC32: {tgt_crc:08X}")
    print(f"Patch CRC32: {patch_crc:08X} (valid={valid})")
    print(f"Metadata:    {meta}")
    return 0 if valid else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_c = sub.add_parser("create", help="Create and round-trip verify a BPS1 patch")
    p_c.add_argument("--base", required=True)
    p_c.add_argument("--target", required=True)
    p_c.add_argument("--out", required=True)
    p_c.add_argument("--meta", default="Golden Sun (USA, Europe) - Arabic Localization v1.0.0")
    p_c.set_defaults(func=cmd_create)

    p_a = sub.add_parser("apply", help="Apply a BPS1 patch and verify CRCs")
    p_a.add_argument("--base", required=True)
    p_a.add_argument("--patch", required=True)
    p_a.add_argument("--out", required=True)
    p_a.set_defaults(func=cmd_apply)

    p_i = sub.add_parser("info", help="Inspect BPS1 patch header and checksums")
    p_i.add_argument("--patch", required=True)
    p_i.set_defaults(func=cmd_info)

    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())

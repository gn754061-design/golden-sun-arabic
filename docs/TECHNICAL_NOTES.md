# Technical Notes — Golden Sun (GBA, `AGSE`) Arabic Localization

توثيق تقني لمسار تعريب لعبة **Golden Sun (USA, Europe)** على جهاز **Game Boy Advance** وفق معيار بوابات التحقق (`G0–G5`).

---

## 1. Base ROM Specification (Gate G0)

| Property | Value |
|---|---|
| Title | `Golden Sun (USA, Europe)` |
| Internal Header Title | `Golden_Sun_A` |
| Game Code | `AGSE` |
| Size | `8,388,608` bytes (8 MB) |
| CRC-32 | `E1FB68E8` |
| SHA-1 | `5c4695205413df7db52b9a184815a07783999971` |
| SHA-256 | `c14f1151897e8d73f25ffdd67e21eebb6dc57973ff2458872ee89fa9060aaca1` |

Verify before any build:
```bash
python scripts/verify_base.py --rom "roms/base/Golden Sun (USA, Europe).gba"
```

---

## 2. Verified ROM Architecture & Offsets

| Component | File Offset | Notes |
|---|---|---|
| Dialogue Font | `0x031E24` | 32 bytes/glyph (16 rows × 16-bit), effective 14×14 (`rows 4–14`). Row 0 holds engine width metadata — must remain clean. |
| UI / Game Font Offset | `0x032224` | Same font table shifted by `+0x20` glyphs |
| Small UI Font Candidate | `0x320FB0` | Compact 8×8 UI glyphs (menus / Yes-No prompts) |
| VWF Width Table | `0x0370D4` | 224 entries covering codepoints `0x20..0xFF` |
| Huffman Tree Pointers | `0x03842C` | Binary Huffman trees used for script compression |
| Text Block Table | `0x0736B8` | 42 compressed text blocks (`10,722` total strings) |
| Renderer Bound Instruction | `0x0155F0` | ARM patch `E35C006F` → `E35C00DF` to unlock extended Arabic codepoint range |
| Expanded Data Region | `0x800000+` | ROM expanded from 8 MB → 32 MB (`0x2000000`, `0xFF`-padded) for relocated Arabic text blocks |

---

## 3. Text Encoding, Control Codes & Arabic Shaping

- **Total Strings:** `10,722` (`10,701` localized Arabic + `21` technical/engine strings preserved intact).
- **Reserved Engine Prefixes:** `0xDE` and `0xDF` are reserved by the Golden Sun text engine as 2-byte escape prefixes; Arabic Taa Marbuta (`ة`) is mapped to safe non-reserved slots (`0x60` isolated, `0x7E` final).
- **Arabic Punctuation:** `{FE}` = `،` (Arabic comma), `{FF}` = `؟` (Arabic question mark).
- **Protected Control Codes:**
  - Structural: `{01}` (new box/page), `{02}` (end of string), `{03}` (line break), `{07}` (separator), `{1E}` (wait for input).
  - Parameterized 2-byte commands: `{08}`, `{09}`, `{0A}`, `{11}`, `{12}`, `{13}`, `{14}`, `{1A}`, `{1D}`, `{1E}` (e.g., `{11}{01}` party leader, `{12}{01}` character name, `{14}{01}` item name).
  - Shaping & BiDi visual reordering are applied strictly *around* control codes, never inside them.

---

## 4. Verification Gates Summary (`G0–G5`)

| Gate | Requirement | Status | Evidence |
|---|---|---|---|
| **G0** | Base ROM SHA-1 pinned & verified | ✅ Verified | `scripts/verify_base.py` → exit 0 (`5c4695205413df7db52b9a184815a07783999971`) |
| **G1** | Script Huffman unpack/pack round-trip | ✅ Verified | `10,722 / 10,722` strings verified with 0 control-code mismatches |
| **G2** | Arabic Rooyin pixel font + VWF + RTL | ✅ Verified | Connected contextual glyphs & proper RTL rendering confirmed in mGBA |
| **G3** | Consistent Arabic Glossary | ✅ Verified | Standardized names & terms documented in `docs/GLOSSARY.md` |
| **G4** | Expanded 32 MB injection & boot stability | ✅ Verified | Clean boot, title, file select, name entry, and opening dialogue verified in mGBA |
| **G5** | Clean-ROM BPS1 patch bit-exact verification | ✅ Verified | `patch/golden_sun_ar.bps` (`225,328` bytes) applied to clean base ROM reproduces exact target SHA-256 `851d817a6a1e68d15727b43ced55f6fecf518fc506aa06417e6d944e3738049c` |

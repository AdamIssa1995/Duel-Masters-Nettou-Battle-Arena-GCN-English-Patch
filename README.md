# Duel Masters: Nettou! Battle Arena (GameCube) — English Patch v0.9

A full English patch of the Japan-exclusive GameCube title *Duel Masters: Nettou! Battle Arena*. Everything should be translated: menus, cards, battles and dialogue.
Original game: Takara, 2003, game ID `GDUJA7`. This is an unofficial fan translation.

- Everything players can see is translated: menus, story dialogue, the tutorial, all 306
  cards (names, rules text, flavour text), battle messages and the graphics with Japanese
  baked in (title logo, buttons, screen titles, card faces, name banners).
- English text uses a **variable-width font**, made by patching the game's text routines
  (the console's system font already has proportional ASCII widths).
- Runtime fixes that English text needed: larger per-screen text-object and font-string
  pools, a failsafe in `fntcgInit`, and a lock fix so the Enter Name letter grid lines up.

## Applying the patch

Download [`release/dm_nettou_en.xdelta`](release/dm_nettou_en.xdelta) (also on the Releases page) and apply it with any xdelta patcher
(Delta Patcher, xdelta UI, or `xdelta3`) to a clean dump of the Japanese disc:

| | |
|---|---|
| File | `Duel Masters - Nettou! Battle Arena (Japan).iso` |
| Size | 1,459,978,240 bytes |
| MD5 | `A90D05D08E14A4C8FBDD7DD2A9866177` |

```
xdelta3 -d -s "Duel Masters - Nettou! Battle Arena (Japan).iso" dm_nettou_en.xdelta "Duel Masters (English).iso"
```

See [docs/PATCH_README.txt](docs/PATCH_README.txt) for the full player notes.

## Building from source

Requirements: Python 3.10+ with `numpy`, `Pillow` and `opencv-python`; `llvm-mc` (LLVM 18, used by `tools/asm.py`
to assemble the PowerPC code patches); `xdelta3` (optional, for checking). The Inter font is used for redrawn
graphics (`/usr/share/fonts/opentype/inter/`, as packaged by Debian/Ubuntu `fonts-inter`).

1. Extract the disc with Dolphin (right-click the game > Properties > Filesystem > Extract Entire Disc).
2. Point the tools at it (or place files under `game/`):
   ```
   export DM_EXTRACTED="/path/to/extracted"          # contains sys/ and files/
   export DM_FONT="/path/to/Dolphin/Sys/GC/font_japanese.bin"
   ```
3. Build the code and text files:
   ```
   python3 tools/build.py translation/script_en.json out
   ```
   This writes `out/sys/main.dol`, `out/files/menu.rel` and `out/files/battle.rel`.
4. Build the graphics archive (takes a few minutes):
   ```
   python3 tools/gfx_build.py translation/src/gfx.py "$DM_EXTRACTED/files/add00dat.bin" out/add00dat.bin
   ```
5. Make the xdelta:
   ```
   python3 tools/mkisopatch.py out "$DM_EXTRACTED/files/add00dat.bin" out/add00dat.bin "$DM_EXTRACTED/sys" dm_nettou_en.xdelta
   ```
   The new `main.dol` is larger than the original, so the FST moves to `0x118000` and
   `menu.rel` to `0x120000`, both in unused space before the first file on the disc.

Set `DIAG=1` when running `build.py` for a diagnostic build that records per-scene object
and font-string pool peaks in memory (see `tools/build.py`, `diag_code`).

## Layout

| Path | What |
|---|---|
| `translation/script_en.json` | All translated text: cards, dialogue (`messages`), characters, deck descriptions, loose UI strings, with addresses. It holds English only; the build reads the original Japanese control codes from your own disc |
| `translation/src/` | Working sources for dialogue and UI strings (`msg_*.py`, `strings_*.py`) and `gfx.py`, the graphics job list |
| `tools/build.py` | Writes text into `main.dol` / `menu.rel` / `battle.rel`, relocates strings that grow, applies the VWF and runtime code patches |
| `tools/gfx_build.py`, `gctex.py`, `pat.py`, `gfxtext.py`, `cardface.py`, `logo.py`, `pills.py`, `copyright.py` | Texture decode/encode, sprite-pattern (PAT) handling and the English redraws |
| `tools/mkisopatch.py`, `mkxdelta.py` | Build the ISO-level xdelta without needing the source ISO |
| `tools/dol.py`, `relfile.py`, `relocs.py`, `asm.py` | DOL/REL editing, ELF relocations, PowerPC assembly via `llvm-mc` |

## Notes

- The disc ships an unstripped debug ELF (`files/main.elf`) that matches `main.dol`; the tools
  use its symbols and relocations.
- No game data is included in this repository. You need your own copy of the game.

Duel Masters is a trademark of Wizards of the Coast / Shogakukan / Mitsui-Kids. This is an
unofficial fan project, not affiliated with Takara or Wizards of the Coast.

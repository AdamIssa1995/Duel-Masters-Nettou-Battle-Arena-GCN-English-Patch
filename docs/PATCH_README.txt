Duel Masters: Nettou! Battle Arena - English Translation Patch
================================================================

This patch translates the Japanese GameCube game "Duel Masters: Nettou! Battle Arena"
(Takara, 2003) into English: menus, story dialogue, all card names and card text,
battle messages, and the graphics with Japanese baked into them. Text uses a
variable-width font.

You need
--------
- Your own copy of the Japanese disc as an ISO:
    Duel Masters - Nettou! Battle Arena (Japan).iso
    Size  : 1,459,978,240 bytes
    MD5   : A90D05D08E14A4C8FBDD7DD2A9866177
    SHA-1 : 2719818BE042F40578249B7CB3C03F54F244DE80
  (Game ID GDUJA7. Compressed formats such as RVZ/GCZ/CISO must be converted back to
  a plain ISO first, for example with Dolphin: right-click the game > Convert File > ISO.)
- An xdelta patcher, for example Delta Patcher, xdelta UI, or the xdelta3 command line.

How to patch
------------
Delta Patcher / xdelta UI:
  1. Original file: the Japanese ISO above.
  2. Patch file: dm_nettou_en.xdelta
  3. Apply. Save the result as e.g. "Duel Masters - Nettou! Battle Arena (English).iso".

Command line:
  xdelta3 -d -s "Duel Masters - Nettou! Battle Arena (Japan).iso" dm_nettou_en.xdelta "Duel Masters (English).iso"

The patched ISO is the same size as the original (1,459,978,240 bytes).

Playing
-------
- Dolphin: open the patched ISO. The game keeps the ID GDUJA7, so existing saves and
  per-game settings still apply. If you had save states from the Japanese version, start
  fresh instead: save states restore the old Japanese text from memory.
- Real GameCube: works with any loader that runs Japanese ISOs (Swiss etc.).
  A Japanese console or region-free setup is needed, as with the original disc.

Notes and known issues
----------------------
- Player and character names are romanised (Shobu Kirifuda, Sayuki Manaka, ...).

Changes in this version (14 Dec 2026)
-------------------------------------
- Fixed a crash in Deck Tuning (help text cut off, then "Invalid write to 0x4").
- Fixed the Set Ace menu freezing and two blank prompts (Ace Message, Deck Select).
- English letters on Enter Name / Ace Message now line up with the cursor.
- Card counters (種/枚) on Status, Card File and Deck Tuning are now plain numbers.
- Title logo subtitle now reads "Nettou! Battle Arena"; copyright line translated.
- Six tutorial topic titles that were still Japanese are translated (Charge Step 1/2, etc.).
- Tiny Creature/Spell labels on preview cards and the disc error screens are in English.

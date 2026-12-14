"""Where the game files live. Override with environment variables."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Folder made by Dolphin's "Extract Entire Disc" (contains sys/ and files/)
EXTRACTED = os.environ.get('DM_EXTRACTED', os.path.join(ROOT, 'game', 'extracted'))
# Dolphin's replacement IPL font (Dolphin/Sys/GC/font_japanese.bin), used to measure English text
FONT = os.environ.get('DM_FONT', os.path.join(ROOT, 'game', 'font_japanese.bin'))
WORK = os.environ.get('DM_WORK', os.path.join(ROOT, 'work'))          # scratch (split archives, dumps)
TOOLS = os.path.join(ROOT, 'tools')
TRANSLATION = os.path.join(ROOT, 'translation')
SCRIPT_EN = os.path.join(TRANSLATION, 'script_en.json')
SCRIPT_JP = os.path.join(WORK, 'script_jp.json')

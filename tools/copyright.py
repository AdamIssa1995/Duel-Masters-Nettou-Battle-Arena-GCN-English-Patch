"""Title screen copyright line (atlas add00 3978): '創作・著作物 © TAKARA CO., LTD. 2003' is cut into
pieces: A = '創作・著作' (x 443-512, rows 144-160) and B = '物 © TAKA' (x 412-512, rows 176-192).
Replace the Japanese label with 'Created by' across A and the left of B, keeping '© TAKA...'."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
FONT = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
TEXT = 'Created by'
AX0, AY0, AX1 = 443, 144, 512      # piece A text area
BX0, BY0, BX1 = 416, 176, 441      # Japanese part of piece B (the © starts at 443)
H = 16

def _render(text, W, align, px=15):
    ss = 4; f = ImageFont.truetype(FONT, px * ss)
    c = Image.new('L', (W * ss, H * ss), 0); d = ImageDraw.Draw(c)
    tw = f.getlength(text); x = (W * ss - tw - ss) if align == 'r' else 4 * ss
    d.text((x, 13.6 * ss), text, font=f, fill=255, anchor='ls')                     # baseline as 'TAKA'
    cov = np.array(c.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
    sh = np.zeros_like(cov); sh[1:, 1:] = cov[:-1, :-1]                           # lower-right blue shadow
    white = np.array([255, 255, 255], np.float32); blue = np.array([65, 65, 255], np.float32)
    rgb = blue[None, None] * (1 - cov[..., None]) + white[None, None] * cov[..., None]
    a = np.maximum(cov, sh); m = a > 0.35
    canvas = np.zeros((H, W, 4), np.uint8); canvas[m, :3] = rgb[m].astype(np.uint8); canvas[m, 3] = 255
    return canvas

def redraw(img):
    out = img.copy()
    out[AY0:AY0 + H, AX0:AX1] = _render('Created', AX1 - AX0, 'r')
    out[BY0:BY0 + H, BX0 - 4:BX1] = 0
    out[BY0:BY0 + H, BX0:BX1] = _render('by', BX1 - BX0, 'l')
    return out

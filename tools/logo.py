"""Title logo (add00 3974 atlas, palette 3975, PAT 3976): replace the Japanese subtitle
'熱闘! バトルアリーナ' (+ furigana) with English, and remove the small katakana 'デュエル・マスターズ'."""
import numpy as np, gctex, pat
from PIL import Image, ImageDraw, ImageFont, ImageFilter
AT, PALI, PATI = 3974, 3975, 3976
SUB = list(range(139, 146))        # subtitle sprites (139-143 text, 144-145 furigana)
KATA = [92, 93, 94, 95, 96, 51, 52, 53, 31]  # katakana text + its glow
TEXT = 'Nettou! Battle Arena'
FONT = '/usr/share/fonts/opentype/inter/Inter-ExtraBoldItalic.otf'

def _atlas(arc):
    d = arc.get(AT); pal = gctex.pal_rgba(arc.get(PALI)[0x20:0x20 + 32])
    _, _, w, h = gctex.hdr(d)
    return pal[gctex.ci4_idx(d[0x20:], w, h)], pal

def _sprites(arc):
    P = pat.parse(arc.get(PATI))[0]
    for s in P: s['cell'] &= 0xffff
    return P

def _rect(s):
    cx, cy = pat.cellxy(s['cell'], 512); return cx, cy, s['w'], s['h']

def _check_unshared(P, mine):
    other = [_rect(s) for k, s in enumerate(P) if k not in mine]
    for k in mine:
        x, y, w, h = _rect(P[k])
        for (a, b, c, e) in other:
            assert x >= a + c or a >= x + w or y >= b + e or b >= y + h, ('shared cell', k)

def _render(W, H, pal):
    ss = 4
    px = H - 4                      # cap height close to the original's
    f = ImageFont.truetype(FONT, px * ss); tw = f.getlength(TEXT)
    big = Image.new('L', (int(tw) + 8 * ss, H * ss), 0); d = ImageDraw.Draw(big)
    d.text((4 * ss, H * ss / 2 + ss), TEXT, font=f, fill=255, anchor='lm')
    sx = min(1.0, (W - 8) * ss / big.width)          # squeeze horizontally to fit
    big = big.resize((int(big.width * sx), big.height), Image.LANCZOS)
    c = Image.new('L', (W * ss, H * ss), 0); c.paste(big, ((W * ss - big.width) // 2, 0))
    fill = np.array(c.resize((W, H), Image.LANCZOS)) > 110
    dark = np.array(Image.fromarray(fill.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(3))) > 0
    light = np.array(Image.fromarray(dark.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(3))) > 0
    out = np.zeros((H, W, 4), np.uint8)
    out[light] = pal[12]; out[dark] = pal[1]
    # fill: vertical grey gradient like the original (lighter at the top)
    ys = np.nonzero(fill.any(1))[0]; y0, y1 = ys.min(), ys.max()
    for y in range(H):
        t = 0 if y1 == y0 else (y - y0) / (y1 - y0)
        out[y][fill[y]] = pal[int(round(10 - 3 * t))]
    return out

def patch(arc):
    img, pal = _atlas(arc); P = _sprites(arc)
    _check_unshared(P, SUB + KATA)
    for k in KATA:
        x, y, w, h = _rect(P[k]); img[y:y + h, x:x + w] = pal[0]
    sp = [P[k] for k in SUB]
    X0 = int(min(s['x'] for s in sp)); Y0 = int(min(s['y'] for s in sp))
    X1 = int(max(s['x'] + s['w'] for s in sp)); Y1 = int(max(s['y'] + s['h'] for s in sp))
    top = 8  # the furigana strip (rows Y0..Y0+8) is only partly covered by sprites: keep text below it
    canvas = np.zeros((Y1 - Y0, X1 - X0, 4), np.uint8)
    canvas[top:] = _render(X1 - X0, Y1 - Y0 - top, pal)
    for s in sp:
        x, y, w, h = _rect(s); X = int(s['x']) - X0; Y = int(s['y']) - Y0
        img[y:y + h, x:x + w] = canvas[Y:Y + h, X:X + w]
    arc.put(AT, gctex.encode(arc.get(AT), img, arc.get(PALI)))
    return img

def preview(arc, path):
    img, _ = _atlas(arc); P = _sprites(arc)
    im, o = pat.compose(P, img)
    bg = Image.new('RGBA', im.shape[1::-1], (40, 40, 90, 255)); bg.alpha_composite(Image.fromarray(im)); bg.save(path)

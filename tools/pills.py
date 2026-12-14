"""Tiny 'Creature'/'Spell' pills on the generic card frames (add00 366-375, 128x64) used by
the Deck Tuning / tutorial card previews. The Japanese is ~3px tall, so use a 3x4 pixel font."""
import numpy as np
G = {'C': ['###', '#..', '#..', '###'], 'R': ['##.', '#.#', '##.', '#.#'], 'E': ['###', '##.', '#..', '###'],
     'A': ['.#.', '#.#', '###', '#.#'], 'T': ['###', '.#.', '.#.', '.#.'], 'U': ['#.#', '#.#', '#.#', '###'],
     'S': ['###', '#..', '..#', '###'], 'P': ['###', '#.#', '###', '#..'], 'L': ['#..', '#..', '#..', '###']}
Y0, Y1 = 3, 6          # pill interior rows; text drawn on rows 3..6
L = 12                 # pill left edge

def _mask(word):
    cols = []
    for k, ch in enumerate(word):
        if k: cols.append([0] * 4)
        g = G[ch]
        for x in range(3): cols.append([1 if g[y][x] == '#' else 0 for y in range(4)])
    return np.array(cols, bool).T            # 4 x W

END = {371: 53}
def redraw(img, spell, idx=None):
    out = img.copy()
    lum = out[..., :3].astype(int).mean(2)
    ref = out[Y0:Y1, L + 1:L + 4, :3].astype(int).mean(1)       # per-row pill colour (left of the text)
    endx = END.get(idx, 45)
    region = lum[3:6, L + 2:endx - 1]
    tcol = out[3:6, L + 2:endx - 1][np.unravel_index(region.argmin(), region.shape)][:3].copy()
    if abs(float(tcol.mean()) - float(ref.mean())) < 70: tcol = np.array([16, 16, 16], np.uint8)
    for r in range(Y1 - Y0): out[Y0 + r, L + 1:endx - 1, :3] = ref[r].astype(np.uint8)
    m = _mask('SPELL' if spell else 'CREATURE')
    x0 = L + 1 + max(0, (endx - 1 - (L + 1) - m.shape[1]) // 2)
    sub = out[3:7, x0:x0 + m.shape[1]]
    sub[m, :3] = tcol
    return out

def jobs():
    return [('raw', i, (lambda sp, i: (lambda im: redraw(im, sp, i)))(i % 2 == 0, i)) for i in range(366, 376)]

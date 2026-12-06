#!/usr/bin/env python3
"""Render 'The World in One Picture — Sunday 6 December 2026' as a
1024x1024 PNG newspaper front page, using only the Python standard library.

Every pixel and every letter is drawn by this file: a hand-written 5x7
bitmap font (scaled up for headlines) and a minimal PNG encoder built on
zlib + struct. No PIL, no network, no external fonts or image files.

Usage: python3 draw.py  ->  writes entry.png next to this file.
"""

import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 243, 234)
INK = (26, 26, 26)
RED = (163, 22, 33)
NAVY = (27, 42, 74)
GREY = (120, 118, 110)
LIGHT_GREY = (200, 198, 188)

# ---------------------------------------------------------------- font ----
# 5x7 bitmap font, written from scratch. '#' = ink, '.' = empty.
FONT = {
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '0': (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", "..#..", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    '\u2014': (".....", ".....", ".....", "#####", "#####", ".....", "....."),
    '\u2022': (".....", ".....", ".###.", ".###.", ".###.", ".....", "....."),
    '(': ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ')': ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    '/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '%': ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    '$': ("..#..", ".####", "#.#.#", ".###.", "..#.#", "####.", "..#.."),
    '&': (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    '+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '\u2013': (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    '\u00d1': (".....", ".#.#.", "#...#", "##..#", "#.#.#", "#..##", "#...#"),
}


def char_advance(scale):
    return round(5 * scale) + 1


def char_height(scale):
    return round(7 * scale)


def text_width(text, scale):
    if not text:
        return 0
    return len(text) * char_advance(scale) - 1


def wrap_text(text, scale, max_width):
    """Greedy word wrap; returns a list of lines."""
    lines = []
    for para in text.split("\n"):
        words = para.split(" ")
        cur = ""
        for w in words:
            trial = w if not cur else cur + " " + w
            if text_width(trial, scale) <= max_width or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


# -------------------------------------------------------------- canvas ----
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def hline(self, x, y, w, c):
        self.fill_rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.fill_rect(x, y, 1, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def fill_circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def circle(self, cx, cy, r, c):
        import math
        for deg in range(0, 360):
            a = math.radians(deg)
            self.set(cx + int(r * math.cos(a)), cy + int(r * math.sin(a)), c)

    def fill_poly(self, pts, c):
        """Scanline fill for a simple polygon given as [(x, y), ...]."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    x = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
                    xs.append(x)
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                for x in range(int(xs[j]), int(xs[j + 1]) + 1):
                    self.set(x, y, c)

    # ---- text ----
    def draw_char(self, x, y, ch, scale, c):
        glyph = FONT.get(ch, FONT[' '])
        w = round(5 * scale)
        h = round(7 * scale)
        for dy in range(h):
            row = glyph[min(6, dy * 7 // h)]
            for dx in range(w):
                if row[min(4, dx * 5 // w)] == '#':
                    self.set(x + dx, y + dy, c)

    def draw_text(self, x, y, text, scale, c):
        text = text.upper()
        cx = x
        for ch in text:
            self.draw_char(cx, y, ch, scale, c)
            cx += char_advance(scale)
        return cx

    def draw_text_center(self, cx, y, text, scale, c):
        self.draw_text(cx - text_width(text.upper(), scale) // 2, y, text, scale, c)

    def draw_para(self, x, y, text, scale, max_width, c, pitch=None):
        if pitch is None:
            pitch = char_height(scale) + 4
        for line in wrap_text(text, scale, max_width):
            self.draw_text(x, y, line, scale, c)
            y += pitch
        return y


# -------------------------------------------------------------- png out ----
def write_png(path, canvas):
    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * canvas.w * 3:(y + 1) * canvas.w * 3]
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(data)


# -------------------------------------------------------------- pictures ---
def draw_lead_panel(cv, x, y, w, h):
    """Flag at half-mast beside the Fort Hood gate sign; clock showing 1:17."""
    # sky: muted grey-blue bands
    for i in range(h):
        t = i / max(1, h - 1)
        r = int(178 + (150 - 178) * t)
        g = int(190 + (160 - 190) * t)
        b = int(205 + (175 - 205) * t)
        cv.hline(x, y + i, w, (r, g, b))
    # ground
    cv.fill_rect(x, y + h - 18, w, 18, (88, 92, 102))
    cv.hline(x, y + h - 18, w, (60, 62, 70))
    # flagpole, left of centre
    px = x + 150
    cv.fill_rect(px, y + 8, 4, h - 26, (40, 40, 44))
    cv.fill_circle(px + 2, y + 6, 4, (212, 175, 55))
    # flag at half-mast: top of flag below the pole top
    fx, fy = px + 4, y + 22
    fw, fh = 120, 52
    for s in range(7):
        col = (178, 34, 52) if s % 2 == 0 else (240, 240, 235)
        cv.fill_rect(fx, fy + s * (fh // 7), fw, fh // 7 + 1, col)
    cv.fill_rect(fx, fy, 48, 28, (40, 60, 110))
    for yy in range(fy + 5, fy + 24, 7):
        for xx in range(fx + 5, fx + 44, 8):
            cv.set(xx, yy, (240, 240, 235))
    # gate sign, right of centre
    sx, sy = x + 330, y + h - 62
    cv.fill_rect(sx, sy, 190, 40, (52, 52, 56))
    cv.fill_rect(sx, sy, 190, 3, (212, 175, 55))
    cv.draw_text(sx + 14, sy + 12, "FORT HOOD", 2, (240, 238, 228))
    cv.fill_rect(sx + 20, sy + 40, 5, 22, (52, 52, 56))
    cv.fill_rect(sx + 165, sy + 40, 5, 22, (52, 52, 56))
    # clock face showing 1:17, far right
    cx, cy, r = x + w - 70, y + 42, 30
    cv.fill_circle(cx, cy, r + 3, (40, 40, 44))
    cv.fill_circle(cx, cy, r, (245, 244, 238))
    cv.circle(cx, cy, r, (40, 40, 44))
    for d in range(12):
        import math
        a = math.radians(d * 30 - 90)
        cv.set(cx + int((r - 4) * math.cos(a)), cy + int((r - 4) * math.sin(a)), INK)
    # hour hand toward 1, minute hand at 17 minutes (toward ~3.4)
    import math
    ha = math.radians(1 * 30 + 17 * 0.5 - 90)
    cv.line(cx, cy, cx + int(16 * math.cos(ha)), cy + int(16 * math.sin(ha)), INK)
    ma = math.radians(17 * 6 - 90)
    cv.line(cx, cy, cx + int(24 * math.cos(ma)), cy + int(24 * math.sin(ma)), INK)
    cv.fill_circle(cx, cy, 3, INK)
    cv.draw_text(cx - 14, cy + r + 8, "1:17", 2, (245, 244, 238))


def draw_tunnel_strip(cv, x, y, w, h):
    """Tunnel mouth with grey smoke drifting out and amber warning lights."""
    cv.fill_rect(x, y, w, h, (96, 98, 104))
    # tunnel mouth (dark arch) on the left: a 70-wide dome whose top sits
    # exactly at my, so nothing spills above the strip into the deck text
    mx, my, mw, mh = x + 18, y + 12, 70, h - 24
    cv.fill_rect(mx, my + 35, mw, mh - 35, (28, 28, 32))
    cv.fill_circle(mx + 35, my + 35, 35, (28, 28, 32))
    # road line inside the mouth
    cv.hline(mx + 10, my + mh - 8, mw - 20, (212, 175, 55))
    # smoke drifting right: overlapping light-grey circles
    for (sx, sy, sr) in [(x + 190, y + 30, 22), (x + 230, y + 48, 28),
                         (x + 265, y + 26, 18), (x + 285, y + 60, 16)]:
        cv.fill_circle(sx, sy, sr, (168, 168, 162))
        cv.fill_circle(sx, sy, sr - 8, (188, 188, 182))
    # amber warning lights along the top
    for lx in range(x + 170, x + w - 10, 26):
        cv.fill_circle(lx, y + 10, 5, (235, 150, 30))
        cv.fill_circle(lx, y + 10, 2, (255, 210, 90))


def draw_jet_strip(cv, x, y, w, h):
    """Jet silhouette over a blue sea strait, with a small drone boat."""
    cv.fill_rect(x, y, w, h // 2, (150, 178, 205))
    cv.fill_rect(x, y + h // 2, w, h - h // 2, (58, 102, 150))
    cv.hline(x, y + h // 2, w, (220, 225, 230))
    # sun glint on the sea
    cv.fill_rect(x + 40, y + h - 14, 120, 3, (200, 215, 230))
    # jet silhouette (dark navy), nose right
    jx, jy = x + 60, y + 18
    cv.fill_poly([(jx, jy + 10), (jx + 150, jy + 14), (jx + 170, jy + 17),
                  (jx + 150, jy + 20), (jx, jy + 24)], (30, 38, 60))
    cv.fill_poly([(jx + 60, jy + 12), (jx + 95, jy - 12), (jx + 105, jy + 12)],
                 (30, 38, 60))
    cv.fill_poly([(jx + 90, jy + 22), (jx + 115, jy + 40), (jx + 125, jy + 22)],
                 (30, 38, 60))
    cv.fill_poly([(jx + 20, jy + 14), (jx + 45, jy + 2), (jx + 55, jy + 14)],
                 (30, 38, 60))
    # drone boat on the sea
    bx, by = x + w - 90, y + h - 26
    cv.fill_rect(bx, by, 56, 9, (30, 38, 60))
    cv.fill_rect(bx + 26, by - 12, 3, 12, (30, 38, 60))
    cv.fill_circle(bx + 27, by - 14, 3, (235, 150, 30))


def draw_mine_strip(cv, x, y, w, h):
    """Desert mine headframe under a harsh sun."""
    cv.fill_rect(x, y, w, h, (214, 182, 122))
    cv.fill_rect(x, y, w, h // 3, (232, 200, 150))
    # harsh sun
    cv.fill_circle(x + w - 55, y + 22, 18, (245, 220, 120))
    cv.fill_circle(x + w - 55, y + 22, 12, (250, 235, 160))
    # ground line and headframe (dark steel)
    hx, hy = x + 60, y + h - 58
    cv.hline(x, y + h - 8, w, (120, 95, 60))
    cv.line(hx, y + h - 8, hx + 18, hy, (52, 44, 36))
    cv.line(hx + 70, y + h - 8, hx + 52, hy, (52, 44, 36))
    cv.line(hx, y + h - 8, hx + 70, y + h - 8, (52, 44, 36))
    cv.line(hx + 18, hy, hx + 52, hy, (52, 44, 36))
    cv.line(hx, y + h - 8, hx + 52, hy, (52, 44, 36))
    cv.line(hx + 70, y + h - 8, hx + 18, hy, (52, 44, 36))
    cv.fill_rect(hx + 30, hy - 8, 10, 8, (52, 44, 36))
    # spoil heaps
    cv.fill_poly([(x + 170, y + h - 8), (x + 210, y + h - 34), (x + 250, y + h - 8)],
                 (150, 120, 75))
    cv.fill_poly([(x + 230, y + h - 8), (x + 262, y + h - 26), (x + 295, y + h - 8)],
                 (140, 110, 68))


def draw_doha_strip(cv, x, y, w, h):
    """Conference hall / skyline of Doha at dusk."""
    for i in range(h):
        t = i / max(1, h - 1)
        r = int(27 + (215 - 27) * t)
        g = int(42 + (110 - 42) * t)
        b = int(74 + (70 - 74) * t)
        cv.hline(x, y + i, w, (r, g, b))
    # low sun
    cv.fill_circle(x + 60, y + h - 26, 14, (240, 150, 70))
    base = y + h
    # skyline silhouettes
    buildings = [(0, 26, 34), (38, 40, 52), (94, 22, 30), (128, 48, 44),
                 (176, 30, 60), (210, 55, 38), (252, 26, 46)]
    for (bx, bh, bw) in buildings:
        cv.fill_rect(x + bx, base - bh, bw, bh, (18, 24, 44))
        # lit windows
        for wy in range(base - bh + 6, base - 6, 10):
            for wx in range(x + bx + 5, x + bx + bw - 4, 9):
                if (wx + wy) % 3 == 0:
                    cv.set(wx, wy, (245, 200, 90))
    # pointed tower (West Bay style)
    tx = x + 150
    cv.fill_poly([(tx, base - 60), (tx + 8, base - 78), (tx + 16, base - 60)],
                 (18, 24, 44))
    cv.fill_rect(tx, base - 60, 16, 60, (18, 24, 44))


# ---------------------------------------------------------------- build ----
LEAD_DECK = (
    "Nidal Hasan, 56, the former Army major who killed 13 people in the 2009 "
    "Fort Hood shooting, was executed by a 14-soldier firing squad on "
    "Saturday \u2014 the first US military execution since 1961, and the "
    "first by firing squad since 1945. He was pronounced dead at 1:17 p.m. "
    "local time. Fifty-five survivors and victims' relatives watched."
)

TUNNEL_DECK = (
    "A truck tyre caught fire inside the 2.4 km Jikeng Tunnel on the "
    "Shenyang\u2013Haikou Expressway late on Friday, filling the bore with "
    "thick smoke. Twenty-six people died \u2014 most of them passengers on "
    "a bus trapped behind the burning lorry \u2014 and 10 were hurt. Five "
    "people, including both drivers, have been detained."
)

JET_DECK = (
    "A US F-16 went down near the Strait of Hormuz on Friday. Its pilot "
    "ejected off Oman and was pulled from the sea by an unmanned drone "
    "boat. Washington is investigating whether friendly fire brought the "
    "jet down; Iran says another F-16 fired the missile. The cause is "
    "still under investigation."
)

MINE_DECK = (
    "Gunmen stormed Barrick's Reko Diq copper-and-gold mine, taking about "
    "two dozen workers hostage. Eight hostages were killed \u2014 one "
    "Australian, two South Africans and five Pakistanis. All seven "
    "attackers were killed and 950 staff were moved to safety."
)

MI6_DECK = (
    "Britain's spy chief, Blaise Metreweli, told the Doha Forum that more "
    "than 600,000 Russian troops have been killed in Ukraine, with total "
    "casualties above 1.6 million \u2014 about 50,000 killed or wounded "
    "each month. Russia has gained just over 0.3% of Ukrainian land this "
    "year, she said."
)

BITCOIN_DECK = (
    "Bitcoin fell to about $41,500, its lowest since January 2024, in a "
    "sell-off fed by a US warning on AI and encryption, record ETF "
    "outflows and Nvidia delaying its quarterly filing. Nvidia shares "
    "fell 7.8%."
)

GAMBIA_DECK = (
    "Gambians voted on Saturday, with President Adama Barrow seeking a "
    "third term against six challengers. More than 1.14 million people "
    "were registered to vote; official results are expected on Sunday."
)

GAZA_DECK = (
    "Earlier storms affected 220,000 Palestinians and damaged 103,000 "
    "tents; another storm is coming as families shelter in the ruins."
)

BRIEF_ITEMS = [
    "Saudi coalition hits back at Houthis",
    "China tests satellite missile defence",
    "TSMC starts fifth Arizona fab build",
    "US stocks to trade 23 hours a day",
    "Ukraine drones hit Tver chemical plant",
    "Russian strikes kill 10 across Ukraine",
    "AI labs prompted US encryption warning",
    "El Ni\u00f1o rains kill 34 in Ecuador",
]


def build():
    # every character we render must exist in the hand-written font
    _all_text = [LEAD_DECK, TUNNEL_DECK, JET_DECK, MINE_DECK, MI6_DECK,
                 BITCOIN_DECK, GAMBIA_DECK, GAZA_DECK] + BRIEF_ITEMS + [
        "THE WORLD IN ONE PICTURE",
        "SUNDAY 6 DECEMBER 2026  \u2022  LATE EDITION  \u2022  "
        "THE DAY'S WORLD NEWS IN A SINGLE PAGE",
        "A firing squad at Fort Hood, a tunnel fire in China, a jet down "
        "in the Gulf \u2014 the day in full.",
        "FORT HOOD, TEXAS", "FUJIAN, CHINA", "FIRST", "FIRING SQUAD",
        "IN 81 YEARS", "TUNNEL FIRE", "KILLS 26",
        "The flag at Fort Hood, where the sentence was carried out.",
        "STRAIT OF HORMUZ", "F-16 DOWN IN", "THE GULF",
        "BALOCHISTAN, PAKISTAN", "EIGHT KILLED AT", "GOLD MINE",
        "DOHA FORUM", "MI6: 600,000", "RUSSIANS DEAD", "MARKETS",
        "BITCOIN SLIDES BELOW $42,000", "THE GAMBIA",
        "GAMBIA VOTES FOR PRESIDENT", "GAZA BRACES FOR A NEW STORM",
        "IN BRIEF",
        "Sources: wire reports, 5\u20136 December 2026  \u2022  All figures "
        "as reported  \u2022  make.fun news-image-20261206",
        "FORT HOOD", "1:17"]
    _missing = sorted({ch for t in _all_text for ch in t.upper()
                       if ch not in FONT})
    assert not _missing, f"missing glyphs: {_missing}"

    cv = Canvas(W, H, PAPER)
    X0, X1 = 28, 996

    # ---- masthead ----
    cv.draw_text_center(512, 30, "THE WORLD IN ONE PICTURE", 5, INK)
    cv.draw_text_center(
        512, 72,
        "SUNDAY 6 DECEMBER 2026  \u2022  LATE EDITION  \u2022  "
        "THE DAY'S WORLD NEWS IN A SINGLE PAGE", 2, INK)
    cv.fill_rect(X0, 94, X1 - X0, 4, RED)
    cv.draw_text_center(
        512, 103,
        "A firing squad at Fort Hood, a tunnel fire in China, a jet down "
        "in the Gulf \u2014 the day in full.", 1.5, INK)
    cv.hline(X0, 122, X1 - X0, INK)

    # ---- lead (left) / second story (right) ----
    cv.draw_text(28, 136, "FORT HOOD, TEXAS", 2, RED)
    cv.draw_text(688, 136, "FUJIAN, CHINA", 2, RED)
    for i, line in enumerate(["FIRST", "FIRING SQUAD", "IN 81 YEARS"]):
        cv.draw_text(28, 158 + i * 30, line, 4, INK)
    cv.draw_para(28, 254, LEAD_DECK, 1.5, 640, INK, pitch=14)
    draw_lead_panel(cv, 28, 360, 640, 100)
    cv.draw_text(28, 466, "The flag at Fort Hood, where the sentence was "
                 "carried out.", 1, GREY)
    for i, line in enumerate(["TUNNEL FIRE", "KILLS 26"]):
        cv.draw_text(688, 158 + i * 25, line, 3, INK)
    cv.draw_para(688, 212, TUNNEL_DECK, 1.5, 308, INK, pitch=14)
    draw_tunnel_strip(cv, 688, 376, 308, 98)
    cv.hline(X0, 484, X1 - X0, INK)

    # ---- middle band: three columns ----
    cols = [(28, 338, "STRAIT OF HORMUZ", ["F-16 DOWN IN", "THE GULF"],
             JET_DECK, draw_jet_strip),
            (357, 667, "BALOCHISTAN, PAKISTAN", ["EIGHT KILLED AT", "GOLD MINE"],
             MINE_DECK, draw_mine_strip),
            (686, 996, "DOHA FORUM", ["MI6: 600,000", "RUSSIANS DEAD"],
             MI6_DECK, draw_doha_strip)]
    for (cx0, cx1, kicker, head, deck, painter) in cols:
        painter(cv, cx0, 496, cx1 - cx0, 65)
        cv.draw_text(cx0, 569, kicker, 2, RED)
        for i, line in enumerate(head):
            cv.draw_text(cx0, 591 + i * 25, line, 3, INK)
        cv.draw_para(cx0, 645, deck, 1, cx1 - cx0, INK, pitch=11)
    cv.hline(X0, 760, X1 - X0, INK)

    # ---- lower band: two columns ----
    cv.draw_text(28, 770, "MARKETS", 2, RED)
    cv.draw_text(532, 770, "THE GAMBIA", 2, RED)
    cv.draw_text(28, 792, "BITCOIN SLIDES BELOW $42,000", 3, INK)
    cv.draw_text(532, 792, "GAMBIA VOTES FOR PRESIDENT", 3, INK)
    cv.draw_para(28, 820, BITCOIN_DECK, 1.5, 464, INK, pitch=14)
    cv.draw_para(532, 820, GAMBIA_DECK, 1.5, 464, INK, pitch=14)
    cv.vline(512, 770, 122, INK)
    cv.hline(X0, 900, X1 - X0, INK)

    # ---- Gaza strip ----
    cv.draw_text(28, 908, "GAZA BRACES FOR A NEW STORM", 2, INK)
    cv.draw_text(28, 926, GAZA_DECK, 1, INK)
    cv.hline(X0, 952, X1 - X0, INK)

    # ---- IN BRIEF ----
    cv.draw_text(28, 954, "IN BRIEF", 2, NAVY)
    cell_x = [28, 270, 512, 754]
    for row in range(2):
        for col in range(4):
            item = BRIEF_ITEMS[row * 4 + col]
            cv.draw_text(cell_x[col], 970 + row * 10, item, 1, INK)

    # ---- footer ----
    cv.draw_text_center(
        512, 992,
        "Sources: wire reports, 5\u20136 December 2026  \u2022  All figures "
        "as reported  \u2022  make.fun news-image-20261206", 1, GREY)

    write_png("entry.png", cv)


if __name__ == "__main__":
    build()
    print("wrote entry.png")

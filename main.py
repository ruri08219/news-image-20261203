# news-image-20261203 — "The World in One Day: Thursday 3 December 2026"
# A Python 3.13 standard-library-only program. It draws one 1024x1024 PNG
# summing up the world news of Thursday 3 December 2026 and writes it to
# /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png outside the grader).
# No network, no randomness, no clock: two runs write identical bytes.
# Every story below was checked against news first reported on 3 Dec 2026
# (BBC, Reuters, AP, AFP, NYT, Washington Post, 3 Dec 2026 editions).
# Stories from other days are NOT presented as today's news: they are named
# in the footer DATE CHECK instead.
#
# Layout (1024x1024, newspaper front page, ranked by consequence):
#   masthead + sub-band, lead story (Kim in Beijing) with drawn train,
#   two second stories, world map with numbered pins, 8 mid stories with
#   flat drawn icons, "ALSO ON 3 DECEMBER" numbered list (25 more),
#   THE DAY IN NUMBERS strip, STORIES BY REGION bar, DATE CHECK footer.
# SPDX-License-Identifier: MIT

import os
import struct
import sys
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 234)
INK = (22, 22, 22)
NAVY = (20, 38, 74)
NAVY2 = (31, 78, 121)
RED = (179, 32, 44)
GOLD = (201, 162, 39)
TEAL = (15, 118, 110)
GREY = (90, 90, 86)
LGREY = (220, 215, 203)
WHITE = (255, 255, 255)
CREAM = (255, 250, 235)
SKY = (168, 205, 232)
SEA = (120, 170, 205)
LAND = (196, 214, 178)
LAND2 = (222, 205, 160)

# ---------------------------------------------------------------- font: 5x7
# Each glyph is 7 rows of 5 pixels ('#' = on). Plain ASCII only: every
# story line is written without accents, currency signs or dashes.
FONT = {
' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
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
'a': (".....", ".....", ".####", "....#", ".####", "#...#", ".####"),
'b': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
'c': (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
'd': ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
'e': (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
'f': ("..##.", ".#..#", ".#...", "####.", ".#...", ".#...", ".#..."),
'g': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
'h': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
'i': ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
'j': ("...#.", ".....", "..##.", "...#.", "...#.", "...#.", "...#.", "##..."),
'k': ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
'l': (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
'm': (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
'n': (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
'o': (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
'p': (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
'q': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
'r': (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
's': (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
't': (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
'u': (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
'v': (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
'w': (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
'x': (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
'y': (".....", ".....", "#...#", "#...#", "#..##", ".##.#", "....#"),
'z': (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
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
'.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
',': (".....", ".....", ".....", ".....", ".##..", ".##..", ".#...", "#....")[:7],
':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
';': (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#...", "#....")[:7],
'!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
'?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
'-': (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
'(': ("...#.", "..#..", "..#..", "..#..", "..#..", "..#..", "...#."),
')': (".#...", "..#..", "..#..", "..#..", "..#..", "..#..", ".#..."),
'/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
'%': ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.###", "#..##"),
'&': (".###.", "#...#", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
'+': (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
'=': (".....", ".....", ".###.", ".....", ".###.", ".....", "....."),
'$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
'#': (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
'@': (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
'"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
"'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
'*': (".....", ".#.#.", ".###.", "#####", ".###.", ".#.#.", "....."),
'[': (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
']': (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
'_': (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
'<': ("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
'>': (".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
'|': ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
}
# Fix the two glyphs above that were sliced to 7 rows from 8-row tuples.
FONT[','] = (".....", ".....", ".....", ".....", ".....", ".##..", ".#...")
FONT[';'] = (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#...")
FONT['j'] = ("...#.", ".....", "..##.", "...#.", "...#.", "...#.", "##...")

CW = 6   # advance per character at scale 1 (5 px glyph + 1 px gap)
CH = 7


def text_w(s, scale):
    return len(s) * CW * scale - scale


def wrap(s, scale, max_px):
    """Greedy word wrap; returns list of lines that fit max_px."""
    max_chars = max(1, (max_px + scale) // (CW * scale))
    words = s.split(" ")
    lines = []
    cur = ""
    for wd in words:
        while len(wd) > max_chars:  # very long word: hard split
            lines.append(wd[:max_chars])
            wd = wd[max_chars:]
        if cur == "":
            cur = wd
        elif len(cur) + 1 + len(wd) <= max_chars:
            cur = cur + " " + wd
        else:
            lines.append(cur)
            cur = wd
    if cur != "":
        lines.append(cur)
    return lines


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)
        self.fill(0, 0, w, h, bg)

    def fill(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        r, g, b = c
        row = bytes((r, g, b)) * (x1 - x0)
        for yy in range(y0, y1):
            o = (yy * self.w + x0) * 3
            self.buf[o:o + len(row)] = row

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            o = (y * self.w + x) * 3
            self.buf[o], self.buf[o + 1], self.buf[o + 2] = c

    def hline(self, x, y, w, c):
        self.fill(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.fill(x, y, 1, h, c)

    def rect(self, x, y, w, h, c):
        self.hline(x, y, w, c)
        self.hline(x, y + h - 1, w, c)
        self.vline(x, y, h, c)
        self.vline(x + w - 1, y, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, filled=False):
        x = 0
        y = r
        d = 3 - 2 * r
        pts = set()
        while y >= x:
            for sx, sy in ((x, y), (y, x), (-x, y), (-y, x),
                           (x, -y), (y, -x), (-x, -y), (-y, -x)):
                pts.add((cx + sx, cy + sy))
            x += 1
            if d > 0:
                y -= 1
                d = d + 4 * (x - y) + 10
            else:
                d = d + 4 * x + 6
        if filled:
            rows = {}
            for px_, py_ in pts:
                rows.setdefault(py_, []).append(px_)
            for py_, xs in rows.items():
                self.hline(min(xs), py_, max(xs) - min(xs) + 1, c)
        else:
            for px_, py_ in pts:
                self.px(px_, py_, c)

    def poly(self, pts, c):
        """Filled polygon (scanline fill)."""
        if len(pts) < 3:
            return
        ys = sorted(set(p[1] for p in pts))
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    if y1 != y0:
                        xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.hline(int(xs[i]), y, int(xs[i + 1]) - int(xs[i]) + 1, c)

    def glyph(self, ch, x, y, scale, c):
        g = FONT.get(ch)
        if g is None:
            g = FONT['?']
        for row in range(7):
            bits = g[row]
            for col in range(5):
                if bits[col] == '#':
                    self.fill(x + col * scale, y + row * scale,
                              scale, scale, c)

    def text(self, s, x, y, scale, c, align="l"):
        if align == "c":
            x = x - text_w(s, scale) // 2
        elif align == "r":
            x = x - text_w(s, scale)
        for ch in s:
            self.glyph(ch, x, y, scale, c)
            x += CW * scale
        return x

    def para(self, s, x, y, scale, c, max_px, leading=None):
        """Wrapped paragraph; returns y after last line."""
        if leading is None:
            leading = 9 * scale
        for ln in wrap(s, scale, max_px):
            self.text(ln, x, y, scale, c)
            y += leading
        return y

    def png_bytes(self):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.buf[y * stride:(y + 1) * stride]
        comp = zlib.compress(bytes(raw), 6)

        def chunk(tag, data):
            out = struct.pack(">I", len(data)) + tag + data
            out += struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
            return out

        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", comp) + chunk(b"IEND", b""))

# ---------------------------------------------------------------- stories
# (num, region, kicker, headline, deck, source, icon)
# Ranked by consequence. Headlines/decks use plain ASCII only.
STORIES = [
(1, "ASIA", "LEAD - CHINA", "KIM IN BEIJING",
 "Kim Jong Un arrives by armoured train for his first state visit to China in 15 years, at Xi Jinping's invitation. The two leaders pledge closer ties.",
 "AP / Reuters", "train"),
(2, "ASIA", "INDIA", "A BIGGER HOUSE",
 "Lok Sabha passes the Delimitation Bill by 363 votes: parliament grows to 850 seats, with a 33% quota for women.",
 "Reuters", "parliament"),
(3, "EUROPE", "UKRAINE", "KYIV UNDER FIRE",
 "Russian strikes hit Kyiv, including an opera house. 25 people are killed across Ukraine and the German embassy is damaged.",
 "BBC / AP", "blast"),
(4, "MID EAST", "LEBANON", "UN: WAR CRIMES",
 "A UN report says Israel committed war crimes in Lebanon.",
 "AP / AFP", "un"),
(5, "MID EAST", "GAZA", "CLINIC HIT",
 "Two MSF aid workers are killed in an Israeli strike on a Gaza clinic.",
 "MSF / AFP", "clinic"),
(6, "MID EAST", "WEST BANK", "CHURCHES TORCHED",
 "Israeli settlers set fire to churches in the occupied West Bank. Pope Leo XIV calls the attacks racist and anti-Christian.",
 "AFP", "church"),
(7, "MID EAST", "IRAN - US", "IRAN'S STARLINK",
 "The Washington Post reports Iran used Starlink in attacks on US forces. The Pentagon says it knows nothing of it. Trump: it is possible.",
 "Wash. Post", "satellite"),
(8, "ASIA", "SPACE", "A SPACE WEAPON",
 "The Pentagon says China has tested a new space-based weapon.",
 "BBC", "rocket"),
(9, "AMERICAS", "ARCTIC", "THE ARCTIC PUSH",
 "The US weighs a new Arctic strategy that would press allies to raise security spending.",
 "BBC", "compass"),
(10, "MID EAST", "ARABIAN SEA", "SHADOW FLEET",
 "An EU force boards a suspected Russian shadow-fleet ship in the Arabian Sea.",
 "BBC", "ship"),
(11, "EUROPE", "UKRAINE", "RUBIO'S WARNING",
 "US Secretary of State Rubio warns the war in Ukraine risks spreading into other countries.",
 "BBC", "megaphone"),
]

ALSO = [
(12, "AMERICAS", "SCHUMER SURVIVES", "Schumer beats a leadership challenge, re-elected incoming Senate majority leader.", "AP"),
(13, "MID EAST", "EISENKOT'S GAMBIT", "Ex-military chief Gadi Eisenkot is close to forming a new coalition as Israel's PM.", "Reuters"),
(14, "AMERICAS", "CANADA HACKED", "Ottawa probes a suspected AI-enabled cyberattack on its foreign-affairs portal.", "Reuters"),
(15, "AMERICAS", "RIFLES ON TRIAL", "The US Supreme Court weighs state bans on assault-style rifles.", "AP"),
(16, "EUROPE", "HARRY LOSES BID", "Prince Harry is denied extra police protection in the UK.", "BBC"),
(17, "AMERICAS", "MEXICO SHAKES", "A magnitude 6.8 quake rattles southern Mexico, felt in the capital.", "AP"),
(18, "ASIA", "MYANMAR BUS CRASH", "A bus crash kills at least 24, including students and staff.", "AP"),
(19, "AFRICA", "MAURITANIA BOAT", "Hundreds are feared dead in a boat incident off Mauritania.", "BBC"),
(20, "AFRICA", "CAPE TOWN 122", "Police probe 122 bodies found at a Cape Town funeral parlour.", "BBC"),
(21, "AMERICAS", "CALIFORNIA FLOODS", "Los Angeles warns of life-threatening flash floods as a winter storm hits.", "AP"),
(22, "ASIA", "SENSEX SLIDES", "Sensex falls 852 to 83,630; Nifty 25,670. Brent tops $96 on Hormuz fears.", "Reuters"),
(23, "ASIA", "AIR INDIA CASH", "Tata Sons approves Rs 11,500 crore for Air India after a Rs 22,238 crore loss.", "Reuters"),
(24, "AMERICAS", "FORD RECALL", "Ford recalls 700,000-plus cars over carbon-monoxide leaks.", "AP"),
(25, "AMERICAS", "HUANG IN DC", "Nvidia's Jensen Huang testifies on Capitol Hill: keep national security in mind.", "BBC / ABC"),
(26, "AMERICAS", "JOHN WAYNE ROW", "Trump condemns stripping John Wayne's name from a California airport.", "BBC"),
(27, "AMERICAS", "EXECUTION HALTED", "A federal judge halts the Nidal Hasan firing-squad execution.", "AP"),
(28, "AMERICAS", "FALKLANDS OIL", "A tribunal rejects Argentina's bid to halt UK-led oil drilling near the Falklands.", "AFP"),
(29, "ASIA", "INDIA - NZ DRAW", "Second Test drawn, series 0-0. KL Rahul is Player of the Series.", "AP"),
(30, "EUROPE", "PREMIER LEAGUE", "Arsenal draw, Man Utd lose; Liverpool, Villa, Chelsea and Man City win.", "BBC"),
(31, "WORLD", "TRIBUTES CONTINUE", "The world keeps mourning Buffett, 96, and Caine, 93, who died on Tuesday.", "BBC"),
(32, "WORLD", "SPOTIFY WRAPPED", "Spotify Wrapped 2026 lands, telling the year's story in streams.", "BBC"),
(33, "ASIA", "TASTE OF HERITAGE", "Chinese cuisine gains UNESCO cultural heritage status.", "BBC"),
(34, "ASIA", "DUTERTE ON TRIAL", "Relatives of slain Filipinos watch the Duterte trial.", "NYT"),
(35, "WORLD", "WORD OF THE YEAR", "Oxford names 'slopaganda' its Word of the Year 2026.", "OUP"),
(36, "AMERICAS", "COLOMBIA SURRENDER", "Alias 'Jimmy Martinez' surrenders to Colombian authorities.", "AFP"),
]

NUMBERS = [
("15", "yrs since Kim's last visit"),
("850", "seats in the new house"),
("363", "votes that passed the bill"),
("33%", "seats reserved for women"),
("$96", "Brent crude per barrel"),
("700k", "Fords recalled"),
("122", "bodies found in Cape Town"),
("24", "killed in Myanmar bus crash"),
("6.8", "quake that shook Mexico"),
("96/93", "ages: Buffett, Caine"),
]

LEFT_OUT = ("LEFT OUT AS OTHER DAYS' NEWS: Buffett and Caine died 1 Dec - "
 "Alaska's 7.4 quake was 29-30 Nov - Sarkozy's sentence upheld 30 Nov - "
 "Maceo Parker died 1 Dec - Florida pastor convicted 2 Dec - Spain's train "
 "funeral was 1 Dec.")

# World map: rough continent polygons on a 1024-wide strip (equirect-ish).
# x = (lon + 180) / 360 * 1000 + 12, y = (90 - lat) / 180 * 130 + 6.
def _mx(lon):
    return int((lon + 180) / 360.0 * 1000 + 12)

def _my(lat):
    return int((90 - lat) / 180.0 * 130 + 6)

CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 62), (-75, 58), (-70, 44), (-75, 35), (-80, 26), (-85, 30),
     (-90, 21), (-95, 19), (-100, 16), (-105, 20), (-110, 24), (-117, 33),
     (-125, 40), (-125, 49), (-135, 58), (-150, 60), (-165, 60)],
    # South America
    [(-78, 8), (-72, 11), (-60, 8), (-52, 5), (-42, -5), (-35, -8),
     (-40, -20), (-48, -28), (-58, -35), (-65, -41), (-70, -50),
     (-73, -53), (-72, -40), (-75, -25), (-78, -12), (-80, 0)],
    # Africa
    [(-17, 15), (-15, 27), (-10, 31), (-5, 35), (10, 37), (20, 32),
     (30, 31), (35, 28), (40, 20), (43, 12), (48, 11), (51, 2),
     (40, -10), (35, -20), (30, -30), (20, -35), (15, -28), (12, -18),
     (9, -2), (8, 4), (-8, 5), (-15, 10)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (2, 51), (8, 57),
     (10, 59), (18, 56), (21, 55), (24, 59), (30, 60), (28, 71),
     (40, 68), (45, 68), (50, 60), (40, 55), (35, 50), (28, 45),
     (23, 40), (19, 42), (12, 44), (7, 44), (3, 42), (-2, 37)],
    # Asia
    [(45, 68), (60, 69), (70, 72), (90, 75), (110, 76), (130, 72),
     (150, 70), (160, 66), (162, 60), (156, 51), (140, 40), (130, 35),
     (122, 31), (118, 25), (108, 18), (105, 9), (100, 7), (97, 15),
     (92, 21), (88, 22), (80, 13), (75, 8), (70, 20), (60, 25),
     (55, 26), (50, 29), (48, 30), (45, 38), (42, 42), (40, 48),
     (35, 55), (30, 60)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (124, -33), (130, -32),
     (137, -35), (140, -38), (146, -39), (150, -37), (153, -27),
     (146, -19), (142, -11), (135, -12), (130, -13), (126, -14),
     (122, -17), (117, -20)],
]

# (story num, lon, lat) pins for the map
PINS = [
    (1, 116.4, 39.9), (2, 77.2, 28.6), (3, 30.5, 50.4), (4, 35.5, 33.9),
    (5, 34.5, 31.5), (7, 51.4, 35.7), (9, -40.0, 75.0), (10, 60.0, 15.0),
    (12, -77.0, 38.9), (14, -75.7, 45.4), (17, -99.1, 19.4), (18, 96.2, 16.8),
]


# ---------------------------------------------------------------- flat icons
def icon(cv, kind, x, y, s, c):
    """Draw a small flat pictogram of size ~s at (x, y)."""
    u = max(1, s // 24)
    if kind == "train":
        cv.fill(x, y + 8 * u, 22 * u, 10 * u, c)
        cv.fill(x + 2 * u, y + 2 * u, 18 * u, 8 * u, c)
        cv.fill(x + 4 * u, y + 4 * u, 5 * u, 4 * u, SKY)
        cv.fill(x + 13 * u, y + 4 * u, 5 * u, 4 * u, SKY)
        cv.circle(x + 6 * u, y + 19 * u, 2 * u, INK, True)
        cv.circle(x + 16 * u, y + 19 * u, 2 * u, INK, True)
        cv.hline(x, y + 22 * u, 22 * u, INK)
    elif kind == "parliament":
        cv.fill(x + 2 * u, y + 4 * u, 20 * u, 3 * u, c)
        cv.fill(x + 3 * u, y + 7 * u, 3 * u, 10 * u, c)
        cv.fill(x + 10 * u, y + 7 * u, 3 * u, 10 * u, c)
        cv.fill(x + 18 * u, y + 7 * u, 3 * u, 10 * u, c)
        cv.fill(x + 1 * u, y + 17 * u, 22 * u, 3 * u, c)
        cv.poly([(x + 12 * u, y), (x + 2 * u, y + 4 * u),
                 (x + 22 * u, y + 4 * u)], c)
    elif kind == "blast":
        cv.poly([(x + 12 * u, y + 2 * u), (x + 16 * u, y + 8 * u),
                 (x + 22 * u, y + 6 * u), (x + 18 * u, y + 12 * u),
                 (x + 22 * u, y + 18 * u), (x + 14 * u, y + 17 * u),
                 (x + 12 * u, y + 22 * u), (x + 9 * u, y + 16 * u),
                 (x + 2 * u, y + 18 * u), (x + 6 * u, y + 12 * u),
                 (x + 2 * u, y + 7 * u), (x + 8 * u, y + 8 * u)], c)
        cv.circle(x + 12 * u, y + 12 * u, 3 * u, RED, True)
    elif kind == "un":
        cv.fill(x + 8 * u, y, 2 * u, 22 * u, c)
        cv.fill(x + 10 * u, y + 2 * u, 12 * u, 14 * u, NAVY2)
        cv.circle(x + 16 * u, y + 9 * u, 4 * u, WHITE, False)
        cv.hline(x + 13 * u, y + 9 * u, 6 * u, WHITE)
    elif kind == "clinic":
        cv.fill(x + 2 * u, y + 2 * u, 20 * u, 20 * u, WHITE)
        cv.rect(x + 2 * u, y + 2 * u, 20 * u, 20 * u, c)
        cv.fill(x + 10 * u, y + 5 * u, 4 * u, 14 * u, RED)
        cv.fill(x + 5 * u, y + 10 * u, 14 * u, 4 * u, RED)
    elif kind == "church":
        cv.fill(x + 6 * u, y + 8 * u, 12 * u, 14 * u, c)
        cv.poly([(x + 12 * u, y + 2 * u), (x + 4 * u, y + 10 * u),
                 (x + 20 * u, y + 10 * u)], c)
        cv.fill(x + 11 * u, y, 2 * u, 5 * u, GOLD)
        cv.fill(x + 9 * u, y + 1 * u, 6 * u, 2 * u, GOLD)
        cv.fill(x + 10 * u, y + 15 * u, 4 * u, 7 * u, PAPER)
    elif kind == "satellite":
        cv.fill(x + 2 * u, y + 12 * u, 8 * u, 6 * u, NAVY2)
        cv.fill(x + 14 * u, y + 6 * u, 8 * u, 6 * u, NAVY2)
        cv.fill(x + 9 * u, y + 9 * u, 6 * u, 6 * u, c)
        cv.line(x + 10 * u, y + 9 * u, x + 14 * u, y + 5 * u, c)
        cv.line(x + 15 * u, y + 12 * u, x + 19 * u, y + 2 * u, c)
        cv.circle(x + 20 * u, y + 2 * u, 1 * u, RED, True)
    elif kind == "rocket":
        cv.poly([(x + 12 * u, y), (x + 17 * u, y + 10 * u),
                 (x + 16 * u, y + 18 * u), (x + 8 * u, y + 18 * u),
                 (x + 7 * u, y + 10 * u)], c)
        cv.circle(x + 12 * u, y + 8 * u, 2 * u, SKY, True)
        cv.poly([(x + 8 * u, y + 16 * u), (x + 4 * u, y + 22 * u),
                 (x + 8 * u, y + 20 * u)], RED)
        cv.poly([(x + 16 * u, y + 16 * u), (x + 20 * u, y + 22 * u),
                 (x + 16 * u, y + 20 * u)], RED)
        cv.poly([(x + 12 * u, y + 18 * u), (x + 14 * u, y + 23 * u),
                 (x + 10 * u, y + 23 * u)], GOLD)
    elif kind == "compass":
        cv.circle(x + 12 * u, y + 12 * u, 10 * u, c, False)
        cv.poly([(x + 12 * u, y + 4 * u), (x + 15 * u, y + 12 * u),
                 (x + 12 * u, y + 20 * u), (x + 9 * u, y + 12 * u)], RED)
        cv.circle(x + 12 * u, y + 12 * u, 2 * u, INK, True)
    elif kind == "ship":
        cv.poly([(x + 2 * u, y + 14 * u), (x + 22 * u, y + 14 * u),
                 (x + 18 * u, y + 20 * u), (x + 6 * u, y + 20 * u)], c)
        cv.fill(x + 11 * u, y + 2 * u, 2 * u, 12 * u, c)
        cv.poly([(x + 13 * u, y + 3 * u), (x + 13 * u, y + 10 * u),
                 (x + 20 * u, y + 10 * u)], RED)
    elif kind == "megaphone":
        cv.poly([(x + 2 * u, y + 10 * u), (x + 10 * u, y + 7 * u),
                 (x + 10 * u, y + 17 * u), (x + 2 * u, y + 14 * u)], c)
        cv.poly([(x + 10 * u, y + 7 * u), (x + 20 * u, y + 3 * u),
                 (x + 20 * u, y + 21 * u), (x + 10 * u, y + 17 * u)], RED)
        cv.fill(x + 4 * u, y + 14 * u, 5 * u, 6 * u, INK)

# ---------------------------------------------------------------- layout
VARIANT = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in ("A", "B") else "A"

REGION_COLORS = {"ASIA": RED, "AMERICAS": NAVY2, "MID EAST": GOLD,
                 "EUROPE": TEAL, "AFRICA": (120, 70, 30), "WORLD": GREY}
REGION_COUNTS = [("ASIA", 9), ("AMERICAS", 12), ("MID EAST", 6),
                 ("EUROPE", 4), ("AFRICA", 2), ("WORLD", 3)]


def num_chip(cv, n, x, y, s=18):
    cv.fill(x, y, s, s, RED)
    t = str(n)
    cv.text(t, x + s // 2, y + (s - 7) // 2, 1, WHITE, align="c")


def draw_train_scene(cv, x, y, w, h):
    """Lead illustration: Kim's armoured train crossing a bridge at dawn."""
    cv.fill(x, y, w, h, SKY)
    cv.circle(x + w - 40, y + 22, 16, GOLD, True)
    cv.poly([(x, y + h), (x + 60, y + 30), (x + 140, y + 55),
             (x + 220, y + 35), (x + 300, y + h)], LAND)
    cv.fill(x, y + h - 14, w, 4, (90, 70, 50))
    cv.fill(x, y + h - 10, w, 10, (60, 55, 50))
    # train: engine + 3 cars, red with gold stripe, windows lit
    ty = y + h - 42
    for i in range(4):
        cx = x + 18 + i * 62
        cv.fill(cx, ty, 56, 26, RED)
        cv.fill(cx, ty + 18, 56, 4, GOLD)
        for wx in (6, 22, 38):
            cv.fill(cx + wx, ty + 5, 10, 9, CREAM)
    cv.fill(x + 18, ty - 8, 20, 8, RED)
    cv.fill(x + 18, ty - 8, 20, 3, GOLD)
    # flags on the engine: China red, North Korea blue-white-red
    cv.fill(x + 24, ty - 26, 2, 18, INK)
    cv.fill(x + 26, ty - 26, 16, 10, RED)
    for sx, sy in ((29, -23), (33, -23), (37, -23), (30, -20), (35, -20)):
        cv.px(x + sx, ty + sy, GOLD)
    cv.fill(x + 46, ty - 26, 2, 18, INK)
    cv.fill(x + 48, ty - 26, 16, 10, NAVY2)
    cv.fill(x + 48, ty - 23, 16, 4, WHITE)
    cv.fill(x + 48, ty - 19, 16, 3, RED)


def draw_globe(cv, x, y, r):
    cv.circle(x, y, r, NAVY2, False)
    cv.circle(x, y, r, SKY, True)
    cv.poly([(x - r + 3, y - 2), (x - 4, y - r + 4), (x + 2, y - r + 6),
             (x + 6, y - 6), (x + 2, y + 2), (x - 6, y + 4)], LAND)
    cv.poly([(x + 2, y + 4), (x + 8, y + 2), (x + r - 3, y + 8),
             (x + 6, y + r - 4), (x - 2, y + 8)], LAND)
    cv.circle(x, y, r, NAVY2, False)


def draw_map(cv, x, y, w, h):
    cv.fill(x, y, w, h, SEA)
    def mx(lon):
        return int(x + (lon + 180) / 360.0 * w)
    def my(lat):
        return int(y + (90 - lat) / 180.0 * h)
    for cont in CONTINENTS:
        cv.poly([(mx(lon), my(lat)) for lon, lat in cont], LAND)
    cv.rect(x, y, w, h, INK)
    for n, lon, lat in PINS:
        px_, py_ = mx(lon), my(lat)
        cv.circle(px_, py_, 10, RED, True)
        cv.circle(px_, py_, 10, WHITE, False)
        cv.text(str(n), px_, py_ - 3, 1, WHITE, align="c")


PIN_PLACES = [
    (1, "Beijing: Kim arrives"), (2, "New Delhi: bigger house"),
    (3, "Kyiv: under fire"), (4, "Beirut: UN verdict"),
    (5, "Gaza: clinic hit"), (7, "Tehran: Starlink row"),
    (9, "Arctic: US strategy"), (10, "Arabian Sea: boarded"),
    (12, "Washington: Schumer"), (14, "Ottawa: hacked"),
    (17, "Mexico City: quake"), (18, "Yangon: bus crash"),
]


def draw_map_legend(cv, x, y, w, h):
    cv.fill(x, y, w, h, CREAM)
    cv.rect(x, y, w, h, LGREY)
    cv.text("PIN KEY", x + 8, y + 6, 1, RED)
    for i, (n, label) in enumerate(PIN_PLACES):
        yy = y + 20 + i * 13
        cv.fill(x + 8, yy, 14, 12, RED)
        cv.text(str(n), x + 15, yy + 2, 1, WHITE, align="c")
        cv.text(label, x + 26, yy + 2, 1, INK)


def draw_mid_cell(cv, st, x, y, w, h):
    n, region, kicker, head, deck, src, ic = st
    cv.fill(x, y, w, h, CREAM)
    cv.rect(x, y, w, h, LGREY)
    num_chip(cv, n, x + 6, y + 6)
    cv.text(kicker, x + 30, y + 9, 1, REGION_COLORS[region])
    icon(cv, ic, x + w - 30, y + 6, 24, REGION_COLORS[region])
    yy = y + 30
    for ln in wrap(head, 2, w - 12):
        cv.text(ln, x + 6, yy, 2, INK)
        yy += 16
    yy += 2
    for ln in wrap(deck, 1, w - 12):
        cv.text(ln, x + 6, yy, 1, INK)
        yy += 9
    cv.text("Source: " + src, x + 6, y + h - 14, 1, GREY)


def draw_lead(cv):
    # masthead
    cv.fill(0, 0, W, 56, NAVY)
    cv.text("THE WORLD IN ONE DAY", 16, 14, 4, WHITE)
    cv.text("THURSDAY", 1012, 10, 2, GOLD, align="r")
    cv.text("3 DECEMBER 2026", 1012, 30, 2, WHITE, align="r")
    draw_globe(cv, 660, 28, 16)
    # sub-band
    cv.fill(0, 56, W, 26, GOLD)
    cv.text("36 DATE-CHECKED STORIES  |  13 DRAWN  |  RANKED BY CONSEQUENCE  |  DAY 337 OF 2026",
            16, 64, 1, INK)
    cv.text("No. 337", 1012, 64, 1, INK, align="r")
    if VARIANT == "A":
        # lead story 1, left; stories 2-3 stacked right
        s1 = STORIES[0]
        cv.fill(12, 82, 648, 214, CREAM)
        cv.rect(12, 82, 648, 214, LGREY)
        num_chip(cv, 1, 20, 90, 20)
        cv.text("LEAD - CHINA", 48, 95, 1, RED)
        cv.text("KIM IN BEIJING", 20, 112, 4, INK)
        cv.para(s1[4], 20, 150, 2, INK, 620)
        cv.text("Source: " + s1[5], 20, 288, 1, GREY)
        draw_train_scene(cv, 20, 204, 632, 80)
        for i, st in enumerate(STORIES[1:3]):
            n, region, kicker, head, deck, src, ic = st
            bx, by = 672, 82 + i * 109
            cv.fill(bx, by, 340, 103, CREAM)
            cv.rect(bx, by, 340, 103, LGREY)
            num_chip(cv, n, bx + 6, by + 6)
            cv.text(kicker, bx + 30, by + 9, 1, REGION_COLORS[region])
            icon(cv, ic, bx + 306, by + 6, 24, REGION_COLORS[region])
            cv.text(head, bx + 6, by + 30, 2, INK)
            yy = cv.para(deck, bx + 6, by + 50, 1, INK, 328)
            cv.text("Source: " + src, bx + 6, by + 103 - 12, 1, GREY)
        grid_stories = STORIES[3:11]
        also = ALSO
    else:
        # B: stories 1 and 2 as two big columns; story 3 joins the grid
        def short_deck(d, n=112):
            t = d[:n]
            return t[:t.rfind(" ")] + "."
        s1, s2 = STORIES[0], STORIES[1]
        cv.fill(12, 82, 494, 214, CREAM)
        cv.rect(12, 82, 494, 214, LGREY)
        num_chip(cv, 1, 20, 90, 20)
        cv.text("LEAD - CHINA", 48, 95, 1, RED)
        cv.text("KIM IN BEIJING", 20, 112, 4, INK)
        cv.para(short_deck(s1[4]), 20, 148, 2, INK, 466)
        cv.text("Source: " + s1[5], 20, 288, 1, GREY)
        cv.fill(518, 82, 494, 214, CREAM)
        cv.rect(518, 82, 494, 214, LGREY)
        num_chip(cv, 2, 526, 90, 20)
        cv.text("INDIA", 554, 95, 1, RED)
        cv.text("A BIGGER HOUSE", 526, 112, 4, INK)
        cv.para(short_deck(s2[4]), 526, 148, 2, INK, 466)
        cv.text("Source: " + s2[5], 526, 288, 1, GREY)
        draw_train_scene(cv, 20, 208, 478, 80)
        icon(cv, "parliament", 930, 232, 56, NAVY2)
        grid_stories = STORIES[2:10]
        also = [(11, "EUROPE", "RUBIO'S WARNING",
                 "US Secretary of State Rubio warns the war in Ukraine risks spreading into other countries.",
                 "BBC")] + list(ALSO)
    return grid_stories, also


def build():
    cv = Canvas(W, H, PAPER)
    grid_stories, also = draw_lead(cv)
    # map strip + pin key
    cv.text("WHERE IT HAPPENED - 12 PLACES, 12 STORIES", 12, 302, 1, NAVY)
    cv.text("Pins are numbered to match the stories", 1012, 302, 1, GREY, align="r")
    draw_map(cv, 12, 318, 700, 174)
    draw_map_legend(cv, 724, 318, 288, 174)
    # mid grid: 4 cols x 2 rows
    gx, gy = 12, 496
    cw, ch, gap = 244, 118, 8
    for i, st in enumerate(grid_stories):
        x = gx + (i % 4) * (cw + gap)
        y = gy + (i // 4) * (ch + gap)
        draw_mid_cell(cv, st, x, y, cw, ch)
    # ALSO list
    ay = 744
    cv.fill(12, ay, 1000, 2, RED)
    cv.text("ALSO ON 3 DECEMBER", 12, ay + 8, 2, RED)
    cv.text("every story below happened, or was first reported, on 3 December 2026",
            1012, ay + 10, 1, GREY, align="r")
    rows = 9
    for col in range(3):
        chunk = also[col * rows:(col + 1) * rows]
        for j, (n, region, head, deck, src) in enumerate(chunk):
            x = 12 + col * 336
            y = ay + 28 + j * 17
            cv.text(str(n), x, y, 1, RED)
            cv.text(head, x + 20, y, 1, INK)
            cv.text("(" + src + ")", x + 20 + text_w(head, 1) + 4, y, 1, GREY)
    # numbers strip
    ny = 918
    cv.fill(0, ny, W, 54, NAVY)
    cv.text("THE DAY IN NUMBERS", 16, ny + 6, 1, GOLD)
    for i, (val, lab) in enumerate(NUMBERS):
        x = 16 + (i % 5) * 200
        y = ny + 18 + (i // 5) * 21
        cv.text(val, x, y, 2, WHITE)
        cv.text(lab, x + text_w(val, 2) + 8, y + 3, 1, (200, 210, 225))
    # region bar
    ry = 975
    cv.text("STORIES BY REGION:", 16, ry, 1, INK)
    rx = 16 + text_w("STORIES BY REGION:  ", 1)
    for name, cnt in REGION_COUNTS:
        cv.fill(rx, ry + 1, 8, 8, REGION_COLORS[name])
        cv.text(name + " " + str(cnt), rx + 12, ry, 1, INK)
        rx += 12 + text_w(name + " " + str(cnt) + "   ", 1)
    # footer: date check + left out
    fy = 984
    cv.fill(12, fy - 4, 1000, 1, LGREY)
    cv.text("DATE CHECK: Every story on this page happened, or was first reported, on Thursday 3 December 2026.",
            12, fy + 2, 1, INK)
    cv.text("Sources: BBC, Reuters, AP, AFP, NYT, Washington Post, OUP.",
            12, fy + 12, 1, GREY)
    yy = fy + 22
    for ln in wrap(LEFT_OUT, 1, 1000):
        cv.text(ln, 12, yy, 1, RED)
        yy += 9
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = build().png_bytes()
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes)" % (path, len(data)))
    if len(data) > 1048576:
        print("OVER 1 MiB!", file=sys.stderr)


if __name__ == "__main__":
    main()

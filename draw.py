#!/usr/bin/env python3
"""Render the 5 December 2026 one-day news broadsheet (1024x1024 PNG).

New composition for the news-image-20261205 full-day refresh. Deterministic:
no clock, no randomness, no network; it reads only the DejaVu fonts shipped
in assets/fonts/. Output goes to entry.png beside this file (or to the path
in MAKEFUN_DRAW_OUT). Text is shrink-to-fit everywhere, so the run never
fails on a content warning.

Page plan (atlas broadsheet): oversized serif date masthead, a red subhead
naming the three leads, a dark KPI strip, three large illustrated leads,
twelve small illustrated panels, a DATE CHECK strip, a dotted world map with
numbered pins beside a 22-item digest, and a sources footer.
37 dated stories, 9 regions, 15 pictured.
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "assets", "fonts")
FALLBACK_DIR = "/usr/share/fonts/truetype/dejavu"


def font_file(name):
    cand = os.path.join(FONT_DIR, name)
    if os.path.exists(cand):
        return cand
    return os.path.join(FALLBACK_DIR, name)


SERIF_BOLD = font_file("DejaVuSerif-Bold.ttf")
SERIF_REG = font_file("DejaVuSerif.ttf")
SANS_BOLD = font_file("DejaVuSans-Bold.ttf")
SANS_REG = font_file("DejaVuSans.ttf")

PAGE_W, PAGE_H = 1024, 1024
MARGIN = 18
CONTENT_W = PAGE_W - 2 * MARGIN

PAPER = (247, 243, 234)
INK = (24, 24, 28)
NAVY = (18, 32, 64)
CRIMSON = (178, 24, 28)
GOLD = (255, 210, 90)
MUTED = (96, 96, 100)
CARD = (255, 255, 255)
HAIRLINE = (200, 196, 188)
MAP_INK = (120, 140, 165)
MAP_PAPER = (232, 238, 245)
WHITE = (255, 255, 255)
DARK = (30, 30, 34)


def load_font(path, size):
    return ImageFont.truetype(path, int(size))


def wrap_text(canvas, text, font, max_width):
    """Greedy word wrap returning the lines that fit max_width."""
    out, current = [], ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if canvas.textlength(trial, font=font) <= max_width or not current:
            current = trial
        else:
            out.append(current)
            current = word
    if current:
        out.append(current)
    return out


def fit_text(canvas, text, path, size, max_width, max_lines, floor=7):
    """Shrink the font until the wrapped text fits width and line budget."""
    size = int(size)
    while size > floor:
        f = load_font(path, size)
        lines = wrap_text(canvas, text, f, max_width)
        if len(lines) <= max_lines and all(
            canvas.textlength(ln, font=f) <= max_width for ln in lines
        ):
            return lines, f
        size -= 1
    f = load_font(path, floor)
    return wrap_text(canvas, text, f, max_width)[:max_lines], f


def fit_single(canvas, text, path, size, max_width, floor=10):
    """Shrink one line until it fits max_width."""
    size = int(size)
    while size > floor:
        f = load_font(path, size)
        if canvas.textlength(text, font=f) <= max_width:
            return text, f
        size -= 1
    return text, load_font(path, floor)


def draw_lines(canvas, x, y, width, lines, font, fill, leading=None):
    """Draw a block of lines left-aligned; return the y below the block."""
    step = leading or int(font.size * 1.18)
    for ln in lines:
        canvas.text((x, y), ln, font=font, fill=fill)
        y += step
    return y


# ------------------------------------------------------------------ content
DATE_LINE = "SATURDAY 5 DECEMBER 2026"
KICKER = "THE WORLD IN ONE DAY"
SUBHEAD = ("Reko Diq rescue ends, 8 dead  ·  Fort Hood firing squad carries "
           "out first US military execution since 1961  ·  Bitcoin sinks "
           "to $40,833")
KPI_LINE = ("FORT HOOD 1:17 P.M.   ·   REKO DIQ 8 DEAD, 1,000+ OUT   ·   "
            "BTC LOW $40,833   ·   $3.6BN LIQUIDATED   ·   GAMBIA 1.15M "
            "VOTERS   ·   CHESS 5.5-3.5")

TOP_STORIES = [
    dict(no=1, tag="PAKISTAN  ·  BALOCHISTAN  ·  RESCUE OVER",
         head="Reko Diq rescue ends: 8 dead, 7 gunmen killed",
         deck=("1,000+ workers brought out alive; 8 captives killed, incl. "
               "3 foreigners; 1 soldier died in the first firefight. "
               "— ISPR/Reuters"),
         art="mine", lon=66.0, lat=29.0),
    dict(no=2, tag="UNITED STATES  ·  TEXAS",
         head="Firing squad executes Hasan at Fort Hood",
         deck=("Pronounced dead at 1:17 p.m. — the first US military "
               "execution since 1961, the first by firing squad since "
               "World War II. — AP/Reuters"),
         art="dawn", lon=-97.8, lat=31.1),
    dict(no=3, tag="MARKETS  ·  CRYPTO",
         head="Bitcoin sinks to $40,833 in worst week since FTX",
         deck=("Down about a quarter in a week; $3.6bn liquidated in a "
               "day; the fear index hits a record low of 4. "
               "— CoinGlass/Reuters"),
         art="chart", lon=-87.6, lat=41.9),
]

PANEL_STORIES = [
    dict(no=4, tag="GULF  ·  STRAIT OF HORMUZ",
         head="F-16 down off Hormuz; pilot saved by drone boat",
         deck=("Pentagon said to see an Iranian missile as the likely "
               "cause; CENTCOM says it is still investigating. — Reuters"),
         art="jet", lon=56.5, lat=26.5),
    dict(no=5, tag="GAMBIA",
         head="Barrow leads Gambia's first count",
         deck=("First 4 of 53 seats: Barrow 38%, Darboe 27%; polls closed "
               "5 p.m., result due Sunday. — AFP"),
         art="ballot", lon=-16.6, lat=13.4),
    dict(no=6, tag="SAUDI ARABIA",
         head="Houthi missile toward Riyadh downed",
         deck="Missile and drone intercepted on their way to the capital. — Reuters",
         art="missile", lon=46.7, lat=24.7),
    dict(no=7, tag="CHINA",
         head="Fujian tunnel fire kills 26",
         deck="Truck fire in a tunnel late Friday; first reported Saturday. — AP",
         art="fire", lon=118.0, lat=26.0),
    dict(no=8, tag="ASIA",
         head="Kim wraps up China visit",
         deck="First state visit ends after talks with Xi in Beijing. — Reuters",
         art="train", lon=116.4, lat=39.9),
    dict(no=9, tag="USA",
         head="Bolton jailed for 6 months",
         deck="Ex-Trump adviser sentenced over classified notes. — AP",
         art="court", lon=-77.0, lat=38.9),
    dict(no=10, tag="CHESS  ·  GENEVA",
         head="Sindarov still leads Gukesh 5.5–3.5",
         deck="Game 9 drawn in 41 moves; the Uzbek needs 2 points from 5. — Chess.com",
         art="chess", lon=6.1, lat=46.2),
    dict(no=11, tag="GAZA",
         head="Winter rain floods the tent camps",
         deck="Torrential rain swamps displacement camps; disease fears rise. — Al Jazeera",
         art="rain", lon=34.5, lat=31.5),
    dict(no=12, tag="AFRICA",
         head="UN seeks $2.8bn for Horn of Africa",
         deck="Appeal to tackle hunger and famine risk in the region. — UN",
         art="globe", lon=45.3, lat=2.0),
    dict(no=13, tag="VENEZUELA",
         head="González returns after exile",
         deck="Exiled opposition leader back home after two years. — Reuters",
         art="plane", lon=-66.9, lat=10.5),
    dict(no=14, tag="NORWAY",
         head="Nobel chair ousted in 125-year first",
         deck="Sitting Peace Prize chair denied a second term. — Reuters",
         art="medal", lon=10.7, lat=59.9),
    dict(no=15, tag="INDIA  ·  RBI",
         head="RBI lifts repo rate to 6%",
         deck="50bp hike to tame inflation; growth forecast raised to 7.5%. — Reuters",
         art="bank", lon=72.8, lat=19.1),
]

BRIEF_ITEMS = [
    ("Germany summons Russian envoy", "Reuters"),
    ("El Niño may run into 2027", "WMO"),
    ("Macron: keep hiring the young", "Reuters"),
    ("India's women's-quota bills pass", "AP"),
    ("Tanker fire off Fujairah", "AP"),
    ("Israel shells Syrian town", "Reuters"),
    ("Quantum fears hit crypto", "Reuters"),
    ("Vance meets Qatar, UAE on Iran", "AP"),
    ("ADB $350m for Bangladesh education", "ADB"),
    ("Kashmir rains end dry spell", "AP"),
    ("Andhra & Baroda reach SMAT final", "AP"),
    ("SpiceJet suspends flights 5–10 Dec", "Reuters"),
    ("World Soil Day marked worldwide", "UN"),
    ("Meta bets on Muse AI; GTA 6 in Mar 2027", "Reuters"),
    ("Australia confirms 2 nationals held at Reko Diq", "ABC"),
    ("Sensex, Nifty rebound after RBI decision", "Reuters"),
    ("Amazon announces $13bn convertible notes", "Reuters"),
    ("Dollar-yen eyes 162 as yen weakens", "Reuters"),
    ("Arizona AG warns over SpaceX data centre", "AP"),
    ("74% of firms run agentic AI, survey says", "Reuters"),
    ("Botswana cheetah births: 4 cubs at Kuno", "BBC"),
    ("Walmart names Rohit Bhagat Flipkart chief", "Reuters"),
]

DATE_CHECK_LINE = ("DATE CHECK — left out (wrong day): Lebanon grenade · "
                   "Sarov blast, 5 killed · US jobs report · Papua unrest "
                   "toll (all 4 Dec) · Estonia closure (30 Nov)")
FOOTER_LINE = ("Sources: Reuters · AP · AFP · BBC · Al Jazeera · UN/WMO · "
               "Chess.com — reported 5 Dec 2026. Full-day final edition.")

# ------------------------------------------------------------------ artwork
ART_BG = {
    "mine": (196, 58, 48), "dawn": (38, 52, 92), "chart": (24, 32, 44),
    "train": (24, 90, 120), "court": (70, 70, 78), "chess": (250, 244, 230),
    "rain": (60, 90, 120), "globe": (30, 90, 140), "plane": (30, 110, 90),
    "medal": (176, 124, 0), "bank": (40, 80, 60), "jet": (38, 52, 92),
    "ballot": (30, 90, 60), "missile": (120, 50, 30), "fire": (200, 70, 20),
}


def draw_art(canvas, kind, x, y, w, h):
    """One small geometric illustration per story. Abstract shapes only."""
    canvas.rectangle([x, y, x + w - 1, y + h - 1], fill=ART_BG.get(kind, (90, 90, 90)))
    cx, cy = x + w / 2, y + h / 2
    if kind == "mine":
        canvas.polygon([(x + 4, y + h - 6), (x + w * 0.38, y + h * 0.30),
                        (x + w * 0.62, y + h - 6)], fill=(120, 30, 30))
        canvas.polygon([(x + w * 0.45, y + h - 6), (x + w * 0.72, y + h * 0.42),
                        (x + w - 4, y + h - 6)], fill=(90, 22, 22))
        canvas.polygon([(x + w * 0.38, y + h * 0.30), (x + w * 0.30, y + h * 0.44),
                        (x + w * 0.46, y + h * 0.44)], fill=WHITE)
        canvas.ellipse([x + w - 22, y + 5, x + w - 8, y + 19], fill=(255, 200, 40))
        canvas.text((x + w - 18, y + 6), "!", font=load_font(SANS_BOLD, 11), fill=DARK)
    elif kind == "dawn":
        canvas.ellipse([cx - 13, cy - 24, cx + 13, cy + 2], fill=(255, 170, 60))
        canvas.ellipse([cx - 8, cy - 19, cx + 8, cy - 3], fill=(255, 220, 120))
        canvas.rectangle([x + 4, y + h - 18, x + w - 4, y + h - 4], fill=(20, 24, 40))
        for i in range(5):
            bx = x + 6 + i * (w - 12) / 5
            canvas.rectangle([bx, y + h - 26, bx + 8, y + h - 18], fill=(20, 24, 40))
            canvas.rectangle([bx + 2, y + h - 24, bx + 6, y + h - 20],
                             fill=(255, 210, 90))
    elif kind == "chart":
        canvas.line([(x + 8, y + h - 10), (x + w - 8, y + h - 10)], fill=WHITE, width=2)
        canvas.line([(x + 8, y + 8), (x + 8, y + h - 10)], fill=WHITE, width=2)
        pts = [(x + 10, y + 12), (x + w * 0.3, y + 20), (x + w * 0.5, y + 16),
               (x + w * 0.7, y + h * 0.55), (x + w - 10, y + h - 16)]
        canvas.line(pts, fill=(255, 90, 80), width=3)
        canvas.ellipse([pts[-1][0] - 3, pts[-1][1] - 3, pts[-1][0] + 3, pts[-1][1] + 3],
                       fill=(255, 90, 80))
    elif kind == "train":
        canvas.rectangle([x + 6, y + h * 0.30, x + w - 6, y + h * 0.72],
                         fill=(230, 230, 230))
        canvas.rectangle([x + 6, y + h * 0.30, x + w - 6, y + h * 0.42], fill=CRIMSON)
        for i in range(3):
            canvas.rectangle([x + 12 + i * 14, y + h * 0.46, x + 22 + i * 14,
                              y + h * 0.60], fill=(40, 60, 90))
        canvas.line([(x, y + h - 8), (x + w, y + h - 8)], fill=WHITE, width=2)
    elif kind == "court":
        canvas.rectangle([x + 6, y + 8, x + w - 6, y + 16], fill=WHITE)
        for i in range(4):
            px = x + 10 + i * (w - 20) / 4
            canvas.rectangle([px, y + 18, px + 5, y + h - 14], fill=WHITE)
        canvas.rectangle([x + 4, y + h - 14, x + w - 4, y + h - 8], fill=WHITE)
    elif kind == "chess":
        s = min(w, h) / 4
        for r in range(4):
            for c in range(4):
                if (r + c) % 2 == 0:
                    canvas.rectangle([x + c * s, y + r * s, x + (c + 1) * s,
                                      y + (r + 1) * s], fill=(40, 40, 44))
        canvas.ellipse([x + s * 1.2, y + s * 0.9, x + s * 1.9, y + s * 1.6],
                       fill=WHITE, outline=DARK, width=2)
        canvas.ellipse([x + s * 2.4, y + s * 2.2, x + s * 3.1, y + s * 2.9],
                       fill=(40, 40, 44), outline=WHITE, width=2)
    elif kind == "rain":
        canvas.ellipse([x + 8, y + 8, x + 30, y + 26], fill=(200, 205, 210))
        canvas.ellipse([x + 22, y + 4, x + 46, y + 24], fill=(220, 224, 228))
        canvas.ellipse([x + 36, y + 10, x + w - 8, y + 28], fill=(200, 205, 210))
        for i in range(4):
            rx = x + 12 + i * 11
            canvas.line([(rx, y + 32), (rx - 3, y + 44)], fill=(150, 190, 230), width=2)
        canvas.polygon([(x + 8, y + h - 6), (x + 20, y + h - 20), (x + 32, y + h - 6)],
                       fill=(190, 180, 160))
        canvas.polygon([(x + w - 34, y + h - 6), (x + w - 22, y + h - 22),
                        (x + w - 10, y + h - 6)], fill=(190, 180, 160))
    elif kind == "globe":
        canvas.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], outline=WHITE, width=3)
        canvas.ellipse([cx - 9, cy - 20, cx + 9, cy + 20], outline=WHITE, width=2)
        canvas.line([(cx - 20, cy), (cx + 20, cy)], fill=WHITE, width=2)
        canvas.arc([cx - 20, cy - 10, cx + 20, cy + 10], 200, 340, fill=WHITE, width=2)
    elif kind == "plane":
        canvas.polygon([(x + 8, cy - 4), (x + w - 14, cy - 10), (x + w - 6, cy - 2),
                        (x + w - 14, cy + 2), (x + 8, cy + 4)], fill=WHITE)
        canvas.polygon([(cx - 2, cy - 4), (cx + 6, cy - 18), (cx + 12, cy - 4)],
                       fill=WHITE)
        canvas.line([(x + 6, y + h - 8), (x + w - 6, y + h - 8)], fill=WHITE, width=2)
        for i in range(3):
            canvas.line([(x + 10 + i * 14, y + h - 14), (x + 14 + i * 14, y + h - 10)],
                        fill=WHITE, width=2)
    elif kind == "medal":
        canvas.ellipse([cx - 14, cy - 16, cx + 14, cy + 12], outline=WHITE, width=3)
        canvas.ellipse([cx - 8, cy - 10, cx + 8, cy + 6], fill=(255, 210, 80))
        canvas.text((cx - 4, cy - 9), "1", font=load_font(SANS_BOLD, 13), fill=DARK)
        canvas.polygon([(cx - 8, cy + 12), (cx - 2, cy + 26), (cx + 2, cy + 12)],
                       fill=(200, 60, 50))
        canvas.polygon([(cx + 2, cy + 12), (cx + 8, cy + 26), (cx + 12, cy + 12)],
                       fill=(40, 90, 160))
    elif kind == "bank":
        canvas.polygon([(x + 6, y + 14), (cx, y + 4), (x + w - 6, y + 14)], fill=WHITE)
        for i in range(3):
            px = x + 12 + i * (w - 24) / 3
            canvas.rectangle([px, y + 18, px + 5, y + h - 10], fill=WHITE)
        canvas.rectangle([x + 6, y + h - 10, x + w - 6, y + h - 6], fill=WHITE)
        canvas.text((cx - 7, y + h - 26), "%", font=load_font(SANS_BOLD, 12), fill=WHITE)
    elif kind == "jet":
        canvas.polygon([(x + 8, cy - 3), (x + w - 16, cy - 8), (x + w - 6, cy - 1),
                        (x + w - 16, cy + 4), (x + 8, cy + 3)], fill=WHITE)
        canvas.polygon([(cx - 4, cy - 3), (cx + 4, cy - 18), (cx + 10, cy - 3)],
                       fill=WHITE)
        canvas.polygon([(cx + 2, cy + 3), (cx + 8, cy + 16), (cx + 14, cy + 3)],
                       fill=WHITE)
        canvas.line([(x + 6, cy), (x - 2, cy)], fill=(255, 150, 60), width=3)
        canvas.line([(x, cy - 2), (x - 6, cy - 4)], fill=(255, 200, 90), width=2)
        canvas.ellipse([x + w - 26, cy - 5, x + w - 14, cy + 1], fill=(140, 200, 240))
    elif kind == "ballot":
        canvas.rectangle([x + 10, y + h * 0.42, x + w - 10, y + h - 8],
                         fill=(235, 228, 210))
        canvas.polygon([(x + 6, y + h * 0.42), (cx, y + h * 0.30),
                        (x + w - 6, y + h * 0.42)], fill=(200, 60, 50))
        canvas.rectangle([cx - 8, y + h * 0.36, cx + 8, y + h * 0.44], fill=DARK)
        canvas.ellipse([cx - 7, y + 6, cx + 7, y + 20], fill=WHITE,
                       outline=(200, 200, 200), width=1)
        canvas.text((cx - 5, y + h - 24), "\u2713", font=load_font(SANS_BOLD, 14),
                    fill=(30, 90, 60))
    elif kind == "missile":
        canvas.line([(x + 10, y + h - 8), (x + w - 18, y + 12)], fill=WHITE, width=3)
        canvas.line([(x + 10, y + h - 8), (x + w - 26, y + 20)], fill=(255, 200, 90),
                    width=2)
        for i in range(6):
            a = i * math.pi / 3
            bx, by = x + w - 16, y + 12
            canvas.line([(bx, by), (bx + 9 * math.cos(a), by + 9 * math.sin(a))],
                        fill=(255, 220, 120), width=2)
        canvas.ellipse([x + w - 21, y + 7, x + w - 11, y + 17], fill=(255, 240, 160))
    elif kind == "fire":
        canvas.rectangle([x + 8, y + h * 0.45, x + w - 8, y + h - 6], fill=(40, 40, 44))
        canvas.ellipse([x + 12, y + h * 0.50, x + w - 12, y + h - 10], fill=(20, 20, 24))
        canvas.polygon([(cx - 12, y + h * 0.42), (cx - 4, y + h * 0.10),
                        (cx + 2, y + h * 0.34), (cx + 8, y + h * 0.06),
                        (cx + 14, y + h * 0.42)], fill=(255, 170, 40))
        canvas.polygon([(cx - 6, y + h * 0.42), (cx, y + h * 0.24),
                        (cx + 6, y + h * 0.42)], fill=(255, 230, 120))


# ------------------------------------------------------------------ world map
# Coarse continent outlines (lon, lat), drawn as a dotted land map.
LAND = [
    # North America
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 80), (-85, 70),
     (-75, 73), (-60, 60), (-55, 47), (-65, 45), (-75, 35), (-80, 26),
     (-85, 20), (-90, 15), (-95, 16), (-105, 20), (-115, 28), (-125, 40),
     (-125, 49), (-140, 60), (-165, 60)],
    # South America
    [(-80, 10), (-75, 5), (-70, 0), (-60, -10), (-50, -5), (-40, -20),
     (-50, -30), (-60, -40), (-70, -50), (-75, -40), (-75, -20), (-80, -5)],
    # Europe
    [(-10, 36), (-5, 44), (-2, 49), (0, 51), (5, 53), (8, 57), (10, 59),
     (18, 56), (20, 60), (25, 65), (30, 70), (40, 68), (45, 60), (40, 50),
     (35, 45), (28, 41), (23, 36), (15, 38), (10, 37), (0, 36)],
    # Africa
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28),
     (40, 15), (48, 11), (51, 10), (45, 0), (40, -10), (35, -20), (30, -30),
     (20, -35), (15, -30), (12, -18), (13, -10), (9, 4), (-8, 5), (-15, 11)],
    # Asia
    [(40, 70), (60, 70), (80, 73), (100, 76), (120, 73), (140, 72),
     (160, 70), (178, 66), (170, 60), (160, 55), (150, 60), (140, 50),
     (135, 43), (130, 38), (127, 35), (120, 30), (110, 20), (105, 10),
     (100, 8), (95, 15), (90, 22), (85, 20), (80, 8), (75, 8), (70, 20),
     (60, 25), (55, 26), (50, 29), (48, 30), (43, 35), (40, 40), (40, 45),
     (40, 55), (45, 60)],
    # Australia
    [(113, -22), (114, -30), (120, -34), (130, -32), (140, -38), (150, -37),
     (153, -27), (146, -19), (142, -11), (136, -12), (132, -12), (126, -14),
     (122, -17), (114, -21)],
]


def point_in_poly(lon, lat, poly):
    """Ray casting; True when (lon, lat) lies inside the polygon."""
    inside_flag = False
    prev = poly[-1]
    for cur in poly:
        if (cur[1] > lat) != (prev[1] > lat):
            x_cross = (prev[0] - cur[0]) * (lat - cur[1]) / (prev[1] - cur[1]) + cur[0]
            if lon < x_cross:
                inside_flag = not inside_flag
        prev = cur
    return inside_flag


def is_land(lon, lat):
    return any(point_in_poly(lon, lat, p) for p in LAND)


# ------------------------------------------------------------------ compose
def compose():
    img = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    d = ImageDraw.Draw(img)
    y = 20

    # masthead
    _, kicker_font = fit_single(d, KICKER, SANS_BOLD, 15, CONTENT_W)
    d.text((MARGIN, y), KICKER, font=kicker_font, fill=CRIMSON)
    y += 22
    date_txt, date_font = fit_single(d, DATE_LINE, SERIF_BOLD, 62, CONTENT_W, floor=30)
    d.text((MARGIN, y), date_txt, font=date_font, fill=NAVY)
    y += int(date_font.size * 1.05) + 4
    sub_lines, sub_font = fit_text(d, SUBHEAD, SANS_BOLD, 16, CONTENT_W, 1)
    draw_lines(d, MARGIN, y, CONTENT_W, sub_lines, sub_font, CRIMSON)
    y += 24
    d.line([(MARGIN, y), (MARGIN + CONTENT_W, y)], fill=NAVY, width=3)
    y += 8

    # KPI strip
    kpi_txt, kpi_font = fit_single(d, KPI_LINE, SANS_BOLD, 13, CONTENT_W)
    d.rectangle([MARGIN, y, MARGIN + CONTENT_W, y + 24], fill=NAVY)
    tw = d.textlength(kpi_txt, font=kpi_font)
    d.text((MARGIN + (CONTENT_W - tw) / 2, y + 5), kpi_txt, font=kpi_font, fill=WHITE)
    y += 32

    # lead 1: full width, crimson band, art on the right
    lead_h = 138
    d.rectangle([MARGIN, y, MARGIN + CONTENT_W, y + lead_h], fill=CRIMSON)
    first = TOP_STORIES[0]
    draw_art(d, first["art"], MARGIN + CONTENT_W - 132, y + 10, 122, lead_h - 20)
    text_w = CONTENT_W - 160
    tag_lines, tag_font = fit_text(d, first["tag"], SANS_BOLD, 13, text_w, 1)
    draw_lines(d, MARGIN + 14, y + 10, text_w, tag_lines, tag_font, GOLD)
    head_lines, head_font = fit_text(d, first["head"], SANS_BOLD, 30, text_w, 2)
    draw_lines(d, MARGIN + 14, y + 30, text_w, head_lines, head_font, WHITE,
               leading=int(head_font.size * 1.08))
    deck_lines, deck_font = fit_text(d, first["deck"], SANS_REG, 14, text_w, 2)
    draw_lines(d, MARGIN + 14, y + 30 + len(head_lines) * int(head_font.size * 1.08) + 6,
               text_w, deck_lines, deck_font, (255, 235, 235), leading=17)
    y += lead_h + 8

    # leads 2 and 3: two columns, art beside the headline
    col_w = (CONTENT_W - 12) // 2
    second_h = 148
    for i, story in enumerate(TOP_STORIES[1:]):
        x0 = MARGIN + i * (col_w + 12)
        d.rectangle([x0, y, x0 + col_w, y + second_h], fill=CARD,
                    outline=HAIRLINE, width=1)
        d.rectangle([x0, y, x0 + col_w, y + 26], fill=NAVY)
        tag_lines, tag_font = fit_text(d, story["tag"], SANS_BOLD, 13, col_w - 16, 1)
        draw_lines(d, x0 + 8, y + 6, col_w - 16, tag_lines, tag_font, GOLD)
        art_size = 74
        draw_art(d, story["art"], x0 + 8, y + 34, art_size, art_size)
        tx = x0 + 8 + art_size + 10
        tw2 = col_w - 8 - art_size - 10 - 8
        head_lines, head_font = fit_text(d, story["head"], SANS_BOLD, 21, tw2, 3)
        draw_lines(d, tx, y + 34, tw2, head_lines, head_font, INK,
                   leading=int(head_font.size * 1.08))
        deck_lines, deck_font = fit_text(d, story["deck"], SANS_REG, 12, col_w - 16, 2)
        draw_lines(d, x0 + 8, y + 34 + art_size + 6, col_w - 16, deck_lines,
                   deck_font, (70, 70, 74), leading=15)
    y += second_h + 8

    # twelve small panels: four rows of three
    panel_w = (CONTENT_W - 22) // 3
    panel_h = 78
    for row in range(4):
        for col in range(3):
            p = PANEL_STORIES[row * 3 + col]
            x0 = MARGIN + col * (panel_w + 11)
            y0 = y + row * (panel_h + 6)
            d.rectangle([x0, y0, x0 + panel_w, y0 + panel_h], fill=CARD,
                        outline=HAIRLINE, width=1)
            draw_art(d, p["art"], x0 + 6, y0 + 6, 62, 62)
            tx = x0 + 74
            tw3 = panel_w - 74 - 8
            tag_lines, tag_font = fit_text(d, p["tag"], SANS_BOLD, 11, tw3, 1)
            yy = draw_lines(d, tx, y0 + 5, tw3, tag_lines, tag_font, CRIMSON)
            head_lines, head_font = fit_text(d, p["head"], SANS_BOLD, 14, tw3, 2)
            yy = draw_lines(d, tx, yy + 1, tw3, head_lines, head_font, INK,
                            leading=int(head_font.size * 1.1))
            deck_lines, deck_font = fit_text(d, p["deck"], SANS_REG, 10, tw3, 2)
            draw_lines(d, tx, yy + 1, tw3, deck_lines, deck_font, (80, 80, 84),
                       leading=12)
    y += 4 * panel_h + 3 * 6 + 8

    # DATE CHECK strip
    check_txt, check_font = fit_single(d, DATE_CHECK_LINE, SANS_BOLD, 11, CONTENT_W)
    d.rectangle([MARGIN, y, MARGIN + CONTENT_W, y + 24], fill=(255, 240, 180),
                outline=(200, 170, 60), width=1)
    d.text((MARGIN + 8, y + 6), check_txt, font=check_font, fill=(90, 60, 0))
    y += 32

    # bottom band: dotted map (left) + digest (right)
    band_top = y
    band_h = PAGE_H - 26 - band_top
    map_w = 396
    d.rectangle([MARGIN, band_top, MARGIN + map_w, band_top + band_h], fill=MAP_PAPER,
                outline=HAIRLINE, width=1)
    map_title, map_font = fit_single(
        d, "WHERE IT HAPPENED — 15 PICTURED STORIES, NUMBERED", SANS_BOLD, 11, map_w - 16)
    d.text((MARGIN + 8, band_top + 6), map_title, font=map_font, fill=NAVY)
    mx0, my0 = MARGIN + 8, band_top + 26
    mw2, mh2 = map_w - 16, band_h - 34
    step = 7
    for gx in range(-180, 181, step):
        for gy in range(-58, 85, step):
            if is_land(gx, gy):
                px = mx0 + (gx + 180) / 360 * mw2
                py = my0 + (84 - gy) / 142 * mh2
                d.ellipse([px - 1.4, py - 1.4, px + 1.4, py + 1.4], fill=MAP_INK)
    num_font = load_font(SANS_BOLD, 7)
    for story in TOP_STORIES + PANEL_STORIES:
        px = mx0 + (story["lon"] + 180) / 360 * mw2
        py = my0 + (84 - story["lat"]) / 142 * mh2
        d.ellipse([px - 4.5, py - 4.5, px + 4.5, py + 4.5], fill=CRIMSON,
                  outline=WHITE, width=1)
        num = str(story["no"])
        tw = d.textlength(num, font=num_font)
        d.text((px - tw / 2, py - 3.5), num, font=num_font, fill=WHITE)

    # digest, two columns
    dx = MARGIN + map_w + 12
    dw = PAGE_W - MARGIN - dx
    d.rectangle([dx, band_top, dx + dw, band_top + band_h], fill=CARD,
                outline=HAIRLINE, width=1)
    digest_title, digest_font = fit_single(d, "THE DAY IN BRIEF — 22 MORE STORIES",
                                           SANS_BOLD, 12, dw - 16)
    d.text((dx + 8, band_top + 6), digest_title, font=digest_font, fill=NAVY)
    col_w2 = (dw - 24) // 2
    for i, (item, src) in enumerate(BRIEF_ITEMS):
        col = 0 if i < 11 else 1
        row = i if i < 11 else i - 11
        ix = dx + 8 + col * (col_w2 + 8)
        iy = band_top + 26 + row * 12
        d.text((ix, iy), f"{i + 1}.", font=load_font(SANS_BOLD, 9), fill=CRIMSON)
        full = f"{item} — {src}"
        lines, line_font = fit_text(d, full, SANS_REG, 10, col_w2 - 20, 1)
        d.text((ix + 18, iy), lines[0] if lines else full, font=line_font, fill=INK)

    # footer
    foot_txt, foot_font = fit_single(d, FOOTER_LINE, SANS_REG, 10, CONTENT_W)
    d.text((MARGIN, PAGE_H - 18), foot_txt, font=foot_font, fill=MUTED)
    return img


def run():
    out = os.environ.get("MAKEFUN_DRAW_OUT", os.path.join(HERE, "entry.png"))
    img = compose()
    img.save(out, format="PNG", optimize=True)
    print(f"wrote {out} {img.size[0]}x{img.size[1]} {os.path.getsize(out)} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(run())

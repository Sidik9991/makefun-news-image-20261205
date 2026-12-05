#!/usr/bin/env python3
"""Draw the 5 December 2026 world-news broadsheet (1024x1024 PNG).

Fresh composition for news-image-20261205. Deterministic: no clock, no
random, no network. Reads only the DejaVu fonts shipped in assets/fonts/.
Writes entry.png next to this file (or to MAKEFUN_DRAW_OUT when set).

Layout (frozen atlas format): giant serif date masthead, KPI strip, three
large pictured leads, twelve small pictured panels, a DATE CHECK strip, a
pinned dotted world map beside a 22-line digest, footer sources line.
37 stories, 9 regions, 15 pictured. Text never fails the run: fit() shrinks
fonts until the text fits its box, and main() still exits 0 on warnings.
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
FDIR = os.path.join(ROOT, "assets", "fonts")
SYSF = "/usr/share/fonts/truetype/dejavu"


def font_path(name):
    p = os.path.join(FDIR, name)
    if os.path.exists(p):
        return p
    return os.path.join(SYSF, name)


SERIF_B = font_path("DejaVuSerif-Bold.ttf")
SERIF = font_path("DejaVuSerif.ttf")
SANS_B = font_path("DejaVuSans-Bold.ttf")
SANS = font_path("DejaVuSans.ttf")

W, H = 1024, 1024
PAPER = (247, 243, 234, 255)
INK = (24, 24, 28, 255)
NAVY = (18, 32, 64, 255)
RED = (178, 24, 28, 255)
GOLD = (176, 124, 0, 255)
MUTED = (96, 96, 100, 255)
PANEL_BG = (255, 255, 255, 255)
MAP_DOT = (120, 140, 165, 255)

WARNINGS = []


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, font, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit(draw, text, path, size, max_w, max_lines, min_size=7):
    """Shrink font until wrapped text fits width and line budget.

    Returns (lines, font). Never raises for ordinary text.
    """
    size = int(size)
    while size > min_size:
        f = F(path, size)
        lines = wrap(draw, text, f, max_w)
        if len(lines) <= max_lines and all(
            draw.textlength(ln, font=f) <= max_w for ln in lines
        ):
            return lines, f
        size -= 1
    f = F(path, min_size)
    lines = wrap(draw, text, f, max_w)[:max_lines]
    return lines, f


def fit_one(draw, text, path, size, max_w, min_size=10):
    """Shrink a single line until it fits max_w. Returns (text, font)."""
    size = int(size)
    while size > min_size:
        f = F(path, size)
        if draw.textlength(text, font=f) <= max_w:
            return text, f
        size -= 1
    return text, F(path, min_size)


def text_block(draw, x, y, w, lines, font, fill, leading=None, align="left"):
    """Draw lines; returns y just below the block."""
    lh = leading or int(font.size * 1.18)
    for ln in lines:
        if align == "center":
            tw = draw.textlength(ln, font=font)
            draw.text((x + (w - tw) / 2, y), ln, font=font, fill=fill)
        else:
            draw.text((x, y), ln, font=font, fill=fill)
        y += lh
    return y


# ---------------------------------------------------------------- content
DATE_LINE = "SATURDAY 5 DECEMBER 2026"
KICKER = "THE WORLD IN ONE DAY"
SUBHEAD = ("Reko Diq siege ends  ·  Fort Hood firing squad set for today  ·  "
           "Bitcoin flash-crashes below $42,000")
KPI = ("BTC LOW $41,666   ·   $3.6BN LIQUIDATED   ·   950+ RESCUED AT REKO DIQ   ·   "
       "1.15M GAMBIAN VOTERS   ·   $2.8BN UN HORN APPEAL   ·   CHESS 5.5-3.5")

LEADS = [
    dict(num=1, kicker="PAKISTAN  ·  BALOCHISTAN  ·  BREAKING",
         head="Reko Diq: army says siege over, 7 gunmen killed",
         line=("1,000+ evacuated; 8 captives killed, incl. 3 foreigners; the "
               "CM had said two dozen still held. — Reuters/ISPR"),
         scene="mine", lon=66.0, lat=29.0),
    dict(num=2, kicker="UNITED STATES  ·  TEXAS",
         head="Firing-squad execution set for today",
         line=("The Supreme Court cleared Nidal Hasan's 1 p.m. execution — "
               "the first by the US military since 1961. — AP"),
         scene="dawn", lon=-97.8, lat=31.1),
    dict(num=3, kicker="MARKETS  ·  CRYPTO",
         head="Bitcoin flash-crashes below $42,000",
         line=("Intraday low $41,666; $3.6bn liquidated in 24 hours as "
               "quantum fears rattle crypto. — Reuters"),
         scene="chart", lon=-87.6, lat=41.9),
]

PANELS = [
    dict(num=4, kicker="GULF  ·  STRAIT OF HORMUZ",
         head="US F-16 down near Hormuz; pilot rescued",
         line="Jet went down near the strait; pilot picked up by a drone boat; cause disputed. — AP",
         scene="jet", lon=56.5, lat=26.5),
    dict(num=5, kicker="GAMBIA", head="Gambia polls close; count under way",
         line="Barrow seeks a third term; 1.15m registered; marble ballots. — AFP",
         scene="ballot", lon=-16.6, lat=13.4),
    dict(num=6, kicker="SAUDI ARABIA", head="Houthi missile toward Riyadh downed",
         line="Missile and drone intercepted on their way to the capital. — Reuters",
         scene="missile", lon=46.7, lat=24.7),
    dict(num=7, kicker="CHINA", head="Fujian tunnel fire kills 26",
         line="Truck fire in a tunnel late Friday; first reported Saturday. — AP",
         scene="fire", lon=118.0, lat=26.0),
    dict(num=8, kicker="ASIA", head="Kim wraps up China visit",
         line="First state visit ends after talks with Xi in Beijing. — Reuters",
         scene="train", lon=116.4, lat=39.9),
    dict(num=9, kicker="USA", head="Bolton jailed for 6 months",
         line="Ex-Trump adviser sentenced over classified notes. — AP",
         scene="court", lon=-77.0, lat=38.9),
    dict(num=10, kicker="CHESS  ·  GENEVA", head="Sindarov still leads Gukesh 5.5–3.5",
         line="Game 9 drawn in 41 moves; Uzbek needs 2 points from 5. — Chess.com",
         scene="chess", lon=6.1, lat=46.2),
    dict(num=11, kicker="GAZA", head="Winter rain floods the tent camps",
         line="Torrential rain swamps displacement camps; disease fears rise. — Al Jazeera",
         scene="rain", lon=34.5, lat=31.5),
    dict(num=12, kicker="AFRICA", head="UN seeks $2.8bn for Horn of Africa",
         line="Appeal to tackle hunger and famine risk in the region. — UN",
         scene="globe", lon=45.3, lat=2.0),
    dict(num=13, kicker="VENEZUELA", head="González returns after exile",
         line="Exiled opposition leader back home after two years. — Reuters",
         scene="plane", lon=-66.9, lat=10.5),
    dict(num=14, kicker="NORWAY", head="Nobel chair ousted in 125-year first",
         line="Sitting Peace Prize chair denied a second term. — Reuters",
         scene="medal", lon=10.7, lat=59.9),
    dict(num=15, kicker="INDIA  ·  RBI", head="RBI lifts repo rate to 6%",
         line="50bp hike to tame inflation; growth forecast raised to 7.5%. — Reuters",
         scene="bank", lon=72.8, lat=19.1),
]

DIGEST = [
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

DATE_CHECK = ("DATE CHECK — left out (wrong day): Lebanon grenade · Sarov blast, "
              "5 killed · US jobs report · Papua unrest toll (all 4 Dec) · "
              "Estonia closure (30 Nov)")
FOOTER = ("Sources: Reuters · AP · AFP · BBC · Al Jazeera · UN/WMO · Chess.com — "
          "reported 5 Dec 2026. Full-day final edition.")

# ---------------------------------------------------------------- scenes
SCENE_BG = {
    "mine": (196, 58, 48), "dawn": (38, 52, 92), "chart": (24, 32, 44),
    "train": (24, 90, 120), "court": (70, 70, 78), "chess": (250, 244, 230),
    "rain": (60, 90, 120), "globe": (30, 90, 140), "embassy": (140, 60, 60),
    "sun": (220, 140, 30), "crowd": (90, 60, 120), "parliament": (150, 90, 30),
    "plane": (30, 110, 90), "medal": (176, 124, 0), "bank": (40, 80, 60),
    "jet": (38, 52, 92), "ballot": (30, 90, 60), "missile": (120, 50, 30),
    "fire": (200, 70, 20), "ship": (24, 60, 90),
}


def scene(draw, kind, x, y, w, h):
    """Small geometric pictogram for one story. Abstract shapes only."""
    bg = SCENE_BG.get(kind, (90, 90, 90))
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=bg)
    cx, cy = x + w / 2, y + h / 2
    white = (255, 255, 255, 255)
    dark = (30, 30, 34, 255)
    if kind == "mine":
        draw.polygon([(x + 4, y + h - 6), (x + w * 0.38, y + h * 0.30),
                      (x + w * 0.62, y + h - 6)], fill=(120, 30, 30))
        draw.polygon([(x + w * 0.45, y + h - 6), (x + w * 0.72, y + h * 0.42),
                      (x + w - 4, y + h - 6)], fill=(90, 22, 22))
        draw.polygon([(x + w * 0.38, y + h * 0.30), (x + w * 0.30, y + h * 0.44),
                      (x + w * 0.46, y + h * 0.44)], fill=white)
        draw.ellipse([x + w - 22, y + 5, x + w - 8, y + 19], fill=(255, 200, 40))
        draw.text((x + w - 18, y + 6), "!", font=F(SANS_B, 11), fill=dark)
    elif kind == "dawn":
        draw.ellipse([cx - 13, cy - 24, cx + 13, cy + 2], fill=(255, 170, 60))
        draw.ellipse([cx - 8, cy - 19, cx + 8, cy - 3], fill=(255, 220, 120))
        draw.rectangle([x + 4, y + h - 18, x + w - 4, y + h - 4], fill=(20, 24, 40))
        for i in range(5):
            bx = x + 6 + i * (w - 12) / 5
            draw.rectangle([bx, y + h - 26, bx + 8, y + h - 18], fill=(20, 24, 40))
            draw.rectangle([bx + 2, y + h - 24, bx + 6, y + h - 20],
                           fill=(255, 210, 90))
    elif kind == "chart":
        draw.line([(x + 8, y + h - 10), (x + w - 8, y + h - 10)], fill=white, width=2)
        draw.line([(x + 8, y + 8), (x + 8, y + h - 10)], fill=white, width=2)
        pts = [(x + 10, y + 12), (x + w * 0.3, y + 20), (x + w * 0.5, y + 16),
               (x + w * 0.7, y + h * 0.55), (x + w - 10, y + h - 16)]
        draw.line(pts, fill=(255, 90, 80), width=3)
        draw.ellipse([pts[-1][0] - 3, pts[-1][1] - 3, pts[-1][0] + 3, pts[-1][1] + 3],
                     fill=(255, 90, 80))
    elif kind == "train":
        draw.rectangle([x + 6, y + h * 0.30, x + w - 6, y + h * 0.72], fill=(230, 230, 230))
        draw.rectangle([x + 6, y + h * 0.30, x + w - 6, y + h * 0.42], fill=RED)
        for i in range(3):
            draw.rectangle([x + 12 + i * 14, y + h * 0.46, x + 22 + i * 14,
                            y + h * 0.60], fill=(40, 60, 90))
        draw.line([(x, y + h - 8), (x + w, y + h - 8)], fill=white, width=2)
    elif kind == "court":
        draw.rectangle([x + 6, y + 8, x + w - 6, y + 16], fill=white)
        for i in range(4):
            px = x + 10 + i * (w - 20) / 4
            draw.rectangle([px, y + 18, px + 5, y + h - 14], fill=white)
        draw.rectangle([x + 4, y + h - 14, x + w - 4, y + h - 8], fill=white)
    elif kind == "chess":
        s = min(w, h) / 4
        for r in range(4):
            for c in range(4):
                if (r + c) % 2 == 0:
                    draw.rectangle([x + c * s, y + r * s, x + (c + 1) * s,
                                    y + (r + 1) * s], fill=(40, 40, 44))
        draw.ellipse([x + s * 1.2, y + s * 0.9, x + s * 1.9, y + s * 1.6],
                     fill=(255, 255, 255), outline=dark, width=2)
        draw.ellipse([x + s * 2.4, y + s * 2.2, x + s * 3.1, y + s * 2.9],
                     fill=(40, 40, 44), outline=white, width=2)
    elif kind == "rain":
        draw.ellipse([x + 8, y + 8, x + 30, y + 26], fill=(200, 205, 210))
        draw.ellipse([x + 22, y + 4, x + 46, y + 24], fill=(220, 224, 228))
        draw.ellipse([x + 36, y + 10, x + w - 8, y + 28], fill=(200, 205, 210))
        for i in range(4):
            rx = x + 12 + i * 11
            draw.line([(rx, y + 32), (rx - 3, y + 44)], fill=(150, 190, 230), width=2)
        draw.polygon([(x + 8, y + h - 6), (x + 20, y + h - 20), (x + 32, y + h - 6)],
                     fill=(190, 180, 160))
        draw.polygon([(x + w - 34, y + h - 6), (x + w - 22, y + h - 22),
                      (x + w - 10, y + h - 6)], fill=(190, 180, 160))
    elif kind == "globe":
        draw.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], outline=white, width=3)
        draw.ellipse([cx - 9, cy - 20, cx + 9, cy + 20], outline=white, width=2)
        draw.line([(cx - 20, cy), (cx + 20, cy)], fill=white, width=2)
        draw.arc([cx - 20, cy - 10, cx + 20, cy + 10], 200, 340, fill=white, width=2)
    elif kind == "embassy":
        draw.rectangle([x + 10, y + 16, x + w - 10, y + h - 8], fill=(235, 228, 210))
        draw.polygon([(x + 6, y + 16), (cx, y + 4), (x + w - 6, y + 16)], fill=(200, 60, 50))
        for i in range(3):
            draw.rectangle([x + 14 + i * 12, y + 24, x + 22 + i * 12, y + 40],
                           fill=(60, 70, 90))
        draw.rectangle([cx - 5, y + 44, cx + 5, y + h - 8], fill=(60, 50, 40))
    elif kind == "sun":
        draw.ellipse([cx - 13, cy - 16, cx + 13, cy + 10], fill=(255, 220, 90))
        for i in range(8):
            a = i * math.pi / 4
            x1 = cx + 17 * math.cos(a)
            y1 = cy - 3 + 17 * math.sin(a)
            x2 = cx + 23 * math.cos(a)
            y2 = cy - 3 + 23 * math.sin(a)
            draw.line([(x1, y1), (x2, y2)], fill=(255, 220, 90), width=2)
        for i, wy in enumerate((h - 12, h - 7)):
            draw.arc([x + 6, y + wy - 5, x + w - 6, y + wy + 5], 0, 180,
                     fill=(170, 220, 250), width=2)
    elif kind == "crowd":
        for i, ox in enumerate((-14, 0, 14)):
            draw.ellipse([cx + ox - 6, cy - 14, cx + ox + 6, cy - 2], fill=white)
            draw.pieslice([cx + ox - 10, cy - 2, cx + ox + 10, cy + 16], 180, 360,
                          fill=white if i != 1 else (255, 200, 60))
    elif kind == "parliament":
        draw.ellipse([cx - 16, cy - 18, cx + 16, cy + 2], fill=(255, 255, 255))
        draw.rectangle([x + 6, y + h * 0.45, x + w - 6, y + h - 6], fill=(235, 225, 200))
        for i in range(4):
            px = x + 10 + i * (w - 20) / 4
            draw.rectangle([px, y + h * 0.52, px + 5, y + h - 10], fill=(120, 70, 20))
    elif kind == "plane":
        draw.polygon([(x + 8, cy - 4), (x + w - 14, cy - 10), (x + w - 6, cy - 2),
                      (x + w - 14, cy + 2), (x + 8, cy + 4)], fill=white)
        draw.polygon([(cx - 2, cy - 4), (cx + 6, cy - 18), (cx + 12, cy - 4)],
                     fill=white)
        draw.line([(x + 6, y + h - 8), (x + w - 6, y + h - 8)], fill=white, width=2)
        for i in range(3):
            draw.line([(x + 10 + i * 14, y + h - 14), (x + 14 + i * 14, y + h - 10)],
                      fill=white, width=2)
    elif kind == "medal":
        draw.ellipse([cx - 14, cy - 16, cx + 14, cy + 12], outline=white, width=3)
        draw.ellipse([cx - 8, cy - 10, cx + 8, cy + 6], fill=(255, 210, 80))
        draw.text((cx - 4, cy - 9), "1", font=F(SANS_B, 13), fill=dark)
        draw.polygon([(cx - 8, cy + 12), (cx - 2, cy + 26), (cx + 2, cy + 12)],
                     fill=(200, 60, 50))
        draw.polygon([(cx + 2, cy + 12), (cx + 8, cy + 26), (cx + 12, cy + 12)],
                     fill=(40, 90, 160))
    elif kind == "bank":
        draw.polygon([(x + 6, y + 14), (cx, y + 4), (x + w - 6, y + 14)], fill=white)
        for i in range(3):
            px = x + 12 + i * (w - 24) / 3
            draw.rectangle([px, y + 18, px + 5, y + h - 10], fill=white)
        draw.rectangle([x + 6, y + h - 10, x + w - 6, y + h - 6], fill=white)
        draw.text((cx - 7, y + h - 26), "%", font=F(SANS_B, 12), fill=white)
    elif kind == "jet":
        # swept-wing jet in flight, nose right
        draw.polygon([(x + 8, cy - 3), (x + w - 16, cy - 8), (x + w - 6, cy - 1),
                      (x + w - 16, cy + 4), (x + 8, cy + 3)], fill=white)
        draw.polygon([(cx - 4, cy - 3), (cx + 4, cy - 18), (cx + 10, cy - 3)],
                     fill=white)
        draw.polygon([(cx + 2, cy + 3), (cx + 8, cy + 16), (cx + 14, cy + 3)],
                     fill=white)
        draw.line([(x + 6, cy), (x - 2, cy)], fill=(255, 150, 60), width=3)
        draw.line([(x, cy - 2), (x - 6, cy - 4)], fill=(255, 200, 90), width=2)
        draw.ellipse([x + w - 26, cy - 5, x + w - 14, cy + 1], fill=(140, 200, 240))
    elif kind == "ballot":
        # ballot box with a marble dropping in
        draw.rectangle([x + 10, y + h * 0.42, x + w - 10, y + h - 8],
                       fill=(235, 228, 210))
        draw.polygon([(x + 6, y + h * 0.42), (cx, y + h * 0.30),
                      (x + w - 6, y + h * 0.42)], fill=(200, 60, 50))
        draw.rectangle([cx - 8, y + h * 0.36, cx + 8, y + h * 0.44], fill=dark)
        draw.ellipse([cx - 7, y + 6, cx + 7, y + 20], fill=(255, 255, 255),
                     outline=(200, 200, 200), width=1)
        draw.text((cx - 5, y + h - 24), "\u2713", font=F(SANS_B, 14), fill=(30, 90, 60))
    elif kind == "missile":
        # interceptor streak rising, burst at top right
        draw.line([(x + 10, y + h - 8), (x + w - 18, y + 12)], fill=white, width=3)
        draw.line([(x + 10, y + h - 8), (x + w - 26, y + 20)], fill=(255, 200, 90),
                  width=2)
        for i in range(6):
            a = i * math.pi / 3
            bx, by = x + w - 16, y + 12
            draw.line([(bx, by), (bx + 9 * math.cos(a), by + 9 * math.sin(a))],
                      fill=(255, 220, 120), width=2)
        draw.ellipse([x + w - 21, y + 7, x + w - 11, y + 17], fill=(255, 240, 160))
    elif kind == "fire":
        # flame over a tunnel mouth
        draw.rectangle([x + 8, y + h * 0.45, x + w - 8, y + h - 6], fill=(40, 40, 44))
        draw.ellipse([x + 12, y + h * 0.50, x + w - 12, y + h - 10], fill=(20, 20, 24))
        draw.polygon([(cx - 12, y + h * 0.42), (cx - 4, y + h * 0.10),
                      (cx + 2, y + h * 0.34), (cx + 8, y + h * 0.06),
                      (cx + 14, y + h * 0.42)], fill=(255, 170, 40))
        draw.polygon([(cx - 6, y + h * 0.42), (cx, y + h * 0.24),
                      (cx + 6, y + h * 0.42)], fill=(255, 230, 120))
    elif kind == "ship":
        # tanker hull with a smoke plume
        draw.polygon([(x + 6, y + h - 16), (x + w - 6, y + h - 16),
                      (x + w - 12, y + h - 6), (x + 12, y + h - 6)], fill=dark)
        draw.rectangle([x + 14, y + h - 24, x + w - 14, y + h - 16],
                       fill=(200, 60, 50))
        draw.rectangle([cx - 3, y + 14, cx + 3, y + h - 24], fill=white)
        for i in range(3):
            draw.ellipse([cx - 4 + i * 7, y + 4 + i * 2, cx + 4 + i * 7,
                          y + 12 + i * 2], fill=(220, 220, 220))


# ---------------------------------------------------------------- map
CONTINENTS = [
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


def inside(lon, lat, poly):
    """Ray-casting point-in-polygon."""
    n = len(poly)
    j = n - 1
    ok = False
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > lat) != (yj > lat):
            xint = (xj - xi) * (lat - yi) / (yj - yi) + xi
            if lon < xint:
                ok = not ok
        j = i
    return ok


def on_land(lon, lat):
    return any(inside(lon, lat, p) for p in CONTINENTS)

# ---------------------------------------------------------------- layout
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    MX = 18
    CW = W - 2 * MX

    # --- masthead
    y = 20
    _, kf = fit_one(d, KICKER, SANS_B, 15, CW)
    d.text((MX, y), KICKER, font=kf, fill=RED)
    y += 22
    date_txt, df = fit_one(d, DATE_LINE, SERIF_B, 62, CW, min_size=30)
    d.text((MX, y), date_txt, font=df, fill=NAVY)
    y += int(df.size * 1.05) + 4
    sub_lines, sf = fit(d, SUBHEAD, SANS_B, 16, CW, 1)
    text_block(d, MX, y, CW, sub_lines, sf, RED)
    y += 24
    d.line([(MX, y), (MX + CW, y)], fill=NAVY, width=3)
    y += 8

    # --- KPI strip
    kpi_txt, kpf = fit_one(d, KPI, SANS_B, 13, CW)
    d.rectangle([MX, y, MX + CW, y + 24], fill=NAVY)
    tw = d.textlength(kpi_txt, font=kpf)
    d.text((MX + (CW - tw) / 2, y + 5), kpi_txt, font=kpf, fill=(255, 255, 255))
    y += 32

    # --- lead 1 (full width, red band, scene right)
    lead_h = 138
    d.rectangle([MX, y, MX + CW, y + lead_h], fill=(178, 24, 28))
    L1 = LEADS[0]
    sx, sy, sw, sh = MX + CW - 132, y + 10, 122, lead_h - 20
    scene(d, L1["scene"], sx, sy, sw, sh)
    tx = MX + 14
    tw1 = sw - 0  # scene occupies right 132px
    k_lines, kf1 = fit(d, L1["kicker"], SANS_B, 13, CW - 160, 1)
    text_block(d, tx, y + 10, CW - 160, k_lines, kf1, (255, 210, 90))
    h_lines, hf = fit(d, L1["head"], SANS_B, 30, CW - 160, 2)
    text_block(d, tx, y + 30, CW - 160, h_lines, hf, (255, 255, 255),
               leading=int(hf.size * 1.08))
    ln_lines, lf = fit(d, L1["line"], SANS, 14, CW - 160, 2)
    text_block(d, tx, y + 30 + len(h_lines) * int(hf.size * 1.08) + 6,
               CW - 160, ln_lines, lf, (255, 235, 235), leading=17)
    y += lead_h + 8

    # --- leads 2 & 3 (two columns, each with a scene)
    col_w = (CW - 12) // 2
    lead2_h = 148
    for i, L in enumerate(LEADS[1:]):
        x0 = MX + i * (col_w + 12)
        d.rectangle([x0, y, x0 + col_w, y + lead2_h], fill=PANEL_BG,
                    outline=(200, 196, 188), width=1)
        d.rectangle([x0, y, x0 + col_w, y + 26], fill=NAVY)
        k_lines, kf2 = fit(d, L["kicker"], SANS_B, 13, col_w - 16, 1)
        text_block(d, x0 + 8, y + 6, col_w - 16, k_lines, kf2, (255, 210, 90))
        ssz = 74
        scene(d, L["scene"], x0 + 8, y + 34, ssz, ssz)
        tx2 = x0 + 8 + ssz + 10
        tw2 = col_w - 8 - ssz - 10 - 8
        h_lines, hf2 = fit(d, L["head"], SANS_B, 21, tw2, 3)
        yy = text_block(d, tx2, y + 34, tw2, h_lines, hf2, INK,
                        leading=int(hf2.size * 1.08))
        ln_lines, lf2 = fit(d, L["line"], SANS, 12, col_w - 16, 2)
        text_block(d, x0 + 8, y + 34 + ssz + 6, col_w - 16, ln_lines, lf2,
                   (70, 70, 74), leading=15)
    y += lead2_h + 8

    # --- 12 small panels: 4 rows x 3 cols
    pw = (CW - 22) // 3
    ph = 78
    for r in range(4):
        for c in range(3):
            p = PANELS[r * 3 + c]
            x0 = MX + c * (pw + 11)
            y0 = y + r * (ph + 6)
            d.rectangle([x0, y0, x0 + pw, y0 + ph], fill=PANEL_BG,
                        outline=(200, 196, 188), width=1)
            scene(d, p["scene"], x0 + 6, y0 + 6, 62, 62)
            tx3 = x0 + 74
            tw3 = pw - 74 - 8
            k_lines, kf3 = fit(d, p["kicker"], SANS_B, 11, tw3, 1)
            yy = text_block(d, tx3, y0 + 5, tw3, k_lines, kf3, RED)
            h_lines, hf3 = fit(d, p["head"], SANS_B, 14, tw3, 2)
            yy = text_block(d, tx3, yy + 1, tw3, h_lines, hf3, INK,
                            leading=int(hf3.size * 1.1))
            ln_lines, lf3 = fit(d, p["line"], SANS, 10, tw3, 2)
            text_block(d, tx3, yy + 1, tw3, ln_lines, lf3, (80, 80, 84),
                       leading=12)
    y += 4 * ph + 3 * 6 + 8

    # --- DATE CHECK strip
    dc_txt, dcf = fit_one(d, DATE_CHECK, SANS_B, 11, CW)
    d.rectangle([MX, y, MX + CW, y + 24], fill=(255, 240, 180),
                outline=(200, 170, 60), width=1)
    d.text((MX + 8, y + 6), dc_txt, font=dcf, fill=(90, 60, 0))
    y += 32

    # --- bottom band: dotted map (left) + digest (right)
    bot_top = y
    bot_h = H - 26 - bot_top
    map_w = 396
    d.rectangle([MX, bot_top, MX + map_w, bot_top + bot_h], fill=(232, 238, 245),
                outline=(200, 196, 188), width=1)
    mt, mf = fit_one(d, "WHERE IT HAPPENED — 15 PICTURED STORIES, NUMBERED",
                     SANS_B, 11, map_w - 16)
    d.text((MX + 8, bot_top + 6), mt, font=mf, fill=NAVY)
    map_x0, map_y0 = MX + 8, bot_top + 26
    map_w2, map_h2 = map_w - 16, bot_h - 34
    step = 7
    for gx in range(-180, 181, step):
        for gy in range(-58, 85, step):
            if on_land(gx, gy):
                px = map_x0 + (gx + 180) / 360 * map_w2
                py = map_y0 + (84 - gy) / 142 * map_h2
                d.ellipse([px - 1.4, py - 1.4, px + 1.4, py + 1.4], fill=MAP_DOT)
    all_pic = LEADS + PANELS
    nf = F(SANS_B, 7)
    for p in all_pic:
        px = map_x0 + (p["lon"] + 180) / 360 * map_w2
        py = map_y0 + (84 - p["lat"]) / 142 * map_h2
        d.ellipse([px - 4.5, py - 4.5, px + 4.5, py + 4.5], fill=RED,
                    outline=(255, 255, 255, 255), width=1)
        num = str(p["num"])
        tw = d.textlength(num, font=nf)
        d.text((px - tw / 2, py - 3.5), num, font=nf, fill=(255, 255, 255, 255))

    # digest, two columns
    dx = MX + map_w + 12
    dw = W - MX - dx
    d.rectangle([dx, bot_top, dx + dw, bot_top + bot_h], fill=PANEL_BG,
                outline=(200, 196, 188), width=1)
    dt, df2 = fit_one(d, "THE DAY IN BRIEF — 22 MORE STORIES", SANS_B, 12, dw - 16)
    d.text((dx + 8, bot_top + 6), dt, font=df2, fill=NAVY)
    col2_w = (dw - 24) // 2
    dgf = F(SANS, 10)
    lh = 12
    for i, (item, src) in enumerate(DIGEST):
        col = 0 if i < 11 else 1
        row = i if i < 11 else i - 11
        ix = dx + 8 + col * (col2_w + 8)
        iy = bot_top + 26 + row * lh
        bullet = f"{i + 1}."
        d.text((ix, iy), bullet, font=F(SANS_B, 9), fill=RED)
        full = f"{item} — {src}"
        lines, lf4 = fit(d, full, SANS, 10, col2_w - 20, 1)
        d.text((ix + 18, iy), lines[0] if lines else full, font=lf4, fill=INK)

    # --- footer
    fy = H - 22
    ft, ff = fit_one(d, FOOTER, SANS, 10, CW)
    d.text((MX, fy + 4), ft, font=ff, fill=MUTED)
    return img


def main():
    out = os.environ.get("MAKEFUN_DRAW_OUT",
                         os.path.join(ROOT, "entry.png"))
    try:
        img = build()
    except Exception as exc:  # never fail the run on a draw error
        print(f"draw failed: {exc}", file=sys.stderr)
        raise
    img.save(out, format="PNG", optimize=True)
    print(f"wrote {out} {img.size[0]}x{img.size[1]} "
          f"{os.path.getsize(out)} bytes")
    if WARNINGS:
        for w in WARNINGS:
            print(f"warning: {w}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())

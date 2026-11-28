#!/usr/bin/env python3
"""Build the v3 entry image for make.fun news-image-20261127.

Newspaper front page: 46 stories, 11 regions, 18 fields — every one
happened or was first reported on Friday 27 November 2026.
Draws with PIL at build time only; the graded program (main.py) is
stdlib-only and merely copies entry.png to /output/entry.png.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 28
CW = W - 2 * MARGIN  # 968 content width

PAPER = (253, 252, 247)
INK = (18, 18, 18)
GREY = (110, 110, 105)
RULE = (40, 40, 40)
RED = (178, 28, 28)
CARD_BG = (255, 255, 255)
CARD_LINE = (60, 60, 60)
MAP_LAND = (206, 204, 192)
MAP_SEA = (238, 242, 245)

BADGE = {
    "OFFICIAL": (26, 122, 58),
    "REPORTED": (29, 78, 216),
    "ON RECORD": (180, 83, 9),
    "CLAIM": (185, 28, 28),
}

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    path = os.path.join(FONT_DIR, name)
    if os.path.exists(path):
        return ImageFont.truetype(path, size)
    return None


def serif_b(size):
    return font("DejaVuSerif-Bold.ttf", size) or font("DejaVuSans-Bold.ttf", size)


def serif(size):
    return font("DejaVuSerif.ttf", size) or font("DejaVuSans.ttf", size)


def serif_i(size):
    return font("DejaVuSerif-Italic.ttf", size) or serif(size)


def sans(size):
    return font("DejaVuSans.ttf", size)


def sans_b(size):
    return font("DejaVuSans-Bold.ttf", size) or font("DejaVuSans.ttf", size)


def wrap(d, text, f, width):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=f) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_font(d, text, fname, start, width, minimum=8):
    size = start
    while size > minimum:
        f = font(fname, size)
        if f is None:
            f = serif(size) if "Serif" in fname else sans(size)
        if d.textlength(text, font=f) <= width:
            return f
        size -= 1
    return font(fname, minimum) or sans(minimum)


# ---------------------------------------------------------------- data
# (place, badge, headline, summary, source, scene, field, region)
FEATURES = [
    ("GULF OF OMAN", "OFFICIAL",
     "US says it disabled a blockade runner",
     "CENTCOM: precision munitions hit the stern; propulsion disabled, "
     "crew unharmed.",
     "CENTCOM / Reuters", "ship", "war", "MIDDLE EAST"),
    ("BEIJING", "OFFICIAL",
     "Beijing's pledge sends Chinese shares soaring",
     "A consumption pledge lifts the CSI 300 by 4.2% — its best day in "
     "months.",
     "Reuters", "chart", "markets", "EAST ASIA"),
    ("WELLINGTON", "OFFICIAL",
     "Final count leaves Luxon one seat short",
     "The coalition holds 65 of 130 seats; Opportunity's seven MPs "
     "decide the government.",
     "Electoral Commission / Reuters", "hemicycle", "politics", "OCEANIA"),
    ("KYIV", "OFFICIAL",
     "Russian drones hit rail and power",
     "155 drones launched overnight; 110 downed, hits at 27 sites, six "
     "regions dark.",
     "Ukraine Air Force", "drones", "war", "E. EUROPE"),
    ("SEVERODVINSK", "OFFICIAL",
     "Putin commissions a Zircon-armed sub",
     "The nuclear sub Perm joins the navy, the first built to carry "
     "Zircon missiles.",
     "Kremlin / TASS", "sub", "defence", "E. EUROPE"),
    ("BERLIN", "OFFICIAL",
     "Germany's parliament backs a \u20ac556bn budget",
     "The Bundestag passes the 2027 budget 317\u2013260; defence jumps to "
     "\u20ac109.7bn.",
     "Reuters", "bundestag", "economy", "EUROPE"),
    ("MOMBASA", "OFFICIAL",
     "Starvation-cult pastor convicted in Kenya",
     "Paul Mackenzie is guilty of the manslaughter of 123 followers told "
     "to fast to death.",
     "Reuters", "gavel", "courts", "AFRICA"),
    ("OTTAWA", "OFFICIAL",
     "Canada's top court upholds most of Bill 21",
     "The Supreme Court backs Quebec's religious-symbols ban 6\u20131, "
     "but shields legislators.",
     "Supreme Court / AP", "courthouse", "courts", "N. AMERICA"),
    ("WORLD", "OFFICIAL",
     "Hunger set to deepen in 16 hotspots, UN says",
     "The UN's latest hunger outlook puts 16 hotspots on watch as "
     "conditions worsen.",
     "UN", "bowl", "aid", "WORLD"),
    ("GAZA CITY", "REPORTED",
     "Strike on Gaza MSF clinic kills 2 staff",
     "MSF calls it a direct hit on its clinic; two watchmen killed, its "
     "Gaza toll now 17.",
     "MSF / Reuters", "clinic", "war", "MIDDLE EAST"),
    ("NEW DELHI", "REPORTED",
     "India's cabinet backs a 50% bigger parliament",
     "The Lok Sabha would grow from 543 to up to 850 seats, with a 33% "
     "quota for women.",
     "Reuters", "dome", "politics", "SOUTH ASIA"),
    ("TOKYO", "OFFICIAL",
     "Malinin skates to a world-record 114.81",
     "The American beats Nathan Chen's 113.97 at the NHK Trophy and "
     "leads by 18.03 points.",
     "Reuters / ISU", "rink", "sport", "EAST ASIA"),
    ("MEXICO CITY", "ON RECORD",
     "Mexico protests a US tip line on cartels",
     "Sheinbaum files a formal complaint over the DEA's Sinaloa tip line "
     "as interference.",
     "Reuters", "flags", "diplomacy", "LATIN AMERICA"),
]

# (region, one-line item, field)
ALSO = [
    ("UK", "Benefits system offline", "cyber"),
    ("FRANCE", "Q3 output revised to \u22120.2%", "economy"),
    ("SPAIN", "Last rallies before vote", "politics"),
    ("SERBIA", "Students pick Sai\u010di\u0107", "politics"),
    ("NORWAY", "Norse Atlantic bankrupt", "aviation"),
    ("ST PETERSBURG", "45 drones downed", "war"),
    ("KYIV", "Zelenskyy rebukes Trump", "diplomacy"),
    ("BEIRUT", "Plan to keep UNIFIL at work", "diplomacy"),
    ("TAIZ", "Saudi strike kills 11 (CLAIM)", "war"),
    ("JERUSALEM", "Eisenkot: Likud stalls talks", "politics"),
    ("LUBERO", "Uganda to pull troops out", "war"),
    ("NAIROBI", "Obado gets 25 years", "courts"),
    ("JOHANNESBURG", "Mashaba elected mayor", "politics"),
    ("CONGO", "WHO updates Ebola guidance", "health"),
    ("ISLAMABAD", "Mecca pact rebukes Houthis", "diplomacy"),
    ("SRI LANKA", "Rating raised a notch", "markets"),
    ("TAIPEI", "30 Chinese aircraft near", "defence"),
    ("BEIJING", "Industrial profits +20.1%", "economy"),
    ("TOKYO", "Inflation 2.9%, Nikkei +2.11%", "economy"),
    ("MANILA", "Duterte rules out resigning", "politics"),
    ("BOGOR", "Mine search ends, 13 dead", "disaster"),
    ("DHAKA", "Garment clash, 400 shut", "labour"),
    ("CANBERRA", "Sanctions over Iran arson", "diplomacy"),
    ("BRISBANE", "Overton 5\u201312 routs Australia", "sport"),
    ("MELBOURNE", "North win AFLW title", "sport"),
    ("NEW YORK", "Dow's best week since 2022", "markets"),
    ("WASHINGTON", "Air Force cloud breach", "cyber"),
    ("CALIFORNIA", "OpenAI countersues Apple", "tech"),
    ("US", "Black Friday sales $9.7bn", "retail"),
    ("COSTA RICA", "UN: admit Albanians", "migration"),
    ("BRAZIL", "Jobless 5.1%, a record low", "labour"),
    ("BRAZIL", "Markets rally on Trabuco", "markets"),
    ("OIL", "Brent's first weekly gain", "energy"),
]

NUMBERS = [
    ("65 of 130", "NZ coalition seats"),
    ("+4.2%", "CSI 300, Beijing"),
    ("155", "drones launched at Ukraine"),
    ("\u20ac556bn", "Germany's 2027 budget"),
    ("16", "hunger hotspots, UN"),
    ("$9.7bn", "Black Friday online sales"),
    ("114.81", "Malinin's world record"),
    ("5.1%", "Brazil jobless, record low"),
]

LEFT_EARLIER = [
    ("EU budget summit fails", "Thu 26 Nov"),
    ("Thanksgiving storms, 800,000 out", "Thu 26 Nov"),
    ("Kuwait drone attack kills 2", "Thu 26 Nov"),
    ("Niger Sanam attack, 13 killed", "Thu 26 Nov"),
    ("FCC clears SpaceX 1m satellites", "Wed 25 Nov"),
    ("UK net migration 77,000", "Thu 26 Nov"),
    ("Depardieu to stand trial", "Thu 26 Nov"),
    ("Bangkok refinery blast, 9 hurt", "Thu 26 Nov"),
]
LEFT_FUTURE = [
    ("Taiwan local elections", "Sat 28 Nov"),
    ("Victoria state election", "Sat 28 Nov"),
    ("Spain's general election", "Sun 29 Nov"),
]

TICKER = ("06:00 UTC  Ukraine downs 110 of 155 drones   \u00b7   "
          "12:00 UTC  Brazil jobless 5.1%, a record low   \u00b7   "
          "WELLINGTON  NZ final count: Luxon one seat short   \u00b7   "
          "18:15 UTC  US announces the Pacific Archer disabled")

REGION_ORDER = ["EUROPE", "E. EUROPE", "MIDDLE EAST", "AFRICA",
                "SOUTH ASIA", "EAST ASIA", "SE ASIA", "OCEANIA",
                "N. AMERICA", "LATIN AMERICA", "WORLD"]


def region_counts():
    counts = {r: 0 for r in REGION_ORDER}
    for f in FEATURES:
        counts[f[7]] += 1
    region_of_also = {
        "UK": "EUROPE", "FRANCE": "EUROPE", "SPAIN": "EUROPE",
        "SERBIA": "EUROPE", "NORWAY": "EUROPE",
        "ST PETERSBURG": "E. EUROPE", "KYIV": "E. EUROPE",
        "BEIRUT": "MIDDLE EAST", "TAIZ": "MIDDLE EAST",
        "JERUSALEM": "MIDDLE EAST", "LUBERO": "AFRICA",
        "NAIROBI": "AFRICA", "JOHANNESBURG": "AFRICA",
        "CONGO": "AFRICA", "ISLAMABAD": "SOUTH ASIA",
        "SRI LANKA": "SOUTH ASIA", "TAIPEI": "EAST ASIA",
        "BEIJING": "EAST ASIA", "TOKYO": "EAST ASIA",
        "MANILA": "SE ASIA", "BOGOR": "SE ASIA", "DHAKA": "SE ASIA",
        "CANBERRA": "OCEANIA", "BRISBANE": "OCEANIA",
        "MELBOURNE": "OCEANIA", "NEW YORK": "N. AMERICA",
        "WASHINGTON": "N. AMERICA", "CALIFORNIA": "N. AMERICA",
        "US": "N. AMERICA", "COSTA RICA": "LATIN AMERICA",
        "BRAZIL": "LATIN AMERICA", "OIL": "WORLD",
    }
    for region, _text, _field in ALSO:
        counts[region_of_also[region]] += 1
    return counts


# ---------------------------------------------------------------- scenes
def scene_bg(d, box, sky, ground=None):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=sky)
    if ground:
        d.rectangle([x0, y1 - (y1 - y0) // 3, x1, y1], fill=ground)


def draw_scene(d, box, kind):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx, cy = x0 + w // 2, y0 + h // 2
    if kind == "ship":
        scene_bg(d, box, (198, 222, 235), (52, 96, 140))
        d.polygon([(x0 + 8, cy + 6), (x0 + w - 8, cy + 6),
                   (x0 + w - 20, cy + 26), (x0 + 20, cy + 26)],
                  fill=(28, 42, 58))
        d.rectangle([x0 + 18, cy - 12, x0 + 46, cy + 6], fill=(240, 240, 235))
        d.rectangle([x0 + 50, cy - 4, x0 + 62, cy + 6], fill=(200, 60, 50))
        bx, by = x0 + w - 14, cy - 2
        for dx, dy in [(0, -12), (9, -8), (12, 0), (9, 8), (0, 12),
                       (-9, 8), (-12, 0), (-9, -8)]:
            d.line([bx, by, bx + dx, by + dy], fill=(230, 140, 30), width=3)
        d.ellipse([bx - 5, by - 5, bx + 5, by + 5], fill=(255, 200, 60))
        for yy in (y1 - 14, y1 - 7):
            for xx in range(x0 + 4, x1 - 8, 14):
                d.arc([xx, yy, xx + 12, yy + 8], 180, 360,
                      fill=(255, 255, 255), width=2)
    elif kind == "chart":
        scene_bg(d, box, (235, 232, 220))
        base = y1 - 18
        for i, bh in enumerate([26, 40, 32, 48, 36, 44, 28]):
            bx = x0 + 6 + i * 11
            d.rectangle([bx, base - bh, bx + 9, base], fill=(120, 122, 128))
        d.rectangle([x0, base, x1, y1], fill=(90, 92, 98))
        pts = [(x0 + 8, cy + 22), (x0 + 26, cy + 8), (x0 + 42, cy + 12),
               (x0 + 60, cy - 8), (x0 + w - 10, cy - 26)]
        d.line(pts, fill=(178, 28, 28), width=4, joint="curve")
        d.polygon([(x0 + w - 18, cy - 28), (x0 + w - 6, cy - 28),
                   (x0 + w - 10, cy - 16)], fill=(178, 28, 28))
    elif kind == "hemicycle":
        scene_bg(d, box, (238, 236, 228))
        # seats in an arch: 3 rows, angles 180 -> 0 (left to right over top)
        total = 42
        for row in range(3):
            r = 34 - row * 9
            n = 14 - row
            for i in range(n):
                ang = 180.0 - i * (180.0 / max(n - 1, 1))
                px = cx + r * math.cos(math.radians(ang))
                py = (y0 + h - 16) - r * math.sin(math.radians(ang)) * 0.75
                idx = row * 14 + i
                col = (178, 28, 28) if idx < total // 2 else (150, 148, 140)
                d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=col)
        d.rectangle([x0 + 8, y1 - 14, x1 - 8, y1 - 6], fill=(90, 70, 50))
    elif kind == "drones":
        scene_bg(d, box, (38, 44, 66))
        for sx, sy in [(12, 10), (30, 22), (58, 8), (70, 26), (20, 34)]:
            d.ellipse([x0 + sx, y0 + sy, x0 + sx + 2, y0 + sy + 2],
                      fill=(255, 255, 255))
        for dx, dy, s in [(18, 30, 7), (44, 18, 9), (64, 40, 6), (30, 52, 6)]:
            px, py = x0 + dx, y0 + dy
            d.line([px - s, py, px + s, py], fill=(220, 220, 215), width=2)
            d.line([px, py - s, px, py + s], fill=(220, 220, 215), width=2)
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(255, 200, 60))
        d.line([cx + 18, y1 - 6, cx + 18, y1 - 44], fill=(180, 180, 175),
               width=3)
        d.line([cx + 6, y1 - 34, cx + 30, y1 - 34], fill=(180, 180, 175),
               width=2)
        d.line([cx + 10, y1 - 26, cx + 26, y1 - 26], fill=(180, 180, 175),
               width=2)
        d.line([cx + 18, y1 - 44, cx + 10, y1 - 30], fill=(180, 180, 175),
               width=2)
        d.line([cx + 18, y1 - 44, cx + 26, y1 - 30], fill=(180, 180, 175),
               width=2)
    elif kind == "sub":
        scene_bg(d, box, (30, 60, 96), (18, 42, 72))
        d.ellipse([x0 + 6, cy - 12, x0 + w - 6, cy + 12], fill=(40, 52, 66))
        d.rectangle([x0 + 30, cy - 20, x0 + 48, cy - 6], fill=(40, 52, 66))
        d.line([x0 + 38, cy - 28, x0 + 38, cy - 20], fill=(200, 200, 195),
               width=2)
        for mx in (x0 + 52, x0 + 60, x0 + 68):
            d.ellipse([mx, cy - 3, mx + 3, cy + 3], fill=(255, 200, 60))
        for yy in (y1 - 12, y1 - 5):
            for xx in range(x0 + 4, x1 - 8, 14):
                d.arc([xx, yy, xx + 12, yy + 8], 180, 360,
                      fill=(140, 180, 220), width=2)
    elif kind == "bundestag":
        scene_bg(d, box, (232, 228, 214))
        d.rectangle([x0 + 10, cy + 8, x1 - 10, y1 - 10], fill=(190, 182, 160))
        for i in range(5):
            bx = x0 + 16 + i * 13
            d.rectangle([bx, cy - 6, bx + 6, cy + 8], fill=(250, 248, 240))
        d.polygon([(x0 + 8, cy - 6), (cx, cy - 30), (x1 - 8, cy - 6)],
                  fill=(150, 140, 120))
        d.ellipse([cx - 12, cy - 30, cx + 12, cy - 8], fill=(120, 130, 140))
        d.text((cx, cy + 26), "\u20ac", font=serif_b(26), fill=(178, 28, 28),
               anchor="mm")
    elif kind == "gavel":
        scene_bg(d, box, (238, 232, 220))
        d.rectangle([x0 + 6, y1 - 26, x1 - 6, y1 - 8], fill=(120, 88, 56))
        d.line([cx - 16, cy - 18, cx + 16, cy + 6], fill=(90, 60, 30),
               width=5)
        d.rectangle([cx - 24, cy - 26, cx - 8, cy - 12], fill=(120, 80, 44))
        d.rectangle([cx + 8, cy - 2, cx + 24, cy + 12], fill=(120, 80, 44))
        d.rectangle([cx - 6, y1 - 34, cx + 14, y1 - 26], fill=(90, 60, 30))
    elif kind == "courthouse":
        scene_bg(d, box, (232, 234, 238))
        d.polygon([(x0 + 10, cy - 8), (cx, cy - 34), (x1 - 10, cy - 8)],
                  fill=(140, 140, 145))
        for i in range(4):
            bx = x0 + 16 + i * 15
            d.rectangle([bx, cy - 8, bx + 7, cy + 26], fill=(250, 250, 248))
        d.rectangle([x0 + 10, cy + 26, x1 - 10, y1 - 8], fill=(200, 200, 198))
        d.line([cx, cy + 34, cx, cy + 52], fill=(60, 60, 60), width=2)
        d.line([cx - 14, cy + 38, cx + 14, cy + 38], fill=(60, 60, 60),
               width=2)
        d.arc([cx - 20, cy + 38, cx - 8, cy + 50], 0, 180, fill=(60, 60, 60),
              width=2)
        d.arc([cx + 8, cy + 38, cx + 20, cy + 50], 0, 180, fill=(60, 60, 60),
              width=2)
    elif kind == "bowl":
        scene_bg(d, box, (240, 232, 214))
        for sx in (x0 + 16, x0 + 26, x0 + w - 26, x0 + w - 16):
            d.line([sx, y1 - 30, sx, y0 + 14], fill=(190, 160, 60), width=2)
            for k in range(4):
                yy = y0 + 18 + k * 9
                d.ellipse([sx - 4, yy, sx + 4, yy + 7], fill=(214, 178, 70))
        d.pieslice([cx - 26, cy - 2, cx + 26, cy + 34], 0, 180,
                   fill=(178, 60, 40))
        d.ellipse([cx - 26, cy - 8, cx + 26, cy + 4], fill=(220, 120, 80))
        d.arc([cx - 10, cy - 26, cx + 2, cy - 12], 180, 360,
              fill=(150, 150, 145), width=2)
        d.arc([cx + 2, cy - 30, cx + 14, cy - 16], 180, 360,
              fill=(150, 150, 145), width=2)
    elif kind == "clinic":
        scene_bg(d, box, (236, 238, 240))
        d.rectangle([x0 + 12, cy - 18, x1 - 12, y1 - 12], fill=(255, 255, 255),
                    outline=(120, 120, 120))
        d.rectangle([cx - 10, cy - 30, cx + 10, cy - 18], fill=(255, 255, 255),
                    outline=(120, 120, 120))
        d.rectangle([cx - 3, cy - 26, cx + 3, cy - 8], fill=(200, 30, 30))
        d.rectangle([cx - 9, cy - 21, cx + 9, cy - 15], fill=(200, 30, 30))
        for wx in (x0 + 20, x0 + 38, x0 + 56):
            d.rectangle([wx, cy + 2, wx + 10, cy + 14], fill=(150, 190, 220))
        d.rectangle([cx - 6, cy + 18, cx + 6, y1 - 12], fill=(90, 90, 95))
    elif kind == "dome":
        scene_bg(d, box, (236, 230, 216))
        d.rectangle([x0 + 10, cy + 10, x1 - 10, y1 - 8], fill=(196, 188, 164))
        for i in range(6):
            bx = x0 + 14 + i * 11
            d.rectangle([bx, cy - 4, bx + 5, cy + 10], fill=(252, 250, 242))
        d.pieslice([cx - 22, cy - 36, cx + 22, cy + 8], 180, 360,
                   fill=(150, 120, 80))
        d.rectangle([cx - 2, cy - 44, cx + 2, cy - 36], fill=(150, 120, 80))
    elif kind == "rink":
        scene_bg(d, box, (214, 230, 240))
        d.ellipse([x0 + 8, y1 - 34, x1 - 8, y1 - 6], outline=(255, 255, 255),
                  width=3)
        d.line([x0 + 8, y1 - 20, x1 - 8, y1 - 20], fill=(255, 255, 255),
               width=2)
        d.ellipse([cx - 5, cy - 34, cx + 5, cy - 24], fill=(30, 30, 40))
        d.line([cx, cy - 24, cx - 2, cy - 2], fill=(30, 30, 40), width=4)
        d.line([cx - 2, cy - 18, cx - 18, cy - 28], fill=(30, 30, 40),
               width=3)
        d.line([cx - 2, cy - 18, cx + 14, cy - 30], fill=(30, 30, 40),
               width=3)
        d.line([cx - 2, cy - 2, cx - 12, y1 - 24], fill=(30, 30, 40), width=4)
        d.line([cx - 2, cy - 2, cx + 12, y1 - 18], fill=(30, 30, 40), width=4)
        for sx, sy in [(x0 + 14, y0 + 12), (x0 + w - 16, y0 + 22)]:
            d.line([sx - 4, sy, sx + 4, sy], fill=(255, 200, 60), width=2)
            d.line([sx, sy - 4, sx, sy + 4], fill=(255, 200, 60), width=2)
    elif kind == "flags":
        scene_bg(d, box, (236, 234, 238))
        fx, fy = x0 + 12, y0 + 16
        d.rectangle([fx, fy, fx + 12, fy + 26], fill=(0, 104, 71))
        d.rectangle([fx + 12, fy, fx + 24, fy + 26], fill=(255, 255, 255))
        d.rectangle([fx + 24, fy, fx + 36, fy + 26], fill=(206, 17, 38))
        d.line([fx, fy, fx, y1 - 16], fill=(90, 90, 90), width=2)
        ux, uy = x0 + 46, y0 + 16
        for i in range(7):
            col = (178, 34, 52) if i % 2 == 0 else (255, 255, 255)
            d.rectangle([ux, uy + i * 4, ux + 30, uy + i * 4 + 4], fill=col)
        d.rectangle([ux, uy, ux + 13, uy + 16], fill=(40, 60, 120))
        for sx, sy in [(3, 3), (8, 8), (3, 12), (8, 3)]:
            d.ellipse([ux + sx, uy + sy, ux + sx + 2, uy + sy + 2],
                      fill=(255, 255, 255))
        d.line([ux, uy, ux, y1 - 16], fill=(90, 90, 90), width=2)
        d.arc([cx - 8, y1 - 34, cx + 8, y1 - 18], 0, 180, fill=(30, 30, 40),
              width=4)
        d.ellipse([cx - 10, y1 - 32, cx - 4, y1 - 26], fill=(30, 30, 40))
        d.ellipse([cx + 4, y1 - 32, cx + 10, y1 - 26], fill=(30, 30, 40))


# ---------------------------------------------------------------- map
def ll(mx, my, mw, mh, lon, lat):
    return (mx + (lon + 180.0) / 360.0 * mw,
            my + (75.0 - lat) / 130.0 * mh)


CONTINENTS = {
    "NA": [(-168, 66), (-140, 70), (-120, 72), (-95, 78), (-80, 73),
           (-60, 60), (-55, 47), (-70, 42), (-75, 35), (-80, 26),
           (-85, 20), (-95, 16), (-105, 20), (-120, 30), (-125, 48),
           (-140, 60)],
    "SA": [(-80, 10), (-60, 5), (-50, -5), (-40, -15), (-50, -30),
           (-60, -40), (-70, -50), (-73, -35), (-75, -20), (-80, -5)],
    "EU": [(-10, 36), (0, 50), (10, 55), (20, 60), (30, 70), (40, 68),
           (30, 55), (20, 45), (10, 40), (0, 38), (-10, 43)],
    "AF": [(-17, 15), (-10, 30), (10, 37), (20, 32), (30, 31), (35, 28),
           (43, 12), (51, 10), (48, -5), (40, -15), (35, -25), (28, -33),
           (18, -35), (12, -18), (9, 4), (-8, 5)],
    "AS": [(40, 68), (60, 70), (90, 75), (120, 73), (150, 70), (170, 66),
           (160, 60), (140, 50), (130, 40), (120, 30), (110, 20),
           (100, 10), (95, 5), (90, 15), (80, 10), (75, 20), (70, 25),
           (60, 25), (50, 30), (45, 35), (40, 40), (35, 45), (30, 55)],
    "OC": [(113, -22), (130, -12), (142, -11), (150, -22), (153, -27),
           (147, -39), (140, -38), (129, -32), (115, -35)],
}

PINS = [  # (number, lon, lat)
    (1, 57, 25), (2, 116, 40), (3, 175, -41), (4, 30, 50), (5, 40, 64),
    (6, 13, 52), (7, 40, -4), (8, -76, 45), (10, 34, 31), (11, 77, 28),
    (12, 139, 35), (13, -99, 19),
]


def draw_map(d, box):
    mx, my, mx1, my1 = box
    mw, mh = mx1 - mx, my1 - my
    d.rectangle(box, fill=MAP_SEA, outline=CARD_LINE)
    for pts in CONTINENTS.values():
        poly = [ll(mx, my, mw, mh, lon, lat) for lon, lat in pts]
        d.polygon(poly, fill=MAP_LAND, outline=(120, 118, 108))
    f = sans_b(9)
    for num, lon, lat in PINS:
        px, py = ll(mx, my, mw, mh, lon, lat)
        px = min(max(px, mx + 8), mx1 - 8)
        py = min(max(py, my + 8), my1 - 8)
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED,
                  outline=(255, 255, 255), width=1)
        d.text((px, py), str(num), font=f, fill=(255, 255, 255), anchor="mm")


# ---------------------------------------------------------------- page
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    counts = region_counts()
    total = len(FEATURES) + len(ALSO)
    fields = {f[6] for f in FEATURES} | {a[2] for a in ALSO}
    strip = (f"{total} STORIES \u00b7 {len(REGION_ORDER)} REGIONS \u00b7 "
             f"{len(fields)} FIELDS \u00b7 EVERY ONE FROM "
             f"FRIDAY 27 NOVEMBER 2026")

    # ---- header
    f_strip = fit_font(d, strip, "DejaVuSans-Bold.ttf", 12, CW)
    d.text((W // 2, 16), strip, font=f_strip, fill=INK, anchor="mm")
    d.line([MARGIN, 30, W - MARGIN, 30], fill=RULE, width=1)
    d.text((W // 2, 64), "Friday 27 November 2026", font=serif_b(52),
           fill=INK, anchor="mm")
    sub = ("US disables a blockade runner \u00b7 Beijing's pledge lifts "
           "shares \u00b7 Luxon left one seat short")
    f_sub = fit_font(d, sub, "DejaVuSerif-Italic.ttf", 18, CW)
    d.text((W // 2, 102), sub, font=f_sub, fill=RED, anchor="mm")

    # ---- region pills
    pills = [f"{r} {counts[r]}" for r in REGION_ORDER]
    f_pill = sans_b(10)
    widths = [d.textlength(p, font=f_pill) + 18 for p in pills]
    gap = 5
    while sum(widths) + gap * (len(pills) - 1) > CW and f_pill.size > 8:
        f_pill = sans_b(f_pill.size - 1)
        widths = [d.textlength(p, font=f_pill) + 18 for p in pills]
    x = MARGIN + (CW - (sum(widths) + gap * (len(pills) - 1))) // 2
    y_pill = 118
    for p, pw in zip(pills, widths):
        d.rounded_rectangle([x, y_pill, x + pw, y_pill + 20], radius=10,
                            outline=INK, width=1)
        d.text((x + pw // 2, y_pill + 10), p, font=f_pill, fill=INK,
               anchor="mm")
        x += pw + gap

    # ---- ticker
    ty0, ty1 = 148, 172
    d.rectangle([MARGIN, ty0, W - MARGIN, ty1], fill=INK)
    f_tick = fit_font(d, TICKER, "DejaVuSans.ttf", 12, CW - 16)
    d.text((W // 2, (ty0 + ty1) // 2), TICKER, font=f_tick,
           fill=(255, 255, 255), anchor="mm")

    # ---- feature grid
    grid_y = 180
    row_h, col_w, cgap, rgap = 108, 318, 7, 6
    col_x = [MARGIN + i * (col_w + cgap) for i in range(3)]
    f_place = sans_b(9)
    f_head = sans_b(13)
    f_sum = sans(10)
    f_src = sans(8)

    def feature_card(idx, fx, fy):
        place, badge, head, summ, src, scene, _fld, _reg = FEATURES[idx]
        d.rectangle([fx, fy, fx + col_w, fy + row_h], fill=CARD_BG,
                    outline=CARD_LINE)
        scene_box = (fx + 1, fy + 1, fx + 85, fy + row_h - 1)
        draw_scene(d, scene_box, scene)
        d.line([fx + 85, fy, fx + 85, fy + row_h], fill=CARD_LINE)
        tx = fx + 92
        tw = fx + col_w - 8 - tx
        d.text((tx, fy + 7), place, font=f_place, fill=INK)
        bw = d.textlength(badge, font=sans_b(8)) + 8
        bx = fx + col_w - 8 - bw
        d.rectangle([bx, fy + 5, bx + bw, fy + 17], fill=BADGE[badge])
        d.text((bx + bw // 2, fy + 11), badge, font=sans_b(8),
               fill=(255, 255, 255), anchor="mm")
        lines = wrap(d, head, f_head, tw)[:2]
        yy = fy + 24
        for ln in lines:
            d.text((tx, yy), ln, font=f_head, fill=INK)
            yy += 16
        slines = wrap(d, summ, f_sum, tw)[:2]
        for ln in slines:
            d.text((tx, yy), ln, font=f_sum, fill=(60, 60, 60))
            yy += 12
        d.text((tx, fy + row_h - 12), src, font=f_src, fill=GREY)

    for row in range(4):
        for col in range(3):
            idx = row * 3 + col
            feature_card(idx, col_x[col], grid_y + row * (row_h + rgap))

    # row 5: feature 13 + numbers sidebar
    fy5 = grid_y + 4 * (row_h + rgap)
    feature_card(12, col_x[0], fy5)
    nx0 = col_x[1]
    nx1 = col_x[2] + col_w
    d.rectangle([nx0, fy5, nx1, fy5 + row_h], fill=(250, 248, 238),
                outline=CARD_LINE)
    d.text((nx0 + 10, fy5 + 8), "THE DAY IN NUMBERS", font=sans_b(11),
           fill=INK)
    d.line([nx0 + 10, fy5 + 24, nx1 - 10, fy5 + 24], fill=RULE)
    cell_w = (nx1 - nx0 - 20) // 4
    f_num = sans_b(16)
    f_lab = sans(8)
    for i, (num, lab) in enumerate(NUMBERS):
        cx = nx0 + 10 + (i % 4) * cell_w
        cy = fy5 + 30 + (i // 4) * 40
        d.text((cx, cy), num, font=f_num, fill=RED)
        d.text((cx, cy + 19), lab, font=f_lab, fill=(60, 60, 60))

    # ---- bottom band: map + also list
    by0 = fy5 + row_h + 6
    map_box = (MARGIN, by0, MARGIN + 320, by0 + 124)
    draw_map(d, map_box)
    d.text((MARGIN, by0 + 128),
           "WHERE IT HAPPENED \u2014 pins 1\u201313 mark the features "
           "(9 \u00b7 hunger \u2014 worldwide).",
           font=sans(8), fill=GREY)

    ax0 = MARGIN + 336
    ax1 = W - MARGIN
    d.text((ax0, by0), "ALSO ON FRIDAY 27 NOVEMBER", font=sans_b(11),
           fill=INK)
    d.line([ax0, by0 + 16, ax1, by0 + 16], fill=RULE)
    also_cols = 3
    col_w2 = (ax1 - ax0) // also_cols
    f_also = sans(8)
    f_also_b = sans_b(8)
    rows = 11
    for i, (region, text, _fld) in enumerate(ALSO):
        col = i // rows
        row = i % rows
        ax = ax0 + col * col_w2
        ay = by0 + 22 + row * 10.5
        label = f"{region} \u00b7 "
        lw = d.textlength(label, font=f_also_b)
        d.text((ax, ay), label, font=f_also_b, fill=RED)
        words = text.split()
        item = text
        while (d.textlength(item, font=f_also) > col_w2 - lw - 4
               and len(words) > 1):
            words = words[:-1]
            item = " ".join(words) + " \u2026"
        d.text((ax + lw, ay), item, font=f_also, fill=INK)

    # ---- date check
    dy0 = by0 + 146
    d.line([MARGIN, dy0, W - MARGIN, dy0], fill=RULE, width=2)
    d.text((MARGIN, dy0 + 8), "DATE CHECK \u2014 WHAT WE LEFT OUT, AND WHY",
           font=sans_b(11), fill=INK)
    f_dc_h = sans_b(9)
    f_dc = sans(8)
    lx = MARGIN
    d.text((lx, dy0 + 26), "FROM AN EARLIER DAY", font=f_dc_h, fill=RED)
    for i, (what, when) in enumerate(LEFT_EARLIER):
        col = i // 4
        row = i % 4
        ax = lx + col * 250
        ay = dy0 + 42 + row * 10.5
        d.text((ax, ay), f"\u00d7 {what} \u2014 {when}", font=f_dc, fill=INK)
    rx = MARGIN + 520
    d.text((rx, dy0 + 26), "NOT YET HAPPENED", font=f_dc_h, fill=RED)
    for i, (what, when) in enumerate(LEFT_FUTURE):
        ay = dy0 + 42 + i * 10.5
        d.text((rx, ay), f"\u00d7 {what} \u2014 {when}", font=f_dc, fill=INK)

    # ---- legend + footer
    ly = dy0 + 88
    d.line([MARGIN, ly, W - MARGIN, ly], fill=RULE)
    legend = ("HOW SURE   \u25a0 OFFICIAL  an authority's own word or count"
              "   \u25a0 REPORTED  carried by named outlets"
              "   \u25a0 ON RECORD  a named person said it"
              "   \u25a0 CLAIM  one side's word, unverified")
    f_leg = fit_font(d, legend, "DejaVuSans.ttf", 10, CW)
    d.text((MARGIN, ly + 8), legend, font=f_leg, fill=INK)
    foot = ("Drawn scenes, not photographs.  \u00b7  All 46 stories happened "
            "or were first reported on Friday 27 November 2026.  \u00b7  "
            "Sources: Reuters, AP, IBGE, NZ Electoral Commission, CENTCOM, "
            "ISU, MSF.")
    f_foot = fit_font(d, foot, "DejaVuSans.ttf", 9, CW)
    d.text((W // 2, ly + 26), foot, font=f_foot, fill=GREY, anchor="mm")

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "entry.png")
    img.save(out, optimize=True)
    print("saved", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    build()

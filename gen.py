#!/usr/bin/env python3
"""news-26-b47-numbers — V45 layout. Render 1024x1024 front page, 50 stories.
Layout V45: masthead + DATE CHECK (2 lines) -> 3 hero BANDS stacked full-width
(art LEFT 25% / text MIDDLE 50% / stat bar RIGHT 25% vertical) -> cards 2x5
full-width -> map strip (12 pins) -> ALSO 3 columns -> timeline strip -> footer.
Build-time render only; main.py (stdlib) copies entry.png to MAKEFUN_OUTPUT_DIR.
"""
import hashlib, os, sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
FD = "/usr/share/fonts/truetype/dejavu/"

def F(sz, bold=False):
    return ImageFont.truetype(FD + ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"), sz)

def tw(text, font):
    return font.getbbox(text)[2]

def wrap(text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if tw(t, font) <= width or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines

def draw_lines(d, lines, x, y, font, color, leading):
    for ln in lines:
        d.text((x, y), ln, font=font, fill=color); y += leading
    return y

ALL_TEXT = []
def reg(s):
    ALL_TEXT.append(s); return s

# ---------------- DATA ----------------
HEROES = [
 dict(kicker=reg("HERO 1  •  NEW YORK  •  [C]"),
  headline=reg("MACY'S 100TH PARADE POSTPONED — FIRST TIME EVER FOR WEATHER"),
  deck=reg("Thanksgiving storm forces the centenary parade off Thursday; it returns Sat 28 Nov, 08:30 ET. Philadelphia's parade, the oldest in the US, also cancelled."),
  why=reg("WHY IT MATTERS: The first weather postponement in a century of America's most-watched parade shows how the holiday storm shut down the East Coast."),
  stats=[("100TH", "PARADE EDITION"), ("60 MPH", "PEAK GUSTS"), ("SAT 28 NOV", "BACK 08:30 ET")],
  art="balloon"),
 dict(kicker=reg("HERO 2  •  STRAIT OF HORMUZ  •  [CL]"),
  headline=reg("IRGC CLAIMS TANKERS HIT BY MINES IN STRAIT OF HORMUZ"),
  deck=reg("Tehran says two tankers exploded and burned after hitting mines north of Khasab; the claim is unverified. UKMTO confirms a blast near a tanker 50 nm west of Dubai; crew safe."),
  why=reg("WHY IT MATTERS: The claim drags the Iran war onto the world's key oil chokepoint on the day Gulf defences went on alert and oil jumped."),
  stats=[("2", "TANKERS CLAIMED HIT"), ("2M", "BARRELS ABOARD SUPERTANKER"), ("$93.8", "BRENT +0.9% THU")],
  art="tanker"),
 dict(kicker=reg("HERO 3  •  GLOBAL MARKETS  •  [C]"),
  headline=reg("TRUMP TARIFFS: MARKETS REBOUND AS NEW SALVO LOOKS MILDER THAN FEARED"),
  deck=reg("Europe and Asia climb after details show the levies on 14 partners will not stack on July tariffs. Wall Street shut for Thanksgiving; futures edge up."),
  why=reg("WHY IT MATTERS: The rebound signals investors read the tariff threat as negotiable, not a shock — the first market verdict on the biggest trade move of the year."),
  stats=[("+1.6%", "STOXX 600"), ("+0.4%", "MSCI WORLD"), ("20%", "TOP RATE: CHINA")],
  art="chart"),
]

CARDS = [
 ("GAZA", "[C]", reg("ISRAEL KILLS SENIOR HAMAS EDUCATION OFFICIAL"),
  reg("Air strike on a Deir al-Balah flat kills Khaled Abu Nada and his wife; 9 Palestinians dead overnight, the third night of strikes."),
  reg("9 KILLED OVERNIGHT")),
 ("KYIV", "[C]", reg("RUSSIAN MISSILE HITS KYIV MALL; 7 HURT"),
  reg("Ballistic strike on the Desnianskyi mall amid 113 drones; Ukraine hits Savasleyka airbase, damaging 5 jets."),
  reg("113 DRONES")),
 ("BOGOR", "[C]", reg("FLOODED ILLEGAL GOLD MINE: 13 DEAD, 13 MISSING"),
  reg("Miners trapped ~100m underground in Bogor after heavy rain; rescue teams battle floodwater at the illegal pit."),
  reg("100M UNDERGROUND")),
 ("JERUSALEM", "[C]", reg("JUDGE: DROP NETANYAHU BRIBERY CASE"),
  reg("Judge in the PM's corruption trial recommends dropping Case 4000, the only bribery charge he faces."),
  reg("CASE 4000")),
 ("PYONGYANG", "[C]", reg("KIM TOURS NUCLEAR PLANT, URGES TACTICAL NUKES"),
  reg("North Korea's leader visits a nuclear-material factory and pushes wider use of tactical nuclear weapons."),
  reg("TACTICAL NUKES")),
 ("WASHINGTON", "[CL]", reg("FCC CLEARS SPACEX 1M ORBITAL SATELLITES"),
  reg("First US authorisation for space-based data centres; the Starmind constellation will carry AI chips in orbit."),
  reg("APPROVED NOV 25")),
 ("LONDON", "[C]", reg("UK NET MIGRATION FALLS TO 77,000, LOWEST SINCE 1997"),
  reg("ONS figures for the year to June show the sharpest fall in decades, outside the pandemic years."),
  reg("YEAR TO JUNE 2026")),
 ("MOSCOW", "[C]", reg("RUSSIA APPROVES RECORD MILITARY BUDGET"),
  reg("Parliament signs off the biggest defence budget since the Soviet era as the war in Ukraine grinds on."),
  reg("RECORD BUDGET")),
 ("BANGKOK", "[C]", reg("BLAST AT BANGKOK OIL DEPOT HURTS 7"),
  reg("Explosion at a Bangkok oil depot injures seven and triggers evacuations; production units shut down."),
  reg("OUT IN 30 MIN")),
 ("COLOGNE", "[C]", reg("2 IRAQI SUSPECTS HELD OVER SYNAGOGUE ATTACK PLOT"),
  reg("German police arrest two men in Cologne and Heidelberg over a planned attack on a synagogue in late March."),
  reg("PLOT FOILED")),
]

ALSO = [reg(s) for s in [
 "Eisenkot seals first Israel coalition deal [C]",
 "Merz warns Russia aims beyond Ukraine [C]",
 "UK on alert over drone threat to air bases [C]",
 "Norse Atlantic halts flights, warns of collapse [C]",
 "Poundland enters administration; 11,000 jobs at risk [C]",
 "Malaysia sues Google for $146m over harmful posts [C]",
 "Kenya court halts US-backed Ebola facility [C]",
 "Belarus offers to fly Zelensky to Moscow; he refuses [C]",
 "Kushner calls Putin 'grandmaster of politics' [C]",
 "Estonia decides to shut its border [C]",
 "Copernicus: longest stretch above 2C warming [C]",
 "Nvidia halts AI server shipments to 4 nations [C]",
 "US Bitcoin funds hit record $4.94bn [C]",
 "Hernandez de Cos picked as next ECB chief [C]",
 "Iran drone kills 2 Italian technicians in Kuwait [C]",
 "Five European states buy 430 CV90 combat vehicles [C]",
 "Bank of Korea lifts rates to 3.25% [C]",
 "ESA images stadium-size crater from NASA DART hit [C]",
 "NFL: Bears beat Lions 39-35; Eagles beat Cowboys [C]",
 "Duran Duran guitarist Andy Taylor dies at 65 [C]",
 "Myanmar rejects parts of ICJ Rohingya ruling [C]",
 "Guinea-Bissau rulers delay elections to 2028 [C]",
 "Abrego Garcia lands in Spain after US case dropped [C]",
 "FAA halts Miami flights after FedEx jet overruns runway [C]",
 "Trump disputes Q3 GDP revised up to 4.3% [C]",
 "Storm cuts power to 900,000; 2,000+ flights delayed [C]",
 "Serbia calls presidential election for 27 Dec [C]",
 "SoftBank to invest $2bn in Intel [C]",
 "Army hunts for missing after Himalayan flood [C]",
 "Thai-Cambodia border fighting on hold after truce [C]",
 "US unveils citizenship test, H-1B visa changes [C]",
 "Ex-Indian MP Revanna jailed for life for rape [C]",
 "Trump announces Japan trade deal; Nikkei rallies [C]",
 "Houthis claim Ras Tanura hit; 4 drones downed, 25 Nov [CL]",
 "Turkey's central bank reserves fall $17bn [C]",
 "Mumbai marks 18th anniversary of 26/11 attacks [C]",
 "EPA: no airborne lead in Iowa after munitions blast [C]",
]]

TIMELINE = [reg(s) for s in [
 "10:00 ET — NYC WIND WARNING STARTS",
 "MORNING — EUROPE MARKETS REBOUND",
 "OVERNIGHT — KYIV MALL HIT; GAZA HIT",
 "EVENING — UK MIGRATION; RUSSIA BUDGET",
]]

# map pins: (label, lon, lat, label_x, label_y, dot_dx, dot_dy)
# label positions hand-placed so every dot is >=17px from every label box
PINS = [
 ("NEW YORK", -74.0, 40.7, 295, 757, 0, 0),
 ("WASHINGTON", -77.0, 38.9, 150, 802, -26, 20),
 ("LONDON", -0.1, 51.5, 400, 774, 0, 0),
 ("COLOGNE", 7.0, 50.9, 440, 792, 0, 0),
 ("KYIV", 30.5, 50.4, 556, 796, 0, 0),
 ("JERUSALEM", 35.2, 31.8, 630, 792, 0, 0),
 ("GAZA", 34.5, 31.5, 460, 808, -48, 28),
 ("KHASAB", 56.3, 26.2, 600, 744, 0, 0),
 ("RIYADH", 46.7, 24.6, 660, 744, 0, 0),
 ("BOGOR", 106.8, -6.6, 800, 800, 0, 0),
 ("BANGKOK", 100.5, 13.7, 725, 753, 0, 0),
 ("PYONGYANG", 125.7, 39.0, 846, 758, 0, 0),
]

# ---------------- STYLE ----------------
INK = (20, 20, 24); PAPER = (250, 247, 240); RED = (178, 34, 34)
DARK = (28, 32, 44); BLUE = (31, 68, 120); GOLD = (176, 128, 28)
SEA = (196, 216, 228); LAND = (214, 206, 178); GREY = (90, 90, 96)

def art_balloon(bw, bh):
    im = Image.new("RGB", (bw, bh), (58, 96, 140)); d = ImageDraw.Draw(im)
    for i in range(bh):  # sky gradient
        d.line([(0, i), (bw, i)], fill=(58 + i // 6, 96 + i // 8, 140 + i // 9))
    d.rectangle([0, bh - 26, bw, bh], fill=(40, 44, 58))  # street
    for bx in (8, 62, 190, 226):
        d.rectangle([bx, bh - 70, bx + 34, bh - 26], fill=(52, 56, 72))
        for wy in range(bh - 64, bh - 30, 10):
            for wx in range(bx + 4, bx + 30, 9):
                d.rectangle([wx, wy, wx + 4, wy + 5], fill=(250, 220, 120))
    d.ellipse([bw // 2 - 62, 12, bw // 2 + 62, 92], fill=(200, 40, 40))  # balloon
    d.ellipse([bw // 2 - 62, 12, bw // 2 + 62, 92], outline=(120, 20, 20), width=3)
    d.arc([bw // 2 - 62, 12, bw // 2 + 62, 92], 200, 340, fill=(255, 255, 255), width=3)
    d.line([(bw // 2 - 18, 92), (bw // 2 - 14, 108)], fill=(60, 30, 30), width=3)
    d.line([(bw // 2 + 18, 92), (bw // 2 + 14, 108)], fill=(60, 30, 30), width=3)
    d.rectangle([bw // 2 - 16, 106, bw // 2 + 16, 116], fill=(120, 84, 40))
    return im

def art_tanker(bw, bh):
    im = Image.new("RGB", (bw, bh), (24, 48, 74)); d = ImageDraw.Draw(im)
    for i in range(bh):
        d.line([(0, i), (bw, i)], fill=(24 + i // 8, 48 + i // 7, 74 + i // 9))
    d.ellipse([bw - 78, 8, bw - 18, 52], fill=(250, 170, 40))  # sun
    d.rectangle([0, bh - 46, bw, bh], fill=(16, 40, 66))  # sea
    for wx in range(0, bw, 26):
        d.line([(wx, bh - 30), (wx + 14, bh - 30)], fill=(90, 140, 180), width=2)
    d.polygon([(18, bh - 46), (30, bh - 78), (150, bh - 78), (168, bh - 46)], fill=(30, 30, 34))  # hull
    d.rectangle([52, bh - 104, 92, bh - 78], fill=(40, 40, 46))  # bridge
    d.polygon([(150, bh - 78), (196, bh - 78), (196, bh - 46), (168, bh - 46)], fill=(60, 30, 26))
    d.polygon([(196, bh - 78), (206, bh - 96), (214, bh - 78)], fill=(250, 120, 20))  # flame
    d.polygon([(206, bh - 84), (212, bh - 100), (218, bh - 84)], fill=(250, 200, 60))
    d.ellipse([222, bh - 108, 232, bh - 98], fill=(20, 20, 22))  # mine
    for a in range(8):
        import math
        x0 = 227 + 8 * math.cos(a * 0.785); y0 = bh - 103 + 8 * math.sin(a * 0.785)
        d.line([(227, bh - 103), (x0, y0)], fill=(20, 20, 22), width=2)
    return im

def art_chart(bw, bh):
    im = Image.new("RGB", (bw, bh), (18, 44, 30)); d = ImageDraw.Draw(im)
    for gy in range(20, bh - 10, 18):
        d.line([(8, gy), (bw - 8, gy)], fill=(40, 70, 52), width=1)
    pts = [(10, bh - 34), (52, bh - 52), (92, bh - 44), (132, bh - 66), (168, bh - 56), (206, bh - 84), (246, bh - 96)]
    d.line(pts, fill=(80, 200, 120), width=5, joint="curve")
    for (x, y) in pts[1:]:
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(255, 255, 255))
    d.polygon([(236, bh - 96), (246, bh - 110), (252, bh - 94)], fill=(80, 200, 120))
    d.rectangle([16, bh - 26, 76, bh - 12], fill=(120, 40, 30))
    d.rectangle([86, bh - 26, 146, bh - 12], fill=(120, 40, 30))
    d.rectangle([156, bh - 26, 216, bh - 12], fill=(120, 40, 30))
    return im

ART = {"balloon": art_balloon, "tanker": art_tanker, "chart": art_chart}

# ---------------- RENDER ----------------
img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

# ---- masthead (y 0..78) ----
d.rectangle([0, 0, W, 78], fill=DARK)
d.text((14, 6), reg("THE WORLD IN ONE PAGE"), font=F(30, True), fill=(255, 255, 255))
bw50 = tw("50 STORIES", F(16, True)) + 22
d.rectangle([W - 14 - bw50, 10, W - 14, 40], fill=RED)
d.text((W - 14 - bw50 + 11, 14), reg("50 STORIES"), font=F(16, True), fill=(255, 255, 255))
d.text((14, 40), reg("THURSDAY 26 NOVEMBER 2026  •  SUM UP THE DAY'S WORLD NEWS"),
       font=F(13, True), fill=(255, 214, 90))
lg = reg("[C] CONFIRMED 26 NOV  •  [CL] CLAIM / 25 NOV EVENT")
d.text((W - 14 - tw(lg, F(10, True)), 42), lg, font=F(10, True), fill=(200, 205, 215))
dc1 = reg("DATE CHECK: All stories dated Thu 26 Nov 2026 unless marked [CL].")
dc2 = reg("NOT 26 NOV: COP31 collapse (22 Nov)  •  tariff announcement (25 Nov)  •  Cairo tanker fire (25 Nov)  •  Shenzhou-24 launch (25 Nov)")
assert tw(dc1, F(10)) <= W - 28 and tw(dc2, F(10)) <= W - 28, "date check too wide"
d.text((14, 57), dc1, font=F(10), fill=(255, 255, 255))
d.text((14, 68), dc2, font=F(10), fill=(170, 178, 190))

# ---- hero bands (y 78..474, 3 x 132) ----
HY, HH = 78, 132
for i, h in enumerate(HEROES):
    y0 = HY + i * HH
    d.rectangle([0, y0, W, y0 + HH - 1], fill=(255, 255, 255) if i % 2 == 0 else (244, 241, 235))
    d.line([(0, y0 + HH - 1), (W, y0 + HH - 1)], fill=(180, 175, 165), width=1)
    art = ART[h["art"]](256, HH)
    img.paste(art, (0, y0))  # art clamped to its own 256x132 box
    d.rectangle([0, y0, 256, y0 + HH - 1], outline=INK, width=1)
    tx, twid = 266, 502
    d.text((tx, y0 + 6), h["kicker"], font=F(11, True), fill=RED)
    hl = wrap(h["headline"], F(18, True), twid)
    assert len(hl) <= 2, f"hero {i+1} headline {len(hl)} lines: {hl}"
    y = draw_lines(d, hl, tx, y0 + 22, F(18, True), INK, 21)
    dk = wrap(h["deck"], F(11), twid)
    assert len(dk) <= 3, f"hero {i+1} deck {len(dk)} lines: {dk}"
    y = draw_lines(d, dk, tx, y + 3, F(11), (40, 40, 46), 13.5)
    wl = wrap(h["why"], F(10, True), twid)
    assert len(wl) <= 2, f"hero {i+1} why {len(wl)} lines: {wl}"
    y = draw_lines(d, wl, tx, y + 4, F(10, True), (90, 40, 40), 12.5)
    assert y <= y0 + HH - 6, f"hero {i+1} text overflows band: bottom {y} vs {y0+HH-6}"
    # stat bar right 25% (x 776..1024), 3 rows stacked vertically
    sx = 776
    d.line([(sx - 8, y0 + 8), (sx - 8, y0 + HH - 8)], fill=(200, 195, 185), width=1)
    sy = y0 + 12
    for num, lab in h["stats"]:
        assert tw(num, F(20, True)) <= 240 and tw(lab, F(9, True)) <= 240, f"hero {i+1} stat too wide"
        d.text((sx, sy), num, font=F(20, True), fill=RED)
        d.text((sx, sy + 24), lab, font=F(9, True), fill=GREY)
        sy += 40
    assert sy - 40 + 36 <= y0 + HH, f"hero {i+1} stats overflow"

# ---- cards 2x5 (y 474..722, each 124 tall, 204 wide) ----
CY, CH, CW = 474, 124, 204
for r in range(2):
    for c in range(5):
        city, tag, head, deck, stat = CARDS[r * 5 + c]
        x0 = c * 205 if c < 4 else 820
        y0 = CY + r * CH
        d.rectangle([x0, y0, x0 + CW - 1, y0 + CH - 1], fill=(255, 255, 255),
                    outline=(190, 185, 175), width=1)
        d.rectangle([x0, y0, x0 + CW - 1, y0 + 16], fill=DARK)
        d.text((x0 + 6, y0 + 3), reg(city + "  " + tag), font=F(10, True), fill=(255, 214, 90))
        hl = wrap(head, F(11, True), CW - 12)
        assert len(hl) <= 2, f"card {city} headline {len(hl)} lines: {hl}"
        y = draw_lines(d, hl, x0 + 6, y0 + 20, F(11, True), INK, 14)
        dl = wrap(deck, F(10), CW - 12)
        assert len(dl) <= 4, f"card {city} deck {len(dl)} lines: {dl}"
        y = draw_lines(d, dl, x0 + 6, y + 2, F(10), (45, 45, 50), 12.5)
        stat_top = y0 + CH - 16
        assert y <= stat_top - 3, f"card {city} deck bottom {y} vs stat top {stat_top}"
        d.rectangle([x0, stat_top, x0 + CW - 1, y0 + CH - 1], fill=RED)
        assert tw(stat, F(9, True)) <= CW - 12, f"card {city} stat too wide"
        d.text((x0 + 6, stat_top + 3), stat, font=F(9, True), fill=(255, 255, 255))

# ---- map strip (y 722..822): solid header band, then land polygons, then pins/labels ----
MY, MH = 722, 100
d.rectangle([0, MY, W, MY + 17], fill=DARK)
mh = reg("WHERE IT HAPPENED  •  12 PINS")
assert tw(mh, F(11, True)) <= 500, "map header too wide"
d.text((14, MY + 3), mh, font=F(11, True), fill=(255, 214, 90))
d.text((W - 14 - tw(reg("●  STORY LOCATION"), F(9)), MY + 4),
       "●  STORY LOCATION", font=F(9), fill=(200, 205, 215))
MAPX0, MAPY0, MAPW, MAPH = 8, MY + 18, 1008, MH - 18
d.rectangle([0, MAPY0, W, MY + MH - 1], fill=SEA)
def px(lon, lat):
    return MAPX0 + (lon + 170) / 360 * MAPW, MAPY0 + (72 - lat) / 110 * MAPH
CONTINENTS = [
 [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-75, 62), (-70, 42), (-75, 35), (-80, 26), (-85, 30), (-97, 26), (-105, 20), (-110, 23), (-125, 40), (-125, 49), (-140, 60)],
 [(-80, 10), (-60, 10), (-35, -5), (-40, -20), (-55, -35), (-70, -50), (-75, -30), (-80, -10)],
 [(-17, 15), (-10, 30), (10, 37), (30, 31), (43, 12), (51, 11), (40, -5), (35, -20), (20, -35), (12, -18), (8, 4)],
 [(-10, 36), (0, 44), (-5, 48), (5, 55), (10, 58), (20, 60), (30, 70), (60, 70), (90, 75), (120, 73), (150, 70), (170, 66), (160, 60), (140, 45), (130, 35), (120, 25), (105, 10), (95, 15), (80, 8), (70, 20), (60, 25), (50, 30), (40, 36), (30, 36), (20, 40), (10, 37)],
 [(113, -22), (130, -12), (142, -11), (150, -20), (153, -27), (146, -39), (140, -38), (130, -32), (120, -34)],
 [(-45, 60), (-30, 68), (-20, 70), (-40, 76), (-55, 75), (-58, 68)],
 [(-5, 50), (0, 52), (2, 55), (-3, 58), (-6, 56)],
 [(130, 31), (135, 34), (140, 38), (142, 42), (140, 44)],
]
for poly in CONTINENTS:  # ALL land polygons FIRST, header/text after
    d.polygon([px(lo, la) for lo, la in poly], fill=LAND, outline=(150, 142, 118))
# pins + labels (staggered, leader lines to true spot)
lab_font = F(9, True)
dots, boxes = [], []
for label, lon, lat, lx, ly, ddx, ddy in PINS:
    txp, typ = px(lon, lat)
    dx, dy = txp + ddx, typ + ddy
    lw = tw(label, lab_font) + 8
    assert MAPY0 <= ly and ly + 13 <= MY + MH - 1, f"pin {label} label out of map"
    assert 4 <= lx and lx + lw <= W - 4, f"pin {label} label out of frame"
    dots.append((label, dx, dy, txp, typ))
    boxes.append((label, lx, ly, lx + lw, ly + 13))
# (i) dot centre inside no label box, dot circle r=8 >=9px from every label box
def box_dist(cx, cy, b):
    dx = max(b[1] - cx, 0, cx - b[3]); dy = max(b[2] - cy, 0, cy - b[4])
    return (dx * dx + dy * dy) ** 0.5
for (lab, dx, dy, _, _) in dots:
    for b in boxes:
        if b[0] == lab:
            continue
        assert box_dist(dx, dy, b) >= 17, f"dot {lab} too close to label {b[0]}: {box_dist(dx,dy,b):.1f}"
# (ii) dot-dot >= 18px
for i in range(len(dots)):
    for j in range(i + 1, len(dots)):
        dd = ((dots[i][1] - dots[j][1]) ** 2 + (dots[i][2] - dots[j][2]) ** 2) ** 0.5
        assert dd >= 18, f"dots {dots[i][0]}/{dots[j][0]} {dd:.1f}px apart"
# (iii) labels pairwise disjoint
for i in range(len(boxes)):
    for j in range(i + 1, len(boxes)):
        a, b = boxes[i], boxes[j]
        assert not (a[1] < b[3] and b[1] < a[3] and a[2] < b[4] and b[2] < a[4]), \
            f"labels overlap: {a[0]} / {b[0]}"
# pass 1: leader lines (drawn BEFORE labels so they never cross label text)
for (label, lon, lat, lx, ly, ddx, ddy), (lab, dx, dy, txp, typ), b in zip(PINS, dots, boxes):
    if ddx or ddy:  # leader line from staggered dot to TRUE location
        d.line([(dx, dy), (txp, typ)], fill=RED, width=1)
        d.ellipse([txp - 2, typ - 2, txp + 2, typ + 2], fill=RED)
    ex = b[1] + 4 if dx < b[1] else (b[3] - 4 if dx > b[3] else dx)
    d.line([(dx, dy), (ex, b[2] + 6)], fill=(120, 120, 126), width=1)
# pass 2: label boxes + text
for (label, lon, lat, lx, ly, ddx, ddy), b in zip(PINS, boxes):
    d.rectangle([b[1], b[2], b[3], b[4]], fill=(255, 255, 255), outline=INK, width=1)
    d.text((b[1] + 4, b[2] + 2), label, font=lab_font, fill=INK)
# pass 3: dots on top
for (lab, dx, dy, txp, typ) in dots:
    d.ellipse([dx - 5, dy - 5, dx + 5, dy + 5], fill=RED, outline=(255, 255, 255), width=2)

# ---- ALSO 3 columns (y 822..984) ----
AY, AH = 822, 162
d.rectangle([0, AY, W, AY + AH - 1], fill=(255, 255, 255))
d.rectangle([0, AY, W, AY + 15], fill=DARK)
d.text((14, AY + 2), reg("ALSO TODAY — 37 MORE STORIES"), font=F(11, True), fill=(255, 214, 90))
cols = [ALSO[0:13], ALSO[13:25], ALSO[25:37]]
assert [len(c) for c in cols] == [13, 12, 12], "ALSO split wrong"
af = F(10)
also_bottom = AY + 16
for ci, col in enumerate(cols):
    cx = 14 + ci * 338
    y = AY + 17
    for item in col:
        assert tw(item, af) <= 330, f"ALSO too wide ({tw(item, af)}px): {item}"
        d.text((cx, y), "•  " + item, font=af, fill=(25, 25, 30))
        y += 10.7
    also_bottom = max(also_bottom, y)
assert also_bottom < 984 - 4, f"ALSO bottom {also_bottom} vs timeline top 984"

# ---- timeline strip (y 984..1004) ----
TY = 984
d.rectangle([0, TY, W, TY + 20], fill=(238, 234, 226))
d.text((14, TY + 4), reg("TIMELINE 26 NOV:"), font=F(9, True), fill=RED)
tx = 14 + tw("TIMELINE 26 NOV:  ", F(9, True))
tf = F(9)
for i, t in enumerate(TIMELINE):
    assert tw(t, tf) <= 205, f"timeline item too wide: {t}"
    d.text((tx, TY + 4), t, font=tf, fill=INK)
    tx += 208
assert tx <= W - 10, "timeline overflow"

# ---- footer (y 1004..1024) ----
d.rectangle([0, 1004, W, H], fill=DARK)
d.text((14, 1008), reg("SOURCES: REUTERS • AP • BBC • CNN • NPR • UKMTO • ONS • KCNA • FCC — V45 • NEWS-26-B47"),
       font=F(9), fill=(200, 205, 215))

# ---------------- ASSERTS: counts + duplicate scan ----------------
import re
FULL = "\n".join(ALL_TEXT)
def count(sub, text=FULL):
    return text.count(sub)
assert count("Philadelphia") == 1, f"Philadelphia x{count('Philadelphia')}"
assert count("Ras Tanura") == 1, f"Ras Tanura x{count('Ras Tanura')}"
assert count("Bangchak") == 0, "Bangchak present"
for bad in ("186", "161", "720"):
    assert bad not in FULL, f"forbidden number {bad} present"
assert len(ALSO) == 37 and len(CARDS) == 10 and len(HEROES) == 3, "story count wrong"
assert len(PINS) == 12, "pin count wrong"

STOP = set("with from after that this have been were when says said will over into more than under about".split())
def tokens(s):
    return {w for w in re.findall(r"[a-z']+", s.lower()) if len(w) >= 4 and w not in STOP}
BLOBS = []
for h in HEROES:
    BLOBS.append(("hero", h["headline"] + " " + h["deck"] + " " + h["why"]))
for city, tag, head, deck, stat in CARDS:
    BLOBS.append(("card " + city, head + " " + deck))
flags = []
for item in ALSO:
    ti = tokens(item)
    for name, b in BLOBS:
        shared = ti & tokens(b)
        if len(shared) >= 3:
            flags.append(f"ALSO dup vs {name}: {item} <-> {sorted(shared)}")
for i in range(len(ALSO)):
    for j in range(i + 1, len(ALSO)):
        shared = tokens(ALSO[i]) & tokens(ALSO[j])
        if len(shared) >= 3:
            flags.append(f"ALSO dup: {ALSO[i]} <-> {ALSO[j]} {sorted(shared)}")
assert not flags, "DUPLICATE FLAGS:\n" + "\n".join(flags)

# ---------------- SAVE ----------------
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
img.save(out)
raw = open(out, "rb").read()
print("stories:", 3 + 10 + 37, "| pins:", len(PINS))
print("size:", img.size, "bytes:", len(raw))
print("sha256:", hashlib.sha256(raw).hexdigest())
print("counts: Philadelphia", count("Philadelphia"), "| Ras Tanura", count("Ras Tanura"),
      "| Hormuz", count("Hormuz"), "| Gaza", count("Gaza"))
print("OK")

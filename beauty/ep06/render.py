import cairocffi as cairo, json, math, subprocess, sys, random
W, H, FPS = 1080, 1920, 30
import os
T = json.load(open(os.environ.get("TIMING","timing.json"))); TIM = T["timing"]; TOTAL = T["total"]
N = int(TOTAL * FPS)
PINK = (1.0, 0.18, 0.55); HOT = (0.93, 0.05, 0.45); GOLD = (1.0, 0.80, 0.30)
GOLD2 = (0.85, 0.60, 0.15); BLACK = (0.06, 0.02, 0.05); WHITE = (1, 1, 1)
FONT = "Poppins"

# scene boundaries: each scene starts at its voice line (first at 0) and runs to the next
starts = [0.0] + [TIM[i][0] - 0.12 for i in range(1, 7)] + [TOTAL]

PHR = T.get("phrases")
# (caption, phrase index) -- x.55 = 55% through that phrase
CAPS = [
    [("Subah PERFECT kajal...", 0), ("...dopahar tak PANDA aankhein?", 1), ("SHAAM tak tikana hai?", 2)],
    [("Galti kajal ki nahin...", 0), ("...palkon ke TEL ki hai!", 1), ("Aaj 4 SACH, #4 Mummy ko bhejna", 2)],
    [("Pehla sach: kajal se PEHLE", 0), ("palkon pe halka POWDER", 1), ("Tel sokhega, line TIKEGI", 2)],
    [("Doosra: MOTI line nahin", 0), ("PATLI line + kaali EYESHADOW se set", 1)],
    [("Teesra: ANDAR ka kona chhodo", 0), ("Wahan paani hi paani hai", 1), ("Kajal ko SWIMMING POOL mat do!", 2)],
    [("Chautha: bina LABEL ka surma?", 0), ("Usme LEAD ho sakta hai", 1), ("BACHCHON ki aankhon mein bilkul NAHIN", 2)],
    [("Naya kajal? PATCH TEST pehle", 0), ("Jalan ho? DOCTOR se milo", 1), ("Party se pehle SAVE karo", 2), ("Beautywali Didi ko FOLLOW karo", 3)],
]
def ph_abs(si, x):
    if not PHR: return TIM[si][0]
    i = int(x); f = x - i; st = PHR[si][i]
    en = PHR[si][i + 1] if i + 1 < len(PHR[si]) else TIM[si][1]
    return st + f * (en - st)
def ct(si, k):
    return ph_abs(si, CAPS[si][k][1]) - starts[si]

def ease(x):
    x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def pop(x):
    x = max(0, min(1, x)); c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def rrect(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2); c.close_path()

def text(c, s, x, y, size, col=WHITE, bold=True, anchor="c", stroke=None, sw=0, alpha=1):
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size); e = c.text_extents(s)
    tx = x - (e[2] / 2 + e[0]) if anchor == "c" else (x - e[0] if anchor == "l" else x - e[2] - e[0])
    c.move_to(tx, y); c.text_path(s)
    if stroke:
        c.set_source_rgba(*stroke, alpha); c.set_line_width(sw); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    c.set_source_rgba(*col, alpha); c.fill(); return e[2]

def fit(c, s, size, maxw):
    c.select_font_face(FONT, 0, 1)
    while True:
        c.set_font_size(size)
        if c.text_extents(s)[2] <= maxw or size < 30: return size
        size -= 2

def gold_text(c, s, x, y, size, alpha=1):
    c.select_font_face(FONT, 0, 1); c.set_font_size(size); e = c.text_extents(s)
    tx = x - (e[2] / 2 + e[0]); c.move_to(tx, y); c.text_path(s)
    c.set_source_rgba(*BLACK, alpha * 0.9); c.set_line_width(size * 0.14); c.set_line_join(1); c.stroke_preserve()
    g = cairo.LinearGradient(0, y - size, 0, y)
    g.add_color_stop_rgba(0, 1, 0.95, 0.7, alpha); g.add_color_stop_rgba(0.5, *GOLD, alpha); g.add_color_stop_rgba(1, *GOLD2, alpha)
    c.set_source(g); c.fill()

# ---------- static background ----------
bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); b = cairo.Context(bg)
g = cairo.LinearGradient(0, 0, W * 0.4, H)
g.add_color_stop_rgb(0, 0.42, 0.02, 0.22); g.add_color_stop_rgb(0.45, 0.20, 0.01, 0.12); g.add_color_stop_rgb(1, 0.05, 0.01, 0.04)
b.set_source(g); b.paint()
for (cx, cy, r, a) in [(W * 0.85, 330, 620, 0.55), (W * 0.1, H * 0.62, 700, 0.35)]:
    rg = cairo.RadialGradient(cx, cy, 0, cx, cy, r)
    rg.add_color_stop_rgba(0, *HOT, a); rg.add_color_stop_rgba(1, *HOT, 0); b.set_source(rg); b.paint()
# thin gold frame
b.set_source_rgba(*GOLD, 0.55); b.set_line_width(4); rrect(b, 26, 26, W - 52, H - 52, 46); b.stroke()

random.seed(4)
BOKEH = [(random.uniform(0, W), random.uniform(0, H), random.uniform(10, 46), random.uniform(0.15, 0.5), random.uniform(0, 6.28),
          random.choice([GOLD, PINK, WHITE])) for _ in range(26)]

def background(c, t):
    c.set_source_surface(bg); c.paint()
    for (x, y, r, sp, ph, col) in BOKEH:
        yy = (y - t * 40 * sp) % (H + 100) - 50; xx = x + 18 * math.sin(t * sp * 2 + ph)
        tw = 0.10 + 0.10 * (0.5 + 0.5 * math.sin(t * 2 * sp + ph))
        rg = cairo.RadialGradient(xx, yy, 0, xx, yy, r)
        rg.add_color_stop_rgba(0, *col, tw * 1.6); rg.add_color_stop_rgba(1, *col, 0)
        c.set_source(rg); c.arc(xx, yy, r, 0, 6.29); c.fill()

def sparkle(c, x, y, s, col=GOLD, a=1):
    c.save(); c.translate(x, y); c.set_source_rgba(*col, a)
    c.move_to(0, -s)
    for k in range(4):
        ang = k * math.pi / 2
        c.curve_to(s * 0.12 * math.sin(ang + 0.8) , -s * 0.12 * math.cos(ang + 0.8), 0, 0,
                   s * math.sin(ang + math.pi / 2), -s * math.cos(ang + math.pi / 2))
    c.close_path(); c.fill(); c.restore()

def logo(c, t):
    x, y, w, h = W / 2 - 250, 70, 500, 96
    c.set_source_rgba(*BLACK, 0.85); rrect(c, x, y, w, h, 48); c.fill()
    c.set_source_rgba(*GOLD, 1); c.set_line_width(3); rrect(c, x, y, w, h, 48); c.stroke()
    # monogram
    c.set_source_rgba(*PINK, 1); c.arc(x + 50, y + 48, 34, 0, 6.29); c.fill()
    text(c, "BD", x + 50, y + 62, 34, WHITE)
    text(c, "Beautywali", x + 100, y + 48, 34, GOLD, anchor="l")
    text(c, "DIDI", x + 100, y + 84, 28, WHITE, anchor="l")
    sparkle(c, x + w - 46, y + 48, 20 + 4 * math.sin(t * 4), GOLD)

def follow_bar(c, t):
    y = H - 190; w = 760; x = W / 2 - w / 2
    c.set_source_rgba(*BLACK, 0.8); rrect(c, x, y, w, 92, 46); c.fill()
    c.set_source_rgba(*PINK, 1); c.set_line_width(3); rrect(c, x, y, w, 92, 46); c.stroke()
    s = 1 + 0.12 * max(0, math.sin(t * 6)) ** 8
    heart(c, x + 66, y + 46, 26 * s, PINK)
    text(c, "Like + Follow for more updates", x + 110, y + 60, 34, WHITE, anchor="l")

def heart(c, x, y, s, col):
    c.save(); c.translate(x, y); c.scale(s / 16, s / 16); c.move_to(0, 12)
    c.curve_to(-18, 0, -14, -16, 0, -6); c.curve_to(14, -16, 18, 0, 0, 12); c.close_path()
    c.set_source_rgba(*col, 1); c.fill(); c.restore()

def caption(c, si, lt, dur):
    segs = CAPS[si]; cur = segs[0][0]
    for k, (s, f) in enumerate(segs):
        if lt >= ct(si, k) - 0.05: cur = s
    sz = fit(c, cur, 58, W - 160)
    c.select_font_face(FONT, 0, 1); c.set_font_size(sz); e = c.text_extents(cur)
    bw = e[2] + 70; bx = W / 2 - bw / 2; by = H - 420
    c.set_source_rgba(*BLACK, 0.72); rrect(c, bx, by, bw, sz + 50, 22); c.fill()
    words = cur.split(" ");
    text(c, cur, W / 2, by + sz + 12, sz, WHITE)

def bottle(c, x, y, s, label="10%"):
    c.save(); c.translate(x, y); c.scale(s, s)
    # dropper bulb
    c.set_source_rgb(*BLACK); rrect(c, -22, -190, 44, 70, 22); c.fill()
    g = cairo.LinearGradient(-40, 0, 40, 0); g.add_color_stop_rgb(0, *GOLD2); g.add_color_stop_rgb(0.5, 1, 0.93, 0.65); g.add_color_stop_rgb(1, *GOLD2)
    c.set_source(g); rrect(c, -40, -130, 80, 50, 8); c.fill()
    g = cairo.LinearGradient(-90, 0, 90, 0); g.add_color_stop_rgba(0, 0.95, 0.55, 0.72, 0.95); g.add_color_stop_rgba(0.35, 1, 0.85, 0.92, 0.95); g.add_color_stop_rgba(1, 0.75, 0.15, 0.4, 0.95)
    c.set_source(g); rrect(c, -90, -82, 180, 260, 34); c.fill()
    c.set_source_rgba(1, 1, 1, 0.9); rrect(c, -64, -10, 128, 120, 12); c.fill()
    text(c, label, 0, 50, 44, HOT); text(c, "SERUM", 0, 92, 24, BLACK)
    c.set_source_rgba(1, 1, 1, 0.45); rrect(c, -74, -66, 16, 200, 8); c.fill()
    c.restore()

def drop(c, x, y, s, col=(0.95, 0.75, 0.9), a=1):
    c.save(); c.translate(x, y); c.scale(s, s); c.move_to(0, -30)
    c.curve_to(14, -10, 22, 4, 22, 14); c.arc(0, 14, 22, 0, math.pi); c.curve_to(-22, 4, -14, -10, 0, -30); c.close_path()
    c.set_source_rgba(*col, a); c.fill_preserve(); c.set_source_rgba(1, 1, 1, 0.6 * a); c.set_line_width(2); c.stroke(); c.restore()

def chip(c, s, x, y, k, col=PINK, tcol=WHITE, size=46):
    if k <= 0: return
    c.save(); c.translate(x, y); sc = pop(k); c.scale(sc, sc)
    c.select_font_face(FONT, 0, 1); c.set_font_size(size); w = c.text_extents(s)[2] + 80
    c.set_source_rgba(*col, 1); rrect(c, -w / 2, -48, w, 96, 48); c.fill()
    text(c, s, 0, size * 0.35, size, tcol); c.restore()

def number_badge(c, n, t0):
    k = pop(t0 / 0.35)
    c.save(); c.translate(W / 2, 330); c.scale(k, k)
    c.set_source_rgba(*GOLD, 1); c.arc(0, 0, 70, 0, 6.29); c.fill()
    text(c, f"#{n}", 0, 26, 72, BLACK); c.restore()
    text(c, ["", "PEHLA SACH", "DOOSRA SACH", "TEESRA SACH", "CHAUTHA SACH"][n], W / 2, 470, 46, GOLD, alpha=ease(t0 / 0.4))

def sun(c, x, y, r, t, a=1):
    c.save(); c.translate(x, y); c.rotate(t * 0.6)
    c.set_source_rgba(1, 0.75, 0.2, a); c.set_line_width(r * 0.14); c.set_line_cap(1)
    for k in range(12):
        ang = k * math.pi / 6; c.move_to(r * 1.25 * math.cos(ang), r * 1.25 * math.sin(ang)); c.line_to(r * 1.6 * math.cos(ang), r * 1.6 * math.sin(ang))
    c.stroke(); c.restore()
    rg = cairo.RadialGradient(x - r * 0.3, y - r * 0.3, 0, x, y, r)
    rg.add_color_stop_rgba(0, 1, 0.95, 0.6, a); rg.add_color_stop_rgba(1, 1, 0.6, 0.1, a)
    c.set_source(rg); c.arc(x, y, r, 0, 6.29); c.fill()

def cloud(c, x, y, s, a=1):
    c.save(); c.translate(x, y); c.scale(s, s); c.set_source_rgba(0.92, 0.9, 0.95, a)
    for (cx, cy, r) in [(-70, 10, 55), (0, -25, 75), (75, 5, 60), (0, 30, 55)]:
        c.arc(cx, cy, r, 0, 6.29); c.fill()
    rrect(c, -125, 10, 255, 70, 35); c.fill(); c.restore()

def tube(c, x, y, s, label="SPF 30"):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(*BLACK); rrect(c, -50, -230, 100, 60, 12); c.fill()
    g = cairo.LinearGradient(-95, 0, 95, 0); g.add_color_stop_rgb(0, 1, 0.75, 0.35); g.add_color_stop_rgb(0.4, 1, 0.95, 0.75); g.add_color_stop_rgb(1, 0.95, 0.55, 0.2)
    c.set_source(g); c.move_to(-60, -175); c.line_to(60, -175); c.line_to(95, 190); c.line_to(-95, 190); c.close_path(); c.fill()
    c.set_source_rgba(1, 1, 1, 0.92); rrect(c, -70, -40, 140, 130, 14); c.fill()
    text(c, label, 0, 20, 38, HOT); text(c, "PA+++", 0, 66, 26, BLACK)
    c.set_source_rgba(1, 1, 1, 0.4); rrect(c, -72, -160, 14, 320, 7); c.fill()
    c.restore()

def myth_tag(c, lt):
    chip(c, "MYTH BUSTED", W / 2, 560, (lt - 0.25) / 0.3, HOT, WHITE, 36)

RED = (0.95, 0.15, 0.2); OIL = (1.0, 0.78, 0.25)

def cross(c, x, y, r, a=1):
    c.set_source_rgba(*RED, a); c.arc(x, y, r, 0, 6.29); c.fill()
    c.set_source_rgba(1, 1, 1, a); c.set_line_width(r * 0.22); c.set_line_cap(1)
    d = r * 0.42; c.move_to(x - d, y - d); c.line_to(x + d, y + d); c.move_to(x + d, y - d); c.line_to(x - d, y + d); c.stroke()

def tick(c, x, y, r, a=1):
    c.set_source_rgba(0.2, 0.75, 0.4, a); c.arc(x, y, r, 0, 6.29); c.fill()
    c.set_source_rgba(1, 1, 1, a); c.set_line_width(r * 0.22); c.set_line_cap(1); c.set_line_join(1)
    c.move_to(x - r * 0.45, y); c.line_to(x - r * 0.1, y + r * 0.38); c.line_to(x + r * 0.5, y - r * 0.38); c.stroke()

def hair(c, x, y, h, t, n=7, col=(0.55, 0.30, 0.14), spread=26, a=1, drops_ends=0, broken=False):
    c.set_line_cap(1)
    for i in range(n):
        ox = x + (i - n / 2) * spread
        c.set_source_rgba(*col, a); c.set_line_width(14)
        c.move_to(ox, y)
        sw = 22 * math.sin(t * 1.5 + i)
        c.curve_to(ox + 40 + sw, y + h * 0.33, ox - 40 - sw, y + h * 0.66, ox + sw * 0.5, y + h)
        c.stroke()
        c.set_source_rgba(1, 0.9, 0.7, 0.35 * a); c.set_line_width(3)
        c.move_to(ox - 3, y + 10); c.curve_to(ox + 37 + sw, y + h * 0.33, ox - 43 - sw, y + h * 0.66, ox - 3 + sw * 0.5, y + h - 10); c.stroke()
        if drops_ends > 0:
            drop(c, ox + sw * 0.5, y + h - 40 + 10 * i % 30, 0.7 * drops_ends, OIL, 0.95)
    if broken:
        for i in range(3):
            bx = x + 120 + i * 30; by = y + h * 0.5 + i * 40
            c.set_source_rgba(*col, a); c.set_line_width(10); c.move_to(bx, by); c.line_to(bx + 50, by + 30); c.stroke()

def oil_bottle(c, x, y, s, label="TEL"):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(*BLACK); rrect(c, -36, -230, 72, 60, 10); c.fill()
    g = cairo.LinearGradient(-110, 0, 110, 0); g.add_color_stop_rgba(0, 0.95, 0.6, 0.1, 0.95); g.add_color_stop_rgba(0.4, 1, 0.9, 0.5, 0.95); g.add_color_stop_rgba(1, 0.85, 0.45, 0.05, 0.95)
    c.set_source(g); c.move_to(-36, -170); c.line_to(36, -170); c.curve_to(110, -110, 110, -60, 110, -20); c.line_to(110, 170)
    c.curve_to(110, 200, 90, 210, 70, 210); c.line_to(-70, 210); c.curve_to(-90, 210, -110, 200, -110, 170); c.line_to(-110, -20); c.curve_to(-110, -60, -110, -110, -36, -170); c.close_path(); c.fill()
    c.set_source_rgba(1, 1, 1, 0.92); rrect(c, -80, 0, 160, 130, 14); c.fill()
    text(c, label, 0, 60, 46, HOT); text(c, "HAIR OIL", 0, 104, 24, BLACK)
    c.set_source_rgba(1, 1, 1, 0.45); rrect(c, -90, -40, 14, 220, 7); c.fill()
    c.restore()

def coconut(c, x, y, r, a=1):
    c.set_source_rgba(0.45, 0.25, 0.1, a); c.arc(x, y, r, 0, 6.29); c.fill()
    c.set_source_rgba(1, 1, 0.95, a); c.arc(x + r * 0.15, y - r * 0.05, r * 0.72, 0, 6.29); c.fill()
    c.set_source_rgba(0.95, 0.92, 0.85, a); c.arc(x + r * 0.15, y - r * 0.05, r * 0.5, 0, 6.29); c.fill()

def moon(c, x, y, r, a=1):
    c.set_source_rgba(1, 0.93, 0.65, a); c.arc(x, y, r, 0, 6.29); c.fill()
    c.set_operator(cairo.OPERATOR_OVER)
    c.set_source_rgba(0.2, 0.01, 0.12, a); c.arc(x + r * 0.45, y - r * 0.25, r * 0.85, 0, 6.29); c.fill()

def big_head(c, k, y, s, size):
    if k > 0:
        c.save(); c.translate(W / 2, y); c.scale(k, k); gold_text(c, s, 0, 0, fit(c, s, size, W - 140)); c.restore()

def lips(c, x, y, s, dry=0.0, a=1, t=0, peel=0.0):
    """stylised lips; dry 0..1 = pale with cracks, 0 = glossy pink"""
    if s <= 0 or a <= 0: return
    c.save(); c.translate(x, y); c.scale(s, s); c.push_group()
    top = tuple(p * (1 - dry) + q * dry for p, q in zip((0.93, 0.16, 0.42), (0.72, 0.42, 0.42)))
    bot = tuple(p * (1 - dry) + q * dry for p, q in zip((1.0, 0.30, 0.55), (0.82, 0.54, 0.52)))
    c.move_to(-260, 0); c.curve_to(-170, -70, -110, -140, -60, -128); c.curve_to(-30, -120, -14, -104, 0, -96)
    c.curve_to(14, -104, 30, -120, 60, -128); c.curve_to(110, -140, 170, -70, 260, 0)
    c.curve_to(150, -6, 60, 16, 0, 8); c.curve_to(-60, 16, -150, -6, -260, 0); c.close_path(); c.set_source_rgb(*top); c.fill()
    c.move_to(-260, 0); c.curve_to(-150, 6, -60, 28, 0, 20); c.curve_to(60, 28, 150, 6, 260, 0)
    c.curve_to(180, 110, 90, 158, 0, 158); c.curve_to(-90, 158, -180, 110, -260, 0); c.close_path(); c.set_source_rgb(*bot); c.fill()
    c.move_to(-256, 0); c.curve_to(-150, 0, -60, 24, 0, 14); c.curve_to(60, 24, 150, 0, 256, 0)
    c.set_source_rgba(0.35, 0.03, 0.12, 0.9); c.set_line_width(8); c.set_line_cap(1); c.stroke()
    if dry < 1:
        g = 0.75 * (1 - dry); c.set_source_rgba(1, 1, 1, g); c.set_line_width(16)
        c.move_to(-95, 82); c.curve_to(-50, 108, 10, 112, 55, 100); c.stroke()
        c.set_line_width(9); c.move_to(-120, -72); c.curve_to(-95, -96, -80, -100, -62, -98); c.stroke()
    if dry > 0:
        c.set_source_rgba(0.42, 0.10, 0.14, dry); c.set_line_width(6); c.set_line_join(1)
        for (x0, y0, d) in [(-150, 34, 1), (-90, 48, -1), (-25, 50, 1), (45, 50, -1), (110, 42, 1), (165, 28, -1)]:
            c.move_to(x0, y0); c.line_to(x0 + 9 * d, y0 + 22); c.line_to(x0 - 5 * d, y0 + 42); c.line_to(x0 + 6 * d, y0 + 60); c.stroke()
        for (x0, y0) in [(-120, -30), (-50, -34), (40, -34), (115, -30)]:
            c.move_to(x0, y0); c.line_to(x0 + 7, y0 - 20); c.line_to(x0 - 3, y0 - 40); c.stroke()
    if peel > 0:
        c.set_source_rgba(1, 0.93, 0.88, peel)
        for (x0, y0, w0) in [(-120, 70, 46), (-10, 92, 56), (85, 74, 44), (-70, -66, 40), (70, -66, 40)]:
            c.move_to(x0, y0); c.curve_to(x0 + w0 * .3, y0 - 22, x0 + w0 * .8, y0 - 20, x0 + w0, y0 - 4)
            c.curve_to(x0 + w0 * .7, y0 + 6, x0 + w0 * .3, y0 + 10, x0, y0); c.close_path(); c.fill()
    c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()

def balm_stick(c, x, y, s, label="LIP BALM", rot=0):
    if s <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.move_to(-52, -120); c.line_to(-52, -200); c.curve_to(-40, -250, 40, -262, 52, -215); c.line_to(52, -120); c.close_path()
    c.set_source_rgb(1, 0.62, 0.74); c.fill()
    c.set_source_rgba(1, 1, 1, 0.5); rrect(c, -38, -205, 12, 80, 6); c.fill()
    g = cairo.LinearGradient(-62, 0, 62, 0); g.add_color_stop_rgb(0, *GOLD2); g.add_color_stop_rgb(0.4, 1, 0.94, 0.68); g.add_color_stop_rgb(1, *GOLD2)
    c.set_source(g); rrect(c, -62, -130, 124, 56, 8); c.fill()
    g = cairo.LinearGradient(-76, 0, 76, 0); g.add_color_stop_rgb(0, 0.75, 0.05, 0.36); g.add_color_stop_rgb(0.35, 1, 0.42, 0.68); g.add_color_stop_rgb(1, 0.65, 0.03, 0.3)
    c.set_source(g); rrect(c, -76, -80, 152, 290, 18); c.fill()
    c.save(); c.translate(0, 65); c.rotate(-math.pi / 2); text(c, label, 0, 14, 42, WHITE); c.restore(); c.restore()

def jar(c, x, y, s):
    if s <= 0: return
    c.save(); c.translate(x, y); c.scale(s, s)
    g = cairo.LinearGradient(-150, 0, 150, 0); g.add_color_stop_rgb(0, 0.8, 0.86, 0.95); g.add_color_stop_rgb(0.4, 1, 1, 1); g.add_color_stop_rgb(1, 0.72, 0.8, 0.92)
    c.set_source(g); rrect(c, -150, -70, 300, 190, 36); c.fill()
    c.set_source_rgb(0.16, 0.32, 0.72); rrect(c, -160, -128, 320, 72, 16); c.fill()
    text(c, "PETROLEUM", 0, 22, 38, (0.16, 0.32, 0.72)); text(c, "JELLY", 0, 78, 48, (0.16, 0.32, 0.72)); c.restore()

def snow(c, t, a):
    rnd = random.Random(11)
    for i in range(34):
        x0, y0, r, v = rnd.uniform(40, W - 40), rnd.uniform(0, 1), rnd.uniform(4, 11), rnd.uniform(70, 170)
        yy = 190 + (y0 * 1250 + t * v) % 1250
        c.set_source_rgba(1, 1, 1, a * min(1, (yy - 190) / 80, (1440 - yy) / 80) * 0.75); c.arc(x0 + 20 * math.sin(t + i), yy, r, 0, 6.29); c.fill()

def flake(c, x, y, r, a, rot):
    c.save(); c.translate(x, y); c.rotate(rot); c.set_source_rgba(0.75, 0.92, 1, a); c.set_line_width(r * 0.13); c.set_line_cap(1)
    for k in range(6):
        c.rotate(math.pi / 3); c.move_to(0, 0); c.line_to(0, -r); c.move_to(0, -r * .6); c.line_to(r * .25, -r * .85); c.move_to(0, -r * .6); c.line_to(-r * .25, -r * .85)
    c.stroke(); c.restore()

def tilt(c, s, x, y, k, size=48, bgc=PINK, fg=WHITE, rot=-0.04, maxw=860):
    if k <= 0: return
    k = pop(k); c.save(); c.translate(x, y); c.scale(k, k); c.rotate(rot)
    sz = fit(c, s, size, maxw - 70); c.set_font_size(sz); w = c.text_extents(s)[2] + 80
    c.set_source_rgba(*bgc, 1); rrect(c, -w / 2, -58, w, 112, 26); c.fill(); text(c, s, 0, sz * .33, sz, fg); c.restore()


KOHL = (0.05, 0.03, 0.05); IRIS = (0.36, 0.20, 0.10); LID = (0.80, 0.56, 0.43); GREEN = (0.2, 0.72, 0.4)

def eye(c, x, y, s, smudge=0.0, line=10, oil=0.0, t=0, lower=True, a=1, inner_glow=0.0):
    """stylised open eye, ~520 px wide at s=1; smudge 0..1 = panda shadow below; line = kajal thickness"""
    if s <= 0: return
    c.save(); c.translate(x, y); c.scale(s, s); c.push_group()
    # skin patch around the eye
    rg = cairo.RadialGradient(0, 0, 40, 0, 0, 330); rg.add_color_stop_rgba(0, *LID, 1); rg.add_color_stop_rgba(0.8, *LID, 1); rg.add_color_stop_rgba(1, *LID, 0)
    c.set_source(rg); c.save(); c.scale(1, 0.72); c.arc(0, 0, 330, 0, 6.29); c.restore(); c.fill()
    # eyebrow
    c.set_source_rgba(0.18, 0.10, 0.08, 1); c.set_line_width(30); c.set_line_cap(1)
    c.move_to(-220, -150); c.curve_to(-120, -215, 60, -220, 220, -165); c.stroke()
    # panda smudge under the eye
    if smudge > 0:
        for (sx, sy, r, k) in [(-90, 95, 120, 1), (40, 110, 140, 1), (150, 80, 90, .8), (-180, 60, 70, .7)]:
            g = cairo.RadialGradient(sx, sy, 0, sx, sy, r); g.add_color_stop_rgba(0, 0.12, 0.08, 0.1, 0.85 * smudge * k); g.add_color_stop_rgba(1, 0.12, 0.08, 0.1, 0)
            c.set_source(g); c.arc(sx, sy, r, 0, 6.29); c.fill()
    # eye white (almond)
    def almond():
        c.move_to(-240, 0); c.curve_to(-140, -120, 140, -120, 240, -10); c.curve_to(140, 95, -140, 95, -240, 0); c.close_path()
    almond(); c.set_source_rgb(0.98, 0.96, 0.95); c.fill()
    c.save(); almond(); c.clip()
    c.set_source_rgb(*IRIS); c.arc(0, -8, 82, 0, 6.29); c.fill()
    c.set_source_rgb(0.05, 0.02, 0.02); c.arc(0, -8, 38, 0, 6.29); c.fill()
    c.set_source_rgba(1, 1, 1, 0.9); c.arc(-24, -34, 15, 0, 6.29); c.fill()
    c.restore()
    if inner_glow > 0:   # watery inner corner
        g = cairo.RadialGradient(-240, 0, 0, -240, 0, 90); g.add_color_stop_rgba(0, 0.5, 0.85, 1, 0.9 * inner_glow); g.add_color_stop_rgba(1, 0.5, 0.85, 1, 0)
        c.set_source(g); c.arc(-240, 0, 90, 0, 6.29); c.fill()
    # oily lid shine
    if oil > 0:
        for (ox, oy, r) in [(-80, -105, 26), (40, -118, 20), (130, -95, 16), (-150, -80, 14)]:
            c.set_source_rgba(1, 0.92, 0.6, 0.75 * oil); c.save(); c.translate(ox, oy); c.scale(1.6, 0.7); c.arc(0, 0, r, 0, 6.29); c.restore(); c.fill()
            c.set_source_rgba(1, 1, 1, 0.8 * oil); c.arc(ox - r * .4, oy - 3, r * .3, 0, 6.29); c.fill()
    # kajal: upper lash line + lower waterline
    c.set_source_rgba(*KOHL, 1); c.set_line_cap(1); c.set_line_join(1)
    c.set_line_width(line); c.move_to(-236, -4); c.curve_to(-140, -122, 140, -122, 244, -14); c.line_to(268, -36); c.stroke()
    if lower:
        c.set_line_width(max(4, line * 0.7)); c.move_to(-150, 58); c.curve_to(-60, 86, 100, 86, 236, -8); c.stroke()
    # lashes
    c.set_line_width(6)
    for k in range(9):
        u = 0.12 + k * 0.095; px = -240 + 480 * u; py = -88 * math.sin(math.pi * u) - 6
        c.move_to(px, py); c.line_to(px + 10 + k * 3, py - 38); c.stroke()
    c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()

def pencil(c, x, y, s, rot=-0.7, label="KAJAL", a=1):
    if s <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); c.push_group()
    c.set_source_rgb(*KOHL); c.move_to(-200, -26); c.line_to(-260, 0); c.line_to(-200, 26); c.close_path(); c.fill()
    c.set_source_rgb(0.95, 0.82, 0.62); c.move_to(-200, -26); c.line_to(-160, -30); c.line_to(-160, 30); c.line_to(-200, 26); c.close_path(); c.fill()
    g = cairo.LinearGradient(0, -30, 0, 30); g.add_color_stop_rgb(0, 0.2, 0.2, 0.22); g.add_color_stop_rgb(0.4, 0.35, 0.35, 0.4); g.add_color_stop_rgb(1, 0.08, 0.08, 0.1)
    c.set_source(g); rrect(c, -160, -30, 340, 60, 8); c.fill()
    g = cairo.LinearGradient(0, -32, 0, 32); g.add_color_stop_rgb(0, *GOLD2); g.add_color_stop_rgb(0.5, 1, 0.94, 0.68); g.add_color_stop_rgb(1, *GOLD2)
    c.set_source(g); rrect(c, 170, -32, 70, 64, 10); c.fill()
    text(c, label, 10, 13, 34, GOLD); c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()

def compact(c, x, y, s, t, puff=0.0):
    if s <= 0: return
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(*GOLD2); c.arc(0, 0, 120, 0, 6.29); c.fill()
    c.set_source_rgb(0.96, 0.86, 0.76); c.arc(0, 0, 100, 0, 6.29); c.fill()
    c.set_source_rgba(1, 1, 1, 0.5); c.arc(-30, -30, 30, 0, 6.29); c.fill()
    text(c, "POWDER", 0, 12, 34, (0.5, 0.3, 0.2)); c.restore()

def brush(c, x, y, s, rot=0.6):
    if s <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.set_source_rgb(0.12, 0.05, 0.08); rrect(c, -14, 40, 28, 220, 14); c.fill()
    c.set_source_rgb(*GOLD); rrect(c, -20, 0, 40, 60, 6); c.fill()
    c.set_source_rgb(0.98, 0.8, 0.85); c.move_to(-22, 4); c.curve_to(-50, -60, -20, -110, 0, -112); c.curve_to(20, -110, 50, -60, 22, 4); c.close_path(); c.fill()
    c.restore()

def particles(c, x, y, t, a, n=24, col=(1, 0.93, 0.85)):
    rnd = random.Random(21)
    for i in range(n):
        d = (t * 0.7 + rnd.uniform(0, 1)) % 1
        px = x + rnd.uniform(-160, 160) * d; py = y + rnd.uniform(-40, 120) * d
        c.set_source_rgba(*col, a * (1 - d) * 0.9); c.arc(px, py, rnd.uniform(3, 8), 0, 6.29); c.fill()

def shadow_pan(c, x, y, s):
    if s <= 0: return
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(*GOLD2); rrect(c, -110, -110, 220, 220, 30); c.fill()
    c.set_source_rgb(0.1, 0.08, 0.1); c.arc(0, 0, 85, 0, 6.29); c.fill()
    c.set_source_rgba(1, 1, 1, 0.12); c.arc(-25, -25, 40, 0, 6.29); c.fill()
    text(c, "KAALI", 0, -4, 30, GOLD); text(c, "EYESHADOW", 0, 30, 20, WHITE); c.restore()

def ripple(c, x, y, t, a):
    for k in range(3):
        d = (t * 0.8 + k / 3) % 1
        c.set_source_rgba(0.6, 0.9, 1, a * (1 - d)); c.set_line_width(6)
        c.save(); c.translate(x, y); c.scale(1, 0.35); c.arc(0, 0, 60 + 80 * d, 0, 6.29); c.restore(); c.stroke()

def swim_ring(c, x, y, r, a=1):
    c.save(); c.translate(x, y)
    for k in range(8):
        c.set_source_rgba(*((1, 1, 1) if k % 2 else HOT), a); c.set_line_width(r * 0.45)
        c.arc(0, 0, r, k * math.pi / 4, (k + 1) * math.pi / 4); c.stroke()
    c.restore()

def jar_unlabeled(c, x, y, s, a=1):
    if s <= 0: return
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgba(0.55, 0.5, 0.45, a); rrect(c, -100, -150, 200, 60, 14); c.fill()
    g = cairo.LinearGradient(-110, 0, 110, 0); g.add_color_stop_rgba(0, 0.25, 0.22, 0.2, a); g.add_color_stop_rgba(0.4, 0.5, 0.46, 0.42, a); g.add_color_stop_rgba(1, 0.2, 0.18, 0.16, a)
    c.set_source(g); rrect(c, -110, -95, 220, 250, 30); c.fill()
    text(c, "?", 0, 70, 150, (1, 1, 1), alpha=0.85 * a)
    text(c, "BINA LABEL", 0, 210, 38, WHITE, alpha=a); c.restore()

def stamp(c, s, x, y, k, rot=-0.18, col=RED, size=70):
    if k <= 0: return
    sc = 1.6 - 0.6 * ease(k); c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    c.select_font_face(FONT, 0, 1); c.set_font_size(size); w = c.text_extents(s)[2] + 70
    c.set_source_rgba(*col, min(1, k * 1.5)); c.set_line_width(9); rrect(c, -w / 2, -size * 0.85, w, size * 1.4, 18); c.stroke()
    text(c, s, 0, size * 0.33, size, col, alpha=min(1, k * 1.5)); c.restore()

def clock_tag(c, s, x, y, col):
    chip(c, s, x, y, 1, col, WHITE, 38)

def scene(c, si, lt, dur, t):
    if si == 0:
        # text hook from frame 1 + "before state" split screen (clean vs panda)
        big_head(c, 0.94 + 0.06 * ease(lt / 0.25), 340, "SUBAH KAJAL", 124)
        tilt(c, "DOPAHAR = PANDA?", W / 2, 465, 1, 66, HOT)
        c.set_source_rgba(1, 1, 1, .08); rrect(c, 70, 560, 450, 560, 36); c.fill(); rrect(c, 560, 560, 450, 560, 36); c.fill()
        eye(c, 295, 820, 0.78, 0, 10, 0, t)
        sm = 0.75 + 0.25 * ease(lt / 1.2)
        eye(c, 785, 820, 0.78, sm, 14, 0, t)
        clock_tag(c, "9 AM", 295, 620, (0.2, 0.55, 0.9)); clock_tag(c, "2 PM", 785, 620, RED)
        tick(c, 295, 1040, 44); cross(c, 785, 1040, 44)
        q = ct(0, 2)
        tilt(c, "SHAAM TAK TIKAANA HAI?", W / 2, 1270, (lt - q) / 0.35, 52, (1, 1, 1), BLACK, 0.03)
    elif si == 1:
        big_head(c, pop((lt + .05) / 0.4), 360, "GALTI TEL KI!", 120)
        q = ct(1, 1); r = ct(1, 2)
        eye(c, W / 2, 760, 1.15 * pop((lt - .05) / .4), 0.4, 12, ease((lt - q + .2) / .4), t)
        if lt > q:
            for i in range(3): drop(c, W / 2 - 160 + i * 150, 560 + 12 * math.sin(t * 4 + i), 1.3 * pop((lt - q - i * .1) / .3), OIL, .95)
            chip(c, "Palkon ka TEL", W / 2, 1010, (lt - q - .2) / .35, PINK, WHITE, 50)
        chip(c, "4 SACH", W / 2, 1140, (lt - r) / 0.35, BLACK, GOLD, 66)
        tilt(c, "#4 = MUMMY KO BHEJO", W / 2, 1290, (lt - r - .8) / 0.35, 52, HOT)
    elif si == 2:
        number_badge(c, 1, lt); q = ct(2, 1); r = ct(2, 2)
        eye(c, W / 2, 800, 1.0 * pop((lt - .05) / .35), 0, 10, max(0, 1 - ease((lt - q) / .8)) if lt > q else 1, t)
        if lt > q:
            k = pop((lt - q) / .35)
            compact(c, 230, 1060, 0.9 * k, t)
            bx = W / 2 + 60 + 60 * math.sin(t * 5); brush(c, bx, 650, 1.1 * k, 0.5)
            particles(c, W / 2, 680, t, ease((lt - q) / .3))
            chip(c, "Halka POWDER", 760, 1060, (lt - q - .2) / .35, PINK, WHITE, 48)
        chip(c, "Kajal se PEHLE", W / 2, 1160, (lt - .3) / .35, BLACK, GOLD, 46)
        if lt > r:
            tilt(c, "TEL SOKHEGA, LINE TIKEGI", W / 2, 1280, (lt - r) / .35, 50, GOLD, BLACK, -0.02, 940)
            tick(c, W / 2 + 330, 800, 54 * pop((lt - r - .2) / .3))
    elif si == 3:
        number_badge(c, 2, lt); q = ct(3, 1)
        c.set_source_rgba(1, 0.2, 0.2, .12); rrect(c, 70, 560, 450, 560, 36); c.fill()
        eye(c, 295, 780, 0.78 * pop((lt - .05) / .35), 0.55, 34, 0, t)
        chip(c, "MOTI LINE", 295, 1010, (lt - .3) / .35, RED, WHITE, 44)
        if lt > .5: cross(c, 470, 610, 46 * pop((lt - .5) / .3))
        if lt > q:
            c.set_source_rgba(.2, .8, .4, .12 * ease((lt - q) / .3)); rrect(c, 560, 560, 450, 560, 36); c.fill()
            eye(c, 785, 780, 0.78 * pop((lt - q) / .35), 0, 8, 0, t)
            shadow_pan(c, 915, 650, 0.78 * pop((lt - q - .2) / .35))
            chip(c, "PATLI + SET", 785, 1010, (lt - q - .3) / .35, GREEN, WHITE, 44)
            tilt(c, "Upar kaali eyeshadow = LOCK", W / 2, 1270, (lt - q - .7) / .35, 46, BLACK, GOLD, 0.02, 940)
    elif si == 4:
        number_badge(c, 3, lt); q = ct(4, 1); r = ct(4, 2)
        eye(c, W / 2 + 60, 790, 1.15 * pop((lt - .05) / .35), 0, 10, 0, t, inner_glow=ease((lt - q + .3) / .4))
        ix = W / 2 + 60 - 240 * 1.15
        if lt > .3:
            c.set_source_rgba(*GOLD, 1); c.set_line_width(8); c.arc(ix, 790, 95 * pop((lt - .3) / .3), 0, 6.29); c.stroke()
            chip(c, "ANDAR KA KONA: CHHODO", W / 2 + 80, 1060, (lt - .5) / .35, RED, WHITE, 44)
        if lt > q:
            for i in range(3): drop(c, ix - 10 + i * 20, 880 + (t * 160 + i * 50) % 130, 0.8, (0.6, 0.88, 1), .9)
        if lt > r:
            k = pop((lt - r) / .35)
            ripple(c, 175, 1270, t, ease((lt - r) / .3)); swim_ring(c, 175, 1270, 55 * k)
            pencil(c, 185, 1230, 0.4 * k, -1.2)
            tilt(c, "SWIMMING POOL NAHI!", W / 2 + 95, 1270, (lt - r - .2) / .35, 56, GOLD, BLACK, -0.03, 780)
    elif si == 5:
        # payoff: strongest treatment, pays off "#4 Mummy ko bhejo"
        number_badge(c, 4, lt)
        if lt < .3: c.set_source_rgba(*GOLD, .45 * (1 - lt / .3)); c.paint()
        q = ct(5, 1); r = ct(5, 2)
        rg = cairo.RadialGradient(W / 2, 800, 0, W / 2, 800, 480); rg.add_color_stop_rgba(0, 1, .25, .25, .28 if lt > q else .1); rg.add_color_stop_rgba(1, 1, .2, .2, 0)
        c.set_source(rg); c.paint()
        jar_unlabeled(c, 300, 760, 1.1 * pop((lt - .1) / .35))
        chip(c, "Surma / ghar ka kajal", 300, 1060, (lt - .4) / .35, BLACK, GOLD, 34)
        if lt > q:
            stamp(c, "LEAD?", 300, 740, (lt - q) / .35, -0.2, RED, 84)
            pencil(c, 790, 760, 0.85 * pop((lt - q - .3) / .35), -1.1, "LABEL")
            if lt > q + .6: tick(c, 900, 600, 46 * pop((lt - q - .6) / .3))
            chip(c, "LABEL padho", 790, 1060, (lt - q - .5) / .35, GREEN, WHITE, 40)
        if lt > r:
            k = pop((lt - r) / .35)
            c.save(); c.translate(W / 2, 1255); c.scale(k, k)
            c.set_source_rgba(*RED, 1); rrect(c, -440, -78, 880, 156, 40); c.fill()
            c.set_source_rgba(1, 1, 1, 1); c.set_line_width(5); rrect(c, -440, -78, 880, 156, 40); c.stroke()
            text(c, "BACHCHON KI AANKH: NAHIN", 0, 4, 52, WHITE)
            text(c, "Source: US FDA lead warning", 0, 52, 28, (1, .9, .9)); c.restore()
    elif si == 6:
        q, f = ct(6, 1), ct(6, 3); sv = ct(6, 2)
        if lt < sv:
            pencil(c, W / 2, 560, 1.0 * pop((lt + .03) / .35), -0.25)
            for i in range(5): sparkle(c, W / 2 - 300 + i * 150, 330 + 40 * (i % 2), 26 + 8 * math.sin(t * 5 + i), GOLD, ease((lt - .3) / .3))
            big_head(c, pop((lt - .2) / .35), 830, "PATCH TEST", 126)
            chip(c, "Naya kajal? Pehle yeh!", W / 2, 950, (lt - .5) / .35, BLACK, GOLD, 46)
            chip(c, "Jalan ho? DOCTOR se milo", W / 2, 1120, (lt - q) / .35, (1, 1, 1), BLACK, 44)
        else:
            eye(c, W / 2, 520, 0.7, 0, 10, 0, t)
            for i in range(5): sparkle(c, W / 2 - 300 + i * 150, 330 + 40 * (i % 2), 26 + 8 * math.sin(t * 5 + i), GOLD)
            big_head(c, pop((lt - sv) / .35), 840, "SAVE KARO", 140)
            chip(c, "Agli party se pehle", W / 2, 940, (lt - sv - .3) / .35, BLACK, GOLD, 46)
            k = pop((lt - f + .1) / .4) if lt > f - .1 else 0
            if k > 0:
                pul = 1 + 0.05 * math.sin(t * 7)
                c.save(); c.translate(W / 2, 1110); c.scale(k * pul, k * pul)
                g = cairo.LinearGradient(-300, 0, 300, 0); g.add_color_stop_rgb(0, *HOT); g.add_color_stop_rgb(1, 1, 0.45, 0.7)
                c.set_source(g); rrect(c, -300, -80, 600, 160, 80); c.fill()
                c.set_source_rgba(*GOLD, 1); c.set_line_width(5); rrect(c, -300, -80, 600, 160, 80); c.stroke()
                text(c, "+ FOLLOW", 0, 26, 76, WHITE); c.restore()
                text(c, "@beautywali_didi", W / 2, 1260, 50, GOLD, alpha=ease((lt - f - .2) / .3))
                chip(c, "Mummy ko SHARE karo", W / 2, 1370, (lt - f - .4) / .35, PINK, WHITE, 40)

surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
only = [int(a) for a in sys.argv[1:]]
frames = only if only else range(N)
if not only:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", "voice_music.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", "out/beautywali_didi_ep06_kajal.mp4"], stdin=subprocess.PIPE)
for f in frames:
    t = f / FPS
    si = max(i for i in range(7) if starts[i] <= t)
    lt = t - starts[si]; dur = starts[si + 1] - starts[si]
    background(c, t)
    # scene transition flash
    scene(c, si, lt, dur, t)
    if lt < 0.12 and si > 0:
        c.set_source_rgba(1, 0.85, 0.95, 0.5 * (1 - lt / 0.12)); c.paint()
    logo(c, t); caption(c, si, lt, dur); follow_bar(c, t)
    surf.flush()
    if only: surf.write_to_png(f"out/f{f}.png")
    else: p.stdin.write(bytes(surf.get_data()))
if not only:
    p.stdin.close(); p.wait()

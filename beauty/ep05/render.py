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
    [("Flakes se chhutkaara chahiye?", 0), ("DANDRUFF hai ya sirf DRY SCALP?", 1)],
    [("Dono ka ilaaj ALAG hai", 0), ("Aaj 4 SACH", 1), ("aur #4 aapke SHAMPOO ka hai!", 2)],
    [("Chhote, sookhe, safed flakes", 0), ("= DRY SCALP ho sakta hai", 1), ("Bade, chipchipe, peele = DANDRUFF", 2)],
    [("Doosra: dandruff pe bhaari tel?", 0), ("Scalp ke yeast ki PARTY!", 1)],
    [("Teesra: GARAM paani band", 0), ("Gunguna paani = kam sookha scalp", 1)],
    [("Chautha: anti-dandruff shampoo", 0), ("Scalp pe 5 MINUTE rakho, phir dho lo", 1)],
    [("2-4 hafte mein farak dikh sakta hai", 0), ("Naya shampoo? Patch test pehle!", 1), ("Hair wash se pehle SAVE karo", 2), ("Beautywali Didi ko FOLLOW karo", 3)],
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


DRYF = (0.97, 0.97, 1.0); OILYF = (0.98, 0.85, 0.45)
SKIN = (0.86, 0.62, 0.48); HAIRC = (0.12, 0.07, 0.06)

def head(c, x, y, s, a=1):
    """back-of-head view with parting; scalp visible in centre"""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgba(*SKIN, a); rrect(c, -70, 150, 140, 120, 30); c.fill()          # neck
    c.set_source_rgba(0.08, 0.06, 0.09, a)                                             # black sweater shoulders
    c.move_to(-330, 420); c.curve_to(-320, 280, -200, 240, -80, 230); c.line_to(80, 230); c.curve_to(200, 240, 320, 280, 330, 420); c.close_path(); c.fill()
    c.set_source_rgba(*HAIRC, a); c.arc(0, 0, 210, 0, 6.29); c.fill()                 # hair
    c.set_source_rgba(*SKIN, a); c.set_line_width(16); c.set_line_cap(1); c.move_to(0, -200); c.line_to(0, 120); c.stroke()  # parting
    c.set_source_rgba(0.35, 0.22, 0.18, a); c.set_line_width(5)
    for k in range(-4, 5):
        if k == 0: continue
        c.move_to(k * 12, -190); c.curve_to(k * 50, -60, k * 46, 60, k * 30, 170); c.stroke()
    c.restore()

def flakes(c, x, y, s, kind, n, a, t=0, spread=(170, 200), fall=False, seed=3):
    rnd = random.Random(seed)
    for i in range(n):
        fx = x + rnd.uniform(-spread[0], spread[0]) * s; fy = y + rnd.uniform(-spread[1], spread[1]) * s
        if fall: fy += ((t * 90 + i * 37) % 260) * s
        if kind == "dry":
            r = rnd.uniform(4, 8) * s; c.set_source_rgba(*DRYF, a); c.arc(fx, fy, r, 0, 6.29); c.fill()
        else:
            r = rnd.uniform(11, 20) * s; c.save(); c.translate(fx, fy); c.rotate(rnd.uniform(0, 3)); c.scale(1, 0.65)
            c.set_source_rgba(*OILYF, a); c.arc(0, 0, r, 0, 6.29); c.fill()
            c.set_source_rgba(1, 1, 1, 0.55 * a); c.arc(-r * .3, -r * .3, r * .3, 0, 6.29); c.fill(); c.restore()

def magnifier(c, x, y, r, a=1):
    c.set_source_rgba(1, 1, 1, 0.12 * a); c.arc(x, y, r, 0, 6.29); c.fill()
    c.set_source_rgba(*GOLD, a); c.set_line_width(14); c.arc(x, y, r, 0, 6.29); c.stroke()
    c.set_line_width(26); c.set_line_cap(1); c.move_to(x + r * .72, y + r * .72); c.line_to(x + r * 1.25, y + r * 1.25); c.stroke()

def yeast(c, x, y, r, t, i, a=1):
    bob = 10 * math.sin(t * 9 + i)
    c.set_source_rgba(0.75, 0.9, 0.35, a); c.arc(x, y + bob, r, 0, 6.29); c.fill()
    c.set_source_rgba(0.1, 0.1, 0.1, a); c.arc(x - r * .3, y + bob - r * .15, r * .11, 0, 6.29); c.fill(); c.arc(x + r * .3, y + bob - r * .15, r * .11, 0, 6.29); c.fill()
    c.set_line_width(r * .09); c.arc(x, y + bob + r * .1, r * .35, 0.2, math.pi - .2); c.stroke()
    # party hat
    c.set_source_rgba(*HOT, a); c.move_to(x - r * .45, y + bob - r * .8); c.line_to(x + r * .45, y + bob - r * .8); c.line_to(x + r * .1 * math.sin(t * 6 + i), y + bob - r * 1.75); c.close_path(); c.fill()
    c.set_source_rgba(*GOLD, a); c.arc(x + r * .1 * math.sin(t * 6 + i), y + bob - r * 1.75, r * .14, 0, 6.29); c.fill()

def confetti(c, t, a, cx=W / 2, cy=800):
    rnd = random.Random(5)
    for i in range(40):
        ang = rnd.uniform(0, 6.28); sp = rnd.uniform(120, 420); col = rnd.choice([GOLD, PINK, WHITE, (0.4, 0.8, 1)])
        d = (t * 0.6 + rnd.uniform(0, 1)) % 1
        x = cx + math.cos(ang) * sp * d; y = cy + math.sin(ang) * sp * d + 200 * d * d
        c.save(); c.translate(x, y); c.rotate(t * 5 + i); c.set_source_rgba(*col, a * (1 - d)); c.rectangle(-9, -4, 18, 8); c.fill(); c.restore()

def tap(c, x, y, s, hot, t, a=1):
    c.save(); c.translate(x, y); c.scale(s, s)
    g = cairo.LinearGradient(0, -60, 0, 0); g.add_color_stop_rgba(0, 0.9, 0.9, 0.95, a); g.add_color_stop_rgba(1, 0.55, 0.58, 0.65, a)
    c.set_source(g); rrect(c, -130, -70, 200, 50, 18); c.fill(); rrect(c, 30, -70, 50, 120, 14); c.fill()
    col = (1, 0.35, 0.25) if hot else (0.45, 0.8, 1)
    for i in range(6):
        yy = 70 + ((t * 300 + i * 50) % 300); c.set_source_rgba(*col, 0.85 * a); c.arc(55, yy, 12, 0, 6.29); c.fill()
    if hot:
        c.set_source_rgba(1, 1, 1, 0.35 * a); c.set_line_width(10); c.set_line_cap(1)
        for k in range(3):
            ox = k * 45 - 10; c.move_to(ox, 330); c.curve_to(ox + 30, 280 - 20 * math.sin(t * 3 + k), ox - 30, 230, ox, 180); c.stroke()
    c.restore()

def thermo(c, x, y, s, hot, a=1):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgba(1, 1, 1, a); rrect(c, -22, -150, 44, 220, 22); c.fill(); c.arc(0, 90, 42, 0, 6.29); c.fill()
    col = (0.95, 0.2, 0.2) if hot else (1, 0.65, 0.2)
    c.set_source_rgba(*col, a); c.arc(0, 90, 30, 0, 6.29); c.fill(); top = -130 if hot else -40
    rrect(c, -10, top, 20, 110 - top, 10); c.fill(); c.restore()

def shampoo(c, x, y, s, a=1):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgba(*BLACK, a); rrect(c, -40, -250, 80, 70, 10); c.fill(); rrect(c, -14, -290, 70, 30, 8); c.fill()
    g = cairo.LinearGradient(-110, 0, 110, 0); g.add_color_stop_rgba(0, 0.1, 0.45, 0.75, a); g.add_color_stop_rgba(0.4, 0.55, 0.85, 1, a); g.add_color_stop_rgba(1, 0.05, 0.3, 0.6, a)
    c.set_source(g); rrect(c, -110, -185, 220, 400, 60); c.fill()
    c.set_source_rgba(1, 1, 1, 0.93 * a); rrect(c, -82, -60, 164, 160, 14); c.fill()
    text(c, "ANTI", 0, -10, 40, (0.05, 0.3, 0.6), alpha=a); text(c, "DANDRUFF", 0, 34, 30, (0.05, 0.3, 0.6), alpha=a); text(c, "SHAMPOO", 0, 76, 26, BLACK, alpha=a)
    c.set_source_rgba(1, 1, 1, 0.4 * a); rrect(c, -92, -160, 16, 330, 8); c.fill(); c.restore()

def timer(c, x, y, r, frac, label, a=1):
    c.set_source_rgba(*BLACK, 0.85 * a); c.arc(x, y, r, 0, 6.29); c.fill()
    c.set_source_rgba(*GOLD, a); c.set_line_width(r * 0.16); c.arc(x, y, r * 0.86, -math.pi / 2, -math.pi / 2 + 6.283 * frac); c.stroke()
    text(c, label, x, y + r * 0.2, r * 0.55, WHITE, alpha=a)

def bubbles(c, x, y, t, a=1, n=10):
    rnd = random.Random(8)
    for i in range(n):
        bx = x + rnd.uniform(-200, 200) + 12 * math.sin(t * 2 + i); by = y + rnd.uniform(-120, 80) - (t * 40 + i * 20) % 120
        r = rnd.uniform(14, 34); c.set_source_rgba(1, 1, 1, 0.25 * a); c.arc(bx, by, r, 0, 6.29); c.fill()
        c.set_source_rgba(1, 1, 1, 0.7 * a); c.set_line_width(3); c.arc(bx, by, r, 0, 6.29); c.stroke()

def calendar(c, x, y, s, a=1):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgba(1, 1, 1, a); rrect(c, -150, -120, 300, 260, 26); c.fill()
    c.set_source_rgba(*HOT, a); rrect(c, -150, -120, 300, 80, 26); c.fill(); c.rectangle(-150, -70, 300, 30); c.fill()
    text(c, "2-4", 0, 60, 96, BLACK, alpha=a); text(c, "HAFTE", 0, 118, 40, HOT, alpha=a)
    text(c, "PATIENCE", 0, -66, 30, WHITE, alpha=a); c.restore()

def scene(c, si, lt, dur, t):
    if si == 0:
        # text hook on screen from frame 1
        big_head(c, 0.92 + 0.08 * ease(lt / 0.25), 360, "DANDRUFF", 138)
        tilt(c, "YA DRY SCALP?", W / 2, 480, 1, 64, HOT)
        z = 1.25 + 0.08 * ease(lt / max(dur, .1))
        head(c, W / 2, 830, z)
        flakes(c, W / 2, 800, z, "dry", 40, 1, t, (150, 150), seed=1)
        flakes(c, W / 2, 1180, z, "dry", 26, 0.9, t, (220, 30), fall=False, seed=2)  # flakes on black sweater
        q = ct(0, 1)
        tilt(c, "Kaale sweater pe 'BARF'?", W / 2, 1290, (lt - 0.6) / 0.35, 50, (1, 1, 1), BLACK, 0.03)
        if lt > q: magnifier(c, W / 2 + 230, 730, 110 * pop((lt - q) / 0.35))
    elif si == 1:
        big_head(c, pop((lt + .05) / 0.4), 380, "ILAAJ ALAG!", 130)
        k = pop((lt - .1) / .4)
        c.set_source_rgba(1, 1, 1, .10 * ease(lt / .3)); rrect(c, 80, 500, 440, 520, 36); c.fill(); rrect(c, 560, 500, 440, 520, 36); c.fill()
        flakes(c, 300, 720, k, "dry", 30, 1, t, (140, 120), seed=4); flakes(c, 780, 720, k, "oily", 16, 1, t, (140, 120), seed=5)
        chip(c, "DRY SCALP", 300, 930, (lt - .3) / .35, (0.2, 0.55, 0.9), WHITE, 42)
        chip(c, "DANDRUFF", 780, 930, (lt - .5) / .35, HOT, WHITE, 42)
        text(c, "VS", W / 2, 770, 70, GOLD, alpha=ease((lt - .4) / .3))
        q = ct(1, 1)
        chip(c, "4 SACH", W / 2, 1130, (lt - q) / 0.35, BLACK, GOLD, 66)
        tilt(c, "#4 = AAPKA SHAMPOO", W / 2, 1300, (lt - ct(1, 2)) / 0.35, 52, HOT)
        for i in range(6):
            a = t * 1.2 + i * 1.047; sparkle(c, W / 2 + 430 * math.cos(a), 760 + 320 * math.sin(a), 20, GOLD, 0.8 * ease(lt / 0.5))
    elif si == 2:
        number_badge(c, 1, lt); q = ct(2, 1); r2 = ct(2, 2)
        # left: dry flakes zoom
        kl = pop((lt - .1) / .35)
        magnifier(c, 300, 760, 170 * kl)
        if kl > 0.3: flakes(c, 300, 760, kl, "dry", 22, 1, t, (110, 110), seed=6)
        chip(c, "Chhote, sookhe, SAFED", 300, 1010, (lt - .5) / .35, (0.2, 0.55, 0.9), WHITE, 34)
        chip(c, "= DRY SCALP?", 300, 1110, (lt - q) / .35, WHITE, (0.1, 0.3, 0.6), 40)
        kr = pop((lt - r2) / .35) if lt > r2 else 0
        if kr > 0:
            magnifier(c, 780, 760, 170 * kr)
            if kr > 0.3: flakes(c, 780, 760, kr, "oily", 12, 1, t, (100, 100), seed=7)
            chip(c, "Bade, chipchipe, PEELE", 780, 1010, (lt - r2 - .2) / .35, HOT, WHITE, 34)
            chip(c, "= DANDRUFF", 780, 1110, (lt - r2 - .5) / .35, BLACK, GOLD, 40)
        tilt(c, "Pehchaan pehle, ilaaj baad mein", W / 2, 1280, (lt - r2 - .9) / .35, 44, (1, 1, 1), BLACK, -0.02, 920)
    elif si == 3:
        number_badge(c, 2, lt); q = ct(3, 1)
        oil_bottle(c, W / 2 - 220, 830, 1.2 * pop((lt - .1) / .35), "BHAARI")
        if lt < q + .2:
            for i in range(4): drop(c, W / 2 - 120 + i * 40, 1000 + (t * 200 + i * 60) % 120, 1.1 * ease((lt - .4) / .3) + .001, OIL, .95)
        chip(c, "Dandruff pe BHAARI TEL?", W / 2, 1120, (lt - 0.6) / 0.35, PINK, WHITE, 52)
        if lt > q:
            # payoff joke: yeast party
            confetti(c, t, ease((lt - q) / .3), W / 2 + 200, 760)
            for i in range(3): yeast(c, W / 2 + 120 + i * 120, 820 - (i % 2) * 120, 52 * pop((lt - q - i * .15) / .3), t, i)
            tilt(c, "YEAST KI PARTY!", W / 2, 1280, (lt - q - .2) / .35, 60, GOLD, BLACK, -0.03)
            if lt > q + .5: cross(c, W / 2 - 220, 560, 56 * pop((lt - q - .5) / .3))
    elif si == 4:
        number_badge(c, 3, lt); q = ct(4, 1)
        c.set_source_rgba(1, 0.2, 0.2, .14 * ease(lt / .3)); rrect(c, 80, 540, 440, 520, 36); c.fill()
        tap(c, 330, 640, 1.0 * pop((lt - .1) / .35), True, t); thermo(c, 160, 820, .8 * pop((lt - .2) / .35), True)
        chip(c, "GARAM: band", 300, 1130, (lt - .5) / .35, RED, WHITE, 46)
        if lt > .7: cross(c, 470, 600, 50 * pop((lt - .7) / .3))
        if lt > q:
            m = ease((lt - q) / .3); c.set_source_rgba(.3, .7, 1, .16 * m); rrect(c, 560, 540, 440, 520, 36); c.fill()
            tap(c, 810, 640, 1.0 * pop((lt - q) / .35), False, t); thermo(c, 640, 820, .8 * pop((lt - q - .1) / .35), False)
            chip(c, "GUNGUNA: haan", 780, 1130, (lt - q - .3) / .35, (0.2, 0.7, 0.4), WHITE, 46)
            tilt(c, "Scalp kam sookhega", W / 2, 1290, (lt - q - .6) / .35, 52, BLACK, GOLD, 0.02)
    elif si == 5:
        # payoff: strongest treatment, pays off "#4 = aapka shampoo"
        number_badge(c, 4, lt)
        if lt < .3: c.set_source_rgba(*GOLD, .45 * (1 - lt / .3)); c.paint()
        rg = cairo.RadialGradient(W / 2, 820, 0, W / 2, 820, 460); rg.add_color_stop_rgba(0, 1, .85, .4, .35); rg.add_color_stop_rgba(1, 1, .8, .3, 0)
        c.set_source(rg); c.paint()
        q = ct(5, 1)
        shampoo(c, W / 2 - 200, 850, 1.15 * pop((lt - .1) / .35))
        bubbles(c, W / 2 - 230, 760, t, ease((lt - .4) / .4))
        if lt > q:
            frac = min(1, (lt - q) / 1.6)
            timer(c, W / 2 + 230, 780, 170 * pop((lt - q) / .35), frac, "5:00")
            chip(c, "5 MINUTE rakho", W / 2 + 230, 1010, (lt - q - .3) / .35, HOT, WHITE, 44)
        chip(c, "Scalp pe lagao, baalon pe nahi", W / 2, 1150, (lt - .7) / .35, PINK, WHITE, 40)
        tilt(c, "PHIR DHO LO", W / 2, 1290, (lt - q - .9) / .35, 60, GOLD, BLACK, -0.03)
    elif si == 6:
        q, f = ct(6, 1), ct(6, 3); sv = ct(6, 2)
        if lt < sv:
            calendar(c, W / 2, 560, 1.15 * pop((lt + .03) / .35))
            for i in range(5): sparkle(c, W / 2 - 300 + i * 150, 330 + 40 * (i % 2), 26 + 8 * math.sin(t * 5 + i), GOLD, ease((lt - .3) / .3))
            chip(c, "Farak dikh sakta hai", W / 2, 820, (lt - .4) / .35, PINK, WHITE, 52)
            big_head(c, pop((lt - q) / .35) if lt > q else 0, 1060, "PATCH TEST", 126)
            chip(c, "Naya shampoo? Pehle yeh!", W / 2, 1180, (lt - q - .3) / .35, BLACK, GOLD, 46)
            chip(c, "Khujli na jaaye? Dermat se milo", W / 2, 1300, (lt - q - .6) / .35, (1, 1, 1), BLACK, 36)
        else:
            shampoo(c, W / 2, 520, .75)
            for i in range(5): sparkle(c, W / 2 - 300 + i * 150, 330 + 40 * (i % 2), 26 + 8 * math.sin(t * 5 + i), GOLD)
            big_head(c, pop((lt - sv) / .35), 840, "SAVE KARO", 140)
            chip(c, "Agli hair wash se pehle", W / 2, 940, (lt - sv - .3) / .35, BLACK, GOLD, 46)
            k = pop((lt - f + .1) / .4) if lt > f - .1 else 0
            if k > 0:
                pul = 1 + 0.05 * math.sin(t * 7)
                c.save(); c.translate(W / 2, 1130); c.scale(k * pul, k * pul)
                g = cairo.LinearGradient(-300, 0, 300, 0); g.add_color_stop_rgb(0, *HOT); g.add_color_stop_rgb(1, 1, 0.45, 0.7)
                c.set_source(g); rrect(c, -300, -80, 600, 160, 80); c.fill()
                c.set_source_rgba(*GOLD, 1); c.set_line_width(5); rrect(c, -300, -80, 600, 160, 80); c.stroke()
                text(c, "+ FOLLOW", 0, 26, 76, WHITE); c.restore()
                text(c, "@beautywali_didi", W / 2, 1290, 50, GOLD, alpha=ease((lt - f - .2) / .3))

surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
only = [int(a) for a in sys.argv[1:]]
frames = only if only else range(N)
if not only:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", "voice.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", "out/beautywali_didi_ep05_dandruff.mp4"], stdin=subprocess.PIPE)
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

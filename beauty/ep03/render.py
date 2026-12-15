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
    [("Silky baal, bina dandruff?", 0), ("Champi galat kar rahe ho?", 2)],
    [("Mummy: raat bhar tel lagao!", 0), ("Aaj todte hain 4 MYTHS", 1), ("aur #4 Mummy wala hai!", 3)],
    [("Pehla sach: tel baal ugata NAHI", 0), ("par wash se pehle nariyal tel", 2), ("tootna kam kar sakta hai", 2.55)],
    [("Doosra: dandruff hai?", 0), ("Scalp pe tel AVOID karo", 2), ("Dandruff badh sakta hai", 3)],
    [("Teesra: thoda sa tel", 0), ("sirf lengths + ends pe", 2), ("Baal hain, PAKODE nahi talne!", 3)],
    [("Chautha: raat bhar? Zaroori nahi!", 0), ("1-2 ghante kaafi ho sakte hain", 2), ("phir MILD shampoo", 3)],
    [("Soft + shiny baal ho sakte hain", 0), ("Naya oil? Patch test pehle!", 1), ("Save karo + Follow karo", 3)],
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

def scene(c, si, lt, dur, t):
    if si == 0:
        # TEXT HOOK visible from frame 1 (starts at 90% size, settles)
        k = 0.9 + 0.1 * ease(lt / 0.25)
        c.save(); c.translate(W / 2, 400); c.scale(k, k); gold_text(c, "RAAT BHAR TEL?", 0, 0, fit(c, "RAAT BHAR TEL?", 118, W - 160)); c.restore()
        cross(c, W / 2, 500, 52 * k)
        hair(c, W / 2, 600, 500, t, a=ease(lt / 0.3))
        for i in range(5):
            drop(c, W / 2 - 160 + i * 80, 560 + ((lt * 300 + i * 90) % 480), 1.0, OIL, 0.9 * ease(lt / 0.3))
        k3 = pop((lt - 1.1) / 0.4)
        if k3 > 0:
            c.save(); c.translate(W / 2, 1230); c.scale(k3, k3); c.rotate(-0.04)
            c.set_source_rgba(*PINK, 1); rrect(c, -420, -80, 840, 130, 30); c.fill()
            text(c, "CHAMPI GALAT KAR RAHE HO?", 0, 6, 54, WHITE); c.restore()
    elif si == 1:
        k = pop(lt / 0.45); oil_bottle(c, W / 2, 880, 1.45 * k if k > 0 else 0.001)
        for i in range(6):
            a = t * 1.2 + i * 1.047; sparkle(c, W / 2 + 330 * math.cos(a), 860 + 300 * math.sin(a), 22, GOLD, 0.9 * ease(lt / 0.5))
        big_head(c, pop((lt - 0.15) / 0.45), 450, "HAIR OILING", 132)
        chip(c, "4 MYTHS", W / 2, 1240, (lt - (ct(1, 1) + 0.25)) / 0.35, BLACK, GOLD, 60)
        k = pop((lt - (ct(1, 2))) / 0.35)
        if k > 0:
            c.save(); c.translate(W / 2, 1370); c.scale(k, k); c.rotate(-0.04)
            c.set_source_rgba(*HOT, 1); rrect(c, -190, -50, 380, 100, 20); c.fill()
            text(c, "#4 = MUMMY WALA", 0, 14, 38, WHITE); c.restore()
    elif si == 2:
        number_badge(c, 1, lt)
        hair(c, W / 2 - 200, 600, 420, t, n=5, spread=24, a=ease((lt - 0.2) / 0.3))
        chip(c, "GROWTH?", W / 2 + 200, 680, (lt - 0.3) / 0.35, BLACK, WHITE, 44)
        if lt > 0.6: cross(c, W / 2 + 200, 800, 50 * pop((lt - 0.6) / 0.3))
        kc = pop((lt - (ct(2, 1))) / 0.4)
        if kc > 0: coconut(c, W / 2 + 200, 960, 80 * kc)
        chip(c, "Wash se PEHLE nariyal tel", W / 2, 1140, (lt - (ct(2, 1))) / 0.4, PINK, WHITE, 46)
        chip(c, "= Kam tootna", W / 2, 1280, (lt - (ct(2, 2))) / 0.4, BLACK, GOLD, 54)
    elif si == 3:
        number_badge(c, 2, lt)
        # scalp arc with flakes
        k = ease((lt - 0.2) / 0.4)
        c.set_source_rgba(0.98, 0.8, 0.68, k); c.arc(W / 2, 1050, 300, math.pi * 1.08, math.pi * 1.92); c.line_to(W / 2, 1050); c.close_path(); c.fill()
        random.seed(7)
        for i in range(18):
            fx = W / 2 + random.uniform(-230, 230); fy = 830 + random.uniform(-40, 60) + (lt * 60 * random.uniform(0.5, 1.5)) % 200
            c.set_source_rgba(1, 1, 1, 0.9 * k); c.arc(fx, fy, random.uniform(5, 11), 0, 6.29); c.fill()
        chip(c, "DANDRUFF?", W / 2, 640, (lt - 0.3) / 0.35, PINK, WHITE, 52)
        chip(c, "Scalp pe tel AVOID", W / 2, 1150, (lt - (ct(3, 1))) / 0.4, BLACK, GOLD, 52)
        if lt > (ct(3, 1)) + 0.3: cross(c, W / 2 + 330, 1050, 44 * pop((lt - (ct(3, 1)) - 0.3) / 0.3))
        chip(c, "Badh sakta hai", W / 2, 1290, (lt - (ct(3, 2))) / 0.4, WHITE, BLACK, 42)
    elif si == 4:
        number_badge(c, 3, lt)
        hair(c, W / 2, 560, 440, t, n=7, a=ease((lt - 0.1) / 0.3), drops_ends=ease((lt - 0.4) / 0.4))
        chip(c, "Sirf LENGTHS + ENDS", W / 2, 1100, (lt - ct(4, 1)) / 0.4, PINK, WHITE, 52)
        k = pop((lt - (ct(4, 2))) / 0.4)
        if k > 0:
            c.save(); c.translate(W / 2, 1265); c.scale(k, k); c.rotate(0.03)
            c.set_source_rgba(1, 1, 1, 0.96); rrect(c, -410, -62, 820, 114, 24); c.fill()
            text(c, "Baal hain, PAKODE nahi talne!", 0, 12, 44, BLACK); c.restore()
    elif si == 5:
        # PAYOFF: strongest treatment, pays off "Mummy wala" open loop
        number_badge(c, 4, lt)
        if lt < 0.25:
            c.set_source_rgba(*GOLD, 0.35 * (1 - lt / 0.25)); c.paint()
        k = pop((lt - 0.1) / 0.35)
        if k > 0:
            c.save(); c.translate(W / 2 + 260, 590); c.scale(k, k); c.rotate(-0.1)
            c.set_source_rgba(*RED, 1); c.set_line_width(7); rrect(c, -170, -46, 340, 92, 14); c.stroke()
            text(c, "MUMMY WALA", 0, 14, 40, RED); c.restore()
        mo = ease((lt - 0.2) / 0.3) * (1 - ease((lt - (ct(5, 1))) / 0.3))
        if mo > 0:
            moon(c, W / 2 - 180, 790, 110, mo); cross(c, W / 2 - 80, 870, 48, mo)
            big_head(c, mo, 1010, "RAAT BHAR?", 96)
        kc = pop((lt - (ct(5, 1))) / 0.4)
        if kc > 0:
            c.save(); c.translate(W / 2, 800); c.scale(kc, kc)
            c.set_source_rgba(1, 1, 1, 0.96); c.arc(0, 0, 160, 0, 6.29); c.fill()
            c.set_source_rgba(*GOLD, 1); c.set_line_width(14); c.arc(0, 0, 160, 0, 6.29); c.stroke()
            c.set_source_rgba(*PINK, 0.55); c.move_to(0, 0); c.arc(0, 0, 140, -math.pi / 2, -math.pi / 2 + math.pi / 3 * min(1, (lt - (ct(5, 1))) / 0.8)); c.close_path(); c.fill()
            c.set_line_cap(1); c.set_source_rgba(*BLACK, 1); c.set_line_width(12); c.move_to(0, 0); c.line_to(0, -90); c.stroke()
            c.restore()
            big_head(c, kc, 1080, "1-2 GHANTE", 110)
        chip(c, "Phir MILD SHAMPOO", W / 2, 1250, (lt - (ct(5, 2))) / 0.4, BLACK, GOLD, 50)
    elif si == 6:
        chip(c, "Soft + shiny baal", W / 2, 400, lt / 0.35, BLACK, GOLD, 48)
        big_head(c, pop((lt - (ct(6, 1))) / 0.4), 590, "PATCH TEST", 130)
        k = pop((lt - (ct(6, 2))) / 0.45)
        if k > 0:
            pul = 1 + 0.05 * math.sin(t * 7)
            c.save(); c.translate(W / 2, 880); c.scale(k * pul, k * pul)
            g = cairo.LinearGradient(-300, 0, 300, 0); g.add_color_stop_rgb(0, *HOT); g.add_color_stop_rgb(1, 1, 0.45, 0.7)
            c.set_source(g); rrect(c, -300, -80, 600, 160, 80); c.fill()
            c.set_source_rgba(*GOLD, 1); c.set_line_width(5); rrect(c, -300, -80, 600, 160, 80); c.stroke()
            text(c, "+ FOLLOW", 0, 26, 76, WHITE); c.restore()
            text(c, "@beautywali_didi", W / 2, 1030, 46, GOLD, alpha=ease((lt - (ct(6, 2)) - 0.3) / 0.4))
        chip(c, "SAVE karo, agli champi se pehle", W / 2, 1200, (lt - (ct(6, 2) + 0.35)) / 0.4, BLACK, GOLD, 40)

surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
only = [int(a) for a in sys.argv[1:]]
frames = only if only else range(N)
if not only:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", "voice.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", "out/beautywali_didi_ep03_hair_oiling.mp4"], stdin=subprocess.PIPE)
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

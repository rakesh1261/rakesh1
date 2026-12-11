import cairocffi as cairo, json, math, subprocess, sys, random
W, H, FPS = 1080, 1920, 30
T = json.load(open("timing.json")); TIM = T["timing"]; TOTAL = T["total"]
N = int(TOTAL * FPS)
PINK = (1.0, 0.18, 0.55); HOT = (0.93, 0.05, 0.45); GOLD = (1.0, 0.80, 0.30)
GOLD2 = (0.85, 0.60, 0.15); BLACK = (0.06, 0.02, 0.05); WHITE = (1, 1, 1)
FONT = "Poppins"

# scene boundaries: each scene starts at its voice line (first at 0) and runs to the next
starts = [0.0] + [TIM[i][0] - 0.12 for i in range(1, 7)] + [TOTAL]

CAPS = [
    [("Oily skin aur daag-dhabbe...", 0.0), ("dono ke liye EK hi ingredient?", 0.5)],
    [("Haan! NIACINAMIDE.", 0.0), ("Par sahi laga rahe ho?", 0.42)],
    [("Pehla sach: oil control,", 0.0), ("pores chhote, daag halke", 0.5)],
    [("Shuruaat 5% se karo.", 0.0), ("10% se jalan ho sakti hai", 0.45)],
    [("Vitamin C, retinol, sunscreen...", 0.0), ("sabke saath chal jaata hai!", 0.55)],
    [("Ek-do boond kaafi hai.", 0.0), ("Poori bottle = Miss India? Nahi!", 0.4)],
    [("Result 6-8 hafte mein.", 0.0), ("Patch test pehle! Follow karo", 0.4)],
]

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
    for s, f in segs:
        if lt >= f * dur: cur = s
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

def scene(c, si, lt, dur, t):
    if si == 0:
        k = pop(lt / 0.4); c.save(); c.translate(W / 2, 520); c.scale(k, k)
        gold_text(c, "OILY SKIN", 0, 0, 120); c.restore()
        k2 = pop((lt - 0.35) / 0.4)
        if k2 > 0:
            c.save(); c.translate(W / 2, 660); c.scale(k2, k2); text(c, "+ DAAG-DHABBE", 0, 0, 92, WHITE, stroke=BLACK, sw=12); c.restore()
        for i, dx in enumerate([-190, 0, 190]):
            kk = pop((lt - 0.7 - i * 0.12) / 0.35)
            if kk > 0: drop(c, W / 2 + dx, 900 + 12 * math.sin(t * 3 + i), 2.2 * kk, (0.99, 0.85, 0.55) if i != 1 else (0.95, 0.7, 0.85))
        k3 = pop((lt - 1.6) / 0.4)
        if k3 > 0:
            c.save(); c.translate(W / 2, 1160); c.scale(k3, k3); c.rotate(-0.04)
            c.set_source_rgba(*PINK, 1); rrect(c, -380, -80, 760, 130, 30); c.fill()
            text(c, "EK HI INGREDIENT?", 0, 6, 70, WHITE); c.restore()
    elif si == 1:
        k = pop(lt / 0.45); bottle(c, W / 2, 900, 1.6 * k if k > 0 else 0.001)
        for i in range(6):
            a = t * 1.2 + i * 1.047; sparkle(c, W / 2 + 330 * math.cos(a), 860 + 300 * math.sin(a), 22, GOLD, 0.9 * ease(lt / 0.5))
        k2 = pop((lt - 0.2) / 0.45)
        c.save(); c.translate(W / 2, 470); c.scale(k2, k2); gold_text(c, "NIACINAMIDE", 0, 0, fit(c, "NIACINAMIDE", 140, W - 140)); c.restore()
        chip(c, "Sahi laga rahe ho?", W / 2, 1300, (lt - 0.9) / 0.4, BLACK, GOLD, 52)
    elif si == 2:
        number_badge(c, 1, lt)
        items = ["Oil control", "Pores chhote dikhte", "Daag halke ho sakte"]
        for i, s in enumerate(items):
            k = (lt - 0.5 - i * 0.9) / 0.35
            if k > 0:
                y = 640 + i * 170; c.save(); c.translate(W / 2, y); sc = pop(k); c.scale(sc, sc)
                c.set_source_rgba(1, 1, 1, 0.95); rrect(c, -400, -66, 800, 132, 30); c.fill()
                c.set_source_rgba(*PINK, 1); c.arc(-320, 0, 40, 0, 6.29); c.fill()
                c.set_source_rgba(1, 1, 1, 1); c.set_line_width(9); c.move_to(-340, 2); c.line_to(-326, 18); c.line_to(-298, -14); c.stroke()
                text(c, s, -250, 18, 50, BLACK, anchor="l"); c.restore()
    elif si == 3:
        number_badge(c, 2, lt)
        k = pop((lt - 0.4) / 0.4)
        if k > 0:
            c.save(); c.translate(W / 2 - 210, 820); c.scale(k, k)
            c.set_source_rgba(0.2, 0.75, 0.45, 1); c.arc(0, 0, 170, 0, 6.29); c.fill()
            text(c, "5%", 0, 30, 110, WHITE); text(c, "START", 0, 100, 34, WHITE); c.restore()
        k = pop((lt - 1.6) / 0.4)
        if k > 0:
            c.save(); c.translate(W / 2 + 210, 820); c.scale(k, k)
            c.set_source_rgba(0.95, 0.35, 0.15, 1); c.arc(0, 0, 170, 0, 6.29); c.fill()
            text(c, "10%", 0, 30, 100, WHITE); text(c, "JALAN?", 0, 100, 34, WHITE); c.restore()
        chip(c, "Sensitive skin? Dheere chalo", W / 2, 1130, (lt - 2.4) / 0.4, BLACK, GOLD, 44)
    elif si == 4:
        number_badge(c, 3, lt)
        bottle(c, W / 2, 870, 0.95)
        for i, (s, ang) in enumerate([("Vitamin C", -2.4), ("Retinol", -0.74), ("Sunscreen", 1.57)]):
            k = (lt - 0.6 - i * 0.7) / 0.35
            if k > 0:
                x = W / 2 + 330 * math.cos(ang); y = 860 + 250 * math.sin(ang)
                c.set_source_rgba(*GOLD, 0.7 * ease(k)); c.set_line_width(5); c.set_dash([14, 10])
                c.move_to(W / 2, 860); c.line_to(x, y); c.stroke(); c.set_dash([])
                chip(c, s, x, y, k, PINK, WHITE, 42)
        chip(c, "SAB CHALEGA!", W / 2, 1220, (lt - 2.8) / 0.4, BLACK, GOLD, 56)
    elif si == 5:
        number_badge(c, 4, lt)
        # dropper with drops falling
        c.save(); c.translate(W / 2, 620)
        c.set_source_rgb(*BLACK); rrect(c, -30, -60, 60, 90, 28); c.fill()
        c.set_source_rgba(1, 0.85, 0.92, 0.9); rrect(c, -14, 30, 28, 120, 10); c.fill(); c.restore()
        for i in range(2):
            ph = (lt - 0.3 - i * 0.6)
            if ph > 0:
                yy = 790 + min(ph, 0.6) / 0.6 * 200; drop(c, W / 2, yy, 1.4, (0.98, 0.7, 0.85), 1)
        chip(c, "1-2 BOOND KAAFI", W / 2, 1080, (lt - 0.8) / 0.4, PINK, WHITE, 54)
        k = pop((lt - 2.0) / 0.4)
        if k > 0:
            c.save(); c.translate(W / 2, 1240); c.scale(k, k); c.rotate(0.03)
            c.set_source_rgba(1, 1, 1, 0.95); rrect(c, -400, -60, 800, 110, 24); c.fill()
            text(c, "Poori bottle = Miss India?", 0, 12, 44, BLACK)
            c.set_source_rgba(0.9, 0.1, 0.2, 0.85); c.set_line_width(6)
            c.move_to(-360, -2); c.line_to(360, -2); c.stroke(); c.restore()
    elif si == 6:
        k = pop(lt / 0.4); c.save(); c.translate(W / 2, 470); c.scale(k, k)
        text(c, "RESULT", 0, -90, 54, WHITE); gold_text(c, "6-8 HAFTE", 0, 40, 130); c.restore()
        chip(c, "Pehle PATCH TEST!", W / 2, 700, (lt - 0.6) / 0.4, PINK, WHITE, 54)
        k = pop((lt - 1.6) / 0.45)
        if k > 0:
            pul = 1 + 0.05 * math.sin(t * 7)
            c.save(); c.translate(W / 2, 960); c.scale(k * pul, k * pul)
            g = cairo.LinearGradient(-300, 0, 300, 0); g.add_color_stop_rgb(0, *HOT); g.add_color_stop_rgb(1, 1, 0.45, 0.7)
            c.set_source(g); rrect(c, -300, -80, 600, 160, 80); c.fill()
            c.set_source_rgba(*GOLD, 1); c.set_line_width(5); rrect(c, -300, -80, 600, 160, 80); c.stroke()
            text(c, "+ FOLLOW", 0, 26, 76, WHITE); c.restore()
            text(c, "@beautywali_didi", W / 2, 1110, 46, GOLD, alpha=ease((lt - 1.9) / 0.4))
        chip(c, "SAVE karo, kaam aayega", W / 2, 1250, (lt - 2.6) / 0.4, BLACK, GOLD, 42)

surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
only = [int(a) for a in sys.argv[1:]]
frames = only if only else range(N)
if not only:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", "voice.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", "out/beautywali_didi_ep01_niacinamide.mp4"], stdin=subprocess.PIPE)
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

"""Animações ilustrativas v2 (sem dados reais) para o README do perfil.
Uso: python gifs2.py <pasta_saida> [nome ...]"""
import math, random, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
ONLY = set(sys.argv[2:])
W, H = 960, 540; SW, SH = 480, 270
HD, FT = 60, 52; MY0, MY1 = HD, H - FT; MH = MY1 - MY0
NF = 54

SL = (22, 30, 36); SL2 = (36, 46, 54); MUT = (150, 163, 173); WH = (240, 244, 246); LT = (200, 208, 214)
AMB = (255, 183, 3); RED = (239, 71, 111); GRN = (6, 214, 160); CY = (17, 190, 235)
BLU = (58, 134, 255); ORN = (251, 133, 0); MAG = (232, 62, 200); YEL = (255, 221, 87)

def fnt(n, s): return ImageFont.truetype("C:/Windows/Fonts/" + n, s)
FB = fnt("segoeuib.ttf", 26); FR = fnt("segoeui.ttf", 21); FSM = fnt("segoeui.ttf", 18)
FSB = fnt("seguisb.ttf", 19); FBIG = fnt("segoeuib.ttf", 34); FXS = fnt("seguisb.ttf", 15)

def ease(t): t = max(0.0, min(1.0, t)); return 0.5 - 0.5 * math.cos(math.pi * t)
def seg(t, a, b): return ease((t - a) / (b - a))
def lerp(a, b, u): return a + (b - a) * u
def mix(c1, c2, u): return tuple(int(lerp(a, b, u)) for a, b in zip(c1, c2))

# ---------------------------------------------------------------- texturas
def noise(w, h, seed, octv=5, base=6, pers=0.55):
    rng = np.random.default_rng(seed); acc = np.zeros((h, w), np.float32); amp = 1.0; tot = 0.0
    for o in range(octv):
        n = base * 2 ** o
        a = rng.random((max(2, int(n * h / w) + 2), n + 2)).astype(np.float32)
        acc += amp * np.asarray(Image.fromarray(a, "F").resize((w, h), Image.BICUBIC)); tot += amp; amp *= pers
    acc /= tot; return (acc - acc.min()) / (acc.max() - acc.min() + 1e-9)

def cmap(v, stops):
    out = np.zeros(v.shape + (3,), np.float32); xs = [s[0] for s in stops]
    for c in range(3): out[..., c] = np.interp(v, xs, [s[1][c] for s in stops])
    return Image.fromarray(out.clip(0, 255).astype(np.uint8), "RGB")

def soil(w, h, seed):
    v = 0.7 * noise(w, h, seed, 5, 4) + 0.3 * noise(w, h, seed + 1, 3, 60)
    return cmap(v, [(0, (132, 104, 74)), (0.5, (176, 145, 104)), (1, (206, 180, 138))])

def forest_floor(w, h, seed):
    v = 0.7 * noise(w, h, seed, 5, 5) + 0.3 * noise(w, h, seed + 1, 3, 50)
    return cmap(v, [(0, (22, 44, 26)), (0.6, (40, 72, 38)), (1, (70, 100, 52))])

_SP = {}
def crown(r, col, var=0):
    k = (r, col, var % 3)
    if k in _SP: return _SP[k]
    s = 2 * r + 2; y, x = np.mgrid[0:s, 0:s].astype(np.float32); c = r + 1
    d = np.hypot(x - c, y - c) / r
    hl = np.hypot(x - (c - r * 0.35), y - (c - r * 0.35)) / (r * 1.35)
    nz = noise(s, s, 500 + var % 3, 3, 3)
    sh = np.clip(1.28 - hl * 0.85 + (nz - 0.5) * 0.45, 0.4, 1.35)
    rgb = np.stack([np.clip(col[i] * sh, 0, 255) for i in range(3)], -1)
    a = np.clip((1 - d) * r * 0.8, 0, 1) * 255
    _SP[k] = Image.fromarray(np.dstack([rgb, a]).astype(np.uint8), "RGBA"); return _SP[k]

def plant(img, trees, shade=0.55):
    sh = Image.new("L", img.size, 0); d = ImageDraw.Draw(sh)
    for x, y, r, *_ in trees:
        o = r * 0.45; d.ellipse([x - r + o, y - r + o, x + r + o, y + r + o], fill=int(255 * shade))
    rm = max(2, int(np.mean([t[2] for t in trees]) * 0.45)) if trees else 2
    img = Image.composite(Image.new("RGB", img.size, (12, 20, 12)), img, sh.filter(ImageFilter.GaussianBlur(rm)))
    for i, (x, y, r, col) in enumerate(trees):
        sp = crown(int(r), col, i); img.paste(sp, (int(x - r - 1), int(y - r - 1)), sp)
    return img

GREENS = [(58, 112, 52), (72, 128, 60), (48, 98, 46), (88, 140, 70)]

def rows_trees(seed, dx, dy, r, gaps=(), jitter=2.5, skip=None, cols=GREENS, x0=14, y0=14):
    rng = random.Random(seed); out = []
    for j, y in enumerate(np.arange(y0, MH + r, dy)):
        for i, x in enumerate(np.arange(x0, W + r, dx)):
            if any(math.hypot(x - gx, y - gy) < gr for gx, gy, gr in gaps): continue
            if skip and skip(x, y): continue
            out.append((x + rng.uniform(-jitter, jitter), y + rng.uniform(-jitter, jitter),
                        r + rng.choice((-1, 0, 0, 1)), rng.choice(cols)))
    return out

def dem(seed, channels=(), depth=0.10, slope=(0.0, 0.0)):
    z = 0.75 * noise(W, MH, seed, 5, 3) + 0.25 * noise(W, MH, seed + 1, 4, 12)
    yy, xx = np.mgrid[0:MH, 0:W].astype(np.float32)
    z += slope[0] * xx / W + slope[1] * yy / MH
    if channels:
        L = Image.new("L", (W, MH), 0); d = ImageDraw.Draw(L)
        for c in channels: d.line(c, fill=255, width=7, joint="curve")
        z -= depth * np.asarray(L.filter(ImageFilter.GaussianBlur(6)), np.float32) / 255
    return z

def hillshade(z, k=900, tint=True):
    gy, gx = np.gradient(z * k); az, alt = math.radians(315), math.radians(45)
    slope = np.arctan(np.hypot(gx, gy)); aspect = np.arctan2(-gx, gy)
    hs = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect)
    hs = (hs - hs.min()) / (hs.max() - hs.min())
    zn = (z - z.min()) / (z.max() - z.min())
    base = np.asarray(cmap(zn, [(0, (196, 210, 180)), (0.5, (222, 214, 182)), (1, (232, 222, 206))]), np.float32) if tint \
        else np.full(z.shape + (3,), 220, np.float32)
    return Image.fromarray((base * (0.35 + 0.75 * hs[..., None])).clip(0, 255).astype(np.uint8), "RGB")

def blob(cx, cy, rx, ry, seed, n=48, amp=0.28):
    rng = np.random.default_rng(seed); ph = rng.uniform(0, 6.28, 4)
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        f = 1 + amp * (0.6 * math.sin(2 * a + ph[0]) + 0.3 * math.sin(3 * a + ph[1]) + 0.2 * math.sin(5 * a + ph[2]))
        pts.append((cx + rx * f * math.cos(a), cy + ry * f * math.sin(a)))
    return pts

def polyline_len(p): return sum(math.dist(p[i], p[i + 1]) for i in range(len(p) - 1))
def partial(p, u):
    if u <= 0: return p[:1]
    tot = polyline_len(p) * u; out = [p[0]]
    for i in range(len(p) - 1):
        L = math.dist(p[i], p[i + 1])
        if tot <= L:
            f = tot / L if L else 0; out.append((lerp(p[i][0], p[i + 1][0], f), lerp(p[i][1], p[i + 1][1], f))); return out
        tot -= L; out.append(p[i + 1])
    return out

# ---------------------------------------------------------------- interface
def chip(d, x, y, txt, dot=None, anchor="l", font=FSB):
    w = d.textlength(txt, font=font) + (40 if dot else 24)
    if anchor == "r": x -= w
    if anchor == "c": x -= w / 2
    d.rounded_rectangle([x, y, x + w, y + 34], 9, fill=SL + (225,))
    tx = x + 12
    if dot: d.ellipse([x + 12, y + 11, x + 24, y + 23], fill=dot); tx = x + 30
    d.text((tx, y + 17), txt, font=font, fill=WH, anchor="lm")
    return w

def north(d, x=W - 40, y=26):
    d.polygon([(x, y - 16), (x - 9, y + 10), (x, y + 4), (x + 9, y + 10)], fill=WH + (230,), outline=SL)
    d.text((x, y + 24), "N", font=FXS, fill=WH, anchor="mm")

def brackets(d, x0, y0, x1, y1, col=WH, L=18, w=4):
    for (x, y, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        d.line([(x, y + sy * L), (x, y), (x + sx * L, y)], fill=col, width=w)

def chrome(im, t, title, sub, legend, scale=None, done="concluído", busy="processando"):
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle([0, 0, W, HD], fill=SL)
    d.text((22, HD // 2), title, font=FB, fill=WH, anchor="lm")
    d.text((22 + d.textlength(title, font=FB) + 14, HD // 2 + 1), sub, font=FR, fill=MUT, anchor="lm")
    fin = t >= 0.999; txt = done if fin else busy; col = GRN if fin else AMB
    cw = d.textlength(txt, font=FSB) + 48; x0 = W - 20 - cw
    d.rounded_rectangle([x0, 14, W - 20, HD - 14], 15, fill=SL2)
    a = 255 if fin else int(255 * (0.55 + 0.45 * math.sin(t * 45)))
    d.ellipse([x0 + 15, HD // 2 - 6, x0 + 27, HD // 2 + 6], fill=col + (a,))
    d.text((x0 + 36, HD // 2), txt, font=FSB, fill=WH, anchor="lm")
    d.rectangle([0, HD - 3, int(W * t), HD], fill=col)
    d.rectangle([0, MY1, W, H], fill=SL); y = MY1 + FT // 2; x = 22
    for kind, c, lab in legend:
        sw = 22
        if kind == "box": d.rounded_rectangle([x, y - 9, x + 20, y + 9], 4, fill=c + (130,), outline=c, width=2)
        elif kind == "line": d.line([x, y, x + 22, y], fill=c, width=4)
        elif kind == "dash":
            for k in range(3): d.line([x + k * 8, y, x + k * 8 + 5, y], fill=c, width=3)
        elif kind == "dot": d.ellipse([x + 4, y - 7, x + 18, y + 7], fill=c)
        elif kind == "ring": d.ellipse([x + 2, y - 9, x + 20, y + 9], outline=c, width=3)
        elif kind == "x":
            d.line([x + 3, y - 7, x + 17, y + 7], fill=c, width=3); d.line([x + 3, y + 7, x + 17, y - 7], fill=c, width=3)
        elif kind == "key":
            d.rounded_rectangle([x, y - 12, x + 24, y + 12], 5, fill=c); d.text((x + 12, y), lab[0], font=FXS, fill=SL, anchor="mm"); sw = 24
        elif kind == "grad":
            sw = 70
            for k in range(70): d.line([x + k, y - 7, x + k, y + 7], fill=mix(c[0], c[1], k / 69))
        x += sw + 9; d.text((x, y), lab, font=FSM, fill=LT, anchor="lm"); x += d.textlength(lab, font=FSM) + 24
    if scale:
        x1 = W - 24; x0 = x1 - 110
        d.line([x0, y + 8, x1, y + 8], fill=WH, width=3)
        for xx in (x0, (x0 + x1) / 2, x1): d.line([xx, y + 2, xx, y + 8], fill=WH, width=2)
        d.text(((x0 + x1) / 2, y - 8), scale, font=FSM, fill=WH, anchor="mm")

def render(name, base, overlay, meta, nf=NF, hold=2400):
    if ONLY and name not in ONLY: return
    frames = []
    for i in range(nf):
        t = i / (nf - 1)
        m = base(t) if callable(base) else base.copy()
        overlay(ImageDraw.Draw(m, "RGBA"), t, m)
        im = Image.new("RGB", (W, H), SL); im.paste(m, (0, MY0))
        chrome(im, t, **meta)
        frames.append(im.resize((SW, SH), Image.LANCZOS))
    idx = [0, nf // 4, nf // 2, 3 * nf // 4, nf - 1]
    mont = Image.new("RGB", (SW, SH * len(idx)))
    for k, i in enumerate(idx): mont.paste(frames[i], (0, SH * k))
    pal = mont.quantize(192, method=Image.Quantize.MEDIANCUT)
    frames = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    frames[0].save(OUT / f"{name}.gif", save_all=True, append_images=frames[1:],
                   duration=[60] * (nf - 1) + [hold], loop=0, optimize=True)
    print(name, round((OUT / f"{name}.gif").stat().st_size / 1024), "KB", flush=True)

# ================================================================ cenas
def road_pts(off=0):
    return [(x, MH / 2 + 115 * math.sin(x / 170 + off) + 32 * math.sin(x / 53)) for x in range(-20, W + 30, 6)]

# 1 TRAÇADO
def s_tracado():
    R = road_pts()
    img = forest_floor(W, MH, 11); d = ImageDraw.Draw(img)
    d.line(R, fill=(150, 124, 92), width=40, joint="curve"); d.line(R, fill=(176, 148, 110), width=26, joint="curve")
    img = Image.blend(img, soil(W, MH, 12), 0.0)
    rng = random.Random(1)
    trees = [(rng.uniform(0, W), rng.uniform(0, MH), rng.randint(11, 19), rng.choice(GREENS)) for _ in range(1500)]
    trees = [tr for tr in trees if min(abs(tr[1] - (MH / 2 + 115 * math.sin(tr[0] / 170) + 32 * math.sin(tr[0] / 53))), 999) > 28]
    base = plant(img, trees)
    def ov(d, t, m):
        u = seg(t, 0.03, 0.93); hx = lerp(-40, W + 40, u)
        pts = [p for p in R if p[0] <= hx]
        if len(pts) > 1:
            d.line(pts, fill=AMB + (120,), width=34, joint="curve")
            cl = [p for p in pts if p[0] <= hx - 70]
            if len(cl) > 1:
                d.line(cl, fill=WH, width=4, joint="curve")
                for p in cl[::12]: d.ellipse([p[0] - 5, p[1] - 5, p[0] + 5, p[1] + 5], fill=WH, outline=SL)
            hy = pts[-1][1]
            if hx < W + 20:
                d.rectangle([hx - 80, hy - 80, hx + 80, hy + 80], fill=(255, 255, 255, 22)); brackets(d, hx - 80, hy - 80, hx + 80, hy + 80)
        chip(d, 18, 16, f"{3.6 * u:.1f} km traçados".replace(".", ","), dot=AMB); north(d)
    render("tracado", base, ov, dict(title="TRAÇADO", sub="estradas em ortofoto · U-Net",
           legend=[("box", AMB, "máscara prevista"), ("line", WH, "eixo vetorizado")], scale="50 m"))

# 2 CLAREIA
CL_GAPS = [(170, 120, 52), (560, 290, 70), (760, 140, 40), (330, 330, 44)]
def s_clareia():
    small = [(640, 200, 14), (120, 330, 14)]
    base = plant(soil(W, MH, 21), rows_trees(2, 25, 33, 11, gaps=CL_GAPS + small))
    def area(r): return int(r * r * math.pi * 0.012) * 1
    def ov(d, t, m):
        sx = lerp(-30, W + 30, seg(t, 0.03, 0.85)); n = 0; tot = 0
        for gx, gy, gr in CL_GAPS:
            if gx < sx:
                a = seg(1, 0, 1); n += 1; tot += area(gr)
                p = blob(gx, gy, gr * 1.05, gr * 0.95, int(gx), 36, 0.12)
                d.polygon(p, fill=RED + (70,), outline=RED, width=3)
                chip(d, gx, gy - gr - 44, f"{area(gr)} m²", anchor="c", font=FXS)
        d.rectangle([sx - 60, 0, sx, MH], fill=(255, 255, 255, 16)); d.line([(sx, 0), (sx, MH)], fill=WH + (200,), width=3)
        chip(d, 18, 16, f"falhas ≥ 50 m²: {n}", dot=RED); north(d)
    render("clareia", base, ov, dict(title="CLAREIA", sub="falhas de plantio · drone",
           legend=[("box", RED, "falha ≥ 50 m²")], scale="20 m"))

# 3 JOIO
def s_joio():
    sl = soil(W, MH, 31); wm = noise(W, MH, 33, 4, 5); wm = np.clip((wm - 0.55) * 6, 0, 1)
    weed = cmap(noise(W, MH, 34, 3, 40), [(0, (120, 140, 50)), (1, (190, 196, 90))])
    img = Image.composite(weed, sl, Image.fromarray((wm * 255).astype(np.uint8), "L"))
    base = plant(img, rows_trees(3, 30, 48, 14))
    cell = 32; nx, ny = W // cell + 1, MH // cell + 1
    frac = np.zeros((ny, nx))
    for j in range(ny):
        for i in range(nx):
            blk = wm[j * cell:(j + 1) * cell, i * cell:(i + 1) * cell]; frac[j, i] = blk.mean() if blk.size else 0
    def heat(v): return mix((255, 221, 87), (239, 71, 111), min(1, v * 1.6))
    def ov(d, t, m):
        sx = lerp(-30, W + 30, seg(t, 0.03, 0.85)); cov = 0; seen = 0
        for j in range(ny):
            for i in range(nx):
                x = i * cell
                if x + cell <= sx:
                    seen += 1
                    v = frac[j, i]
                    if v > 0.06: d.rectangle([x, j * cell, x + cell - 1, j * cell + cell - 1], fill=heat(v) + (int(60 + 120 * min(1, v * 1.5)),)); cov += 1
        d.line([(sx, 0), (sx, MH)], fill=WH + (200,), width=3)
        pct = int(100 * cov / max(1, nx * ny)) if seen else 0
        chip(d, 18, 16, f"área com mato: {pct}%", dot=ORN); north(d)
    render("joio", base, ov, dict(title="JOIO", sub="mato em imagem RGB de drone",
           legend=[("grad", ((255, 221, 87), (239, 71, 111)), "cobertura de mato")], scale="20 m"))

# 4 CENSO_MUDAS
def s_censo():
    rng = random.Random(4); pos = [(x + rng.uniform(-2, 2), y + rng.uniform(-2, 2)) for y in range(30, MH - 10, 46) for x in range(26, W - 10, 38)]
    lost = set(rng.sample(range(len(pos)), int(len(pos) * 0.11)))
    s1 = soil(W, MH, 41); s2 = Image.blend(soil(W, MH, 41), soil(W, MH, 42), 0.25)
    v1 = plant(s1, [(x, y, 8, (78, 150, 62)) for x, y in pos], 0.45)
    v2 = plant(s2, [(x, y, 9 if i not in lost else 6, (78, 150, 62) if i not in lost else (128, 98, 60)) for i, (x, y) in enumerate(pos)], 0.45)
    def base(t):
        sx = int(lerp(-2, W + 2, seg(t, 0.25, 0.9))); m = v1.copy()
        if sx > 0: m.paste(v2.crop((0, 0, sx, MH)), (0, 0))
        return m
    def ov(d, t, m):
        sx = lerp(-2, W + 2, seg(t, 0.25, 0.9)); a = seg(t, 0.0, 0.2); viv = per = 0
        for i, (x, y) in enumerate(pos):
            if x < sx:
                if i in lost:
                    per += 1; d.line([x - 8, y - 8, x + 8, y + 8], fill=RED, width=4); d.line([x - 8, y + 8, x + 8, y - 8], fill=RED, width=4)
                else: viv += 1; d.ellipse([x - 13, y - 13, x + 13, y + 13], outline=GRN, width=3)
            elif a > 0: d.ellipse([x - 13, y - 13, x + 13, y + 13], outline=WH + (int(150 * a),), width=2)
        if 0 < sx < W:
            d.line([(sx, 0), (sx, MH)], fill=WH, width=4); d.ellipse([sx - 16, MH / 2 - 16, sx + 16, MH / 2 + 16], fill=WH)
            d.polygon([(sx - 9, MH / 2), (sx - 3, MH / 2 - 6), (sx - 3, MH / 2 + 6)], fill=SL); d.polygon([(sx + 9, MH / 2), (sx + 3, MH / 2 - 6), (sx + 3, MH / 2 + 6)], fill=SL)
        if sx > 90: chip(d, min(sx, W) - 12, 16, "voo 2", anchor="r")
        if sx < W - 90: chip(d, max(sx, 0) + 12, 16, "voo 1")
        chip(d, 18, MH - 50, f"vivas {viv}   ·   perdidas {per}", dot=GRN)
    render("censo_mudas", base, ov, dict(title="CENSO_MUDAS", sub="contagem e mudança entre voos",
           legend=[("ring", GRN, "muda viva"), ("x", RED, "muda perdida")], scale="10 m"))

# 5 PILHACERTA
def log_sprite(r):
    s = 2 * r + 2; y, x = np.mgrid[0:s, 0:s].astype(np.float32); c = r + 1
    d = np.hypot(x - c + r * 0.08, y - c) / r
    rings = 0.88 + 0.12 * np.sin(d * r * 0.9)
    wood = np.stack([214 * rings, 172 * rings, 116 * rings], -1) * (1.05 - 0.25 * d[..., None])
    bark = (d > 0.86)[..., None]
    rgb = np.where(bark, np.array([92, 64, 40]) * (0.8 + 0.3 * noise(s, s, r, 2, 6))[..., None], wood)
    a = np.clip((1 - d) * r * 0.9, 0, 1) * 255
    return Image.fromarray(np.dstack([rgb.clip(0, 255), a]).astype(np.uint8), "RGBA")
def s_pilha():
    bg = cmap(noise(W, MH, 51, 4, 4), [(0, (40, 70, 44)), (1, (90, 120, 80))]).filter(ImageFilter.GaussianBlur(8))
    gr = soil(W, MH, 52); mask = Image.new("L", (W, MH), 0); ImageDraw.Draw(mask).rectangle([0, MH - 70, W, MH], fill=255)
    img = Image.composite(gr, bg, mask.filter(ImageFilter.GaussianBlur(4)))
    rng = random.Random(5); logs = []
    for row in range(7):
        y = MH - 92 - row * 46
        for c in range(15 - row):
            r = rng.randint(21, 26); logs.append((150 + row * 24 + c * 48 + rng.uniform(-3, 3), y + rng.uniform(-3, 3), r))
    sh = Image.new("L", (W, MH), 0); ds = ImageDraw.Draw(sh)
    for x, y, r in logs: ds.ellipse([x - r + 6, y - r + 8, x + r + 6, y + r + 8], fill=170)
    img = Image.composite(Image.new("RGB", (W, MH), (20, 16, 10)), img, sh.filter(ImageFilter.GaussianBlur(7)))
    for x, y, r in logs:
        sp = log_sprite(r); img.paste(sp, (int(x - r - 1), int(y - r - 1)), sp)
    order = sorted(range(len(logs)), key=lambda i: (-logs[i][1], logs[i][0]))
    hull = [(126, MH - 66), (W - 80, MH - 66), (W - 220, MH - 92 - 6 * 46 - 30), (290, MH - 92 - 6 * 46 - 30)]
    def ov(d, t, m):
        n = int(len(logs) * seg(t, 0.03, 0.75))
        for k in order[:n]:
            x, y, r = logs[k]; d.ellipse([x - r, y - r, x + r, y + r], outline=AMB, width=3); d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=AMB)
        if t > 0.78:
            p = partial(hull + [hull[0]], seg(t, 0.78, 0.95))
            if len(p) > 1: d.line(p, fill=CY, width=4)
        chip(d, 18, 16, f"toras: {n}", dot=AMB)
        if t > 0.9: chip(d, 18, 58, f"volume ≈ {18.4 * seg(t, 0.9, 1):.1f} st".replace(".", ","), dot=CY)
    render("pilhacerta", img, ov, dict(title="PilhaCerta", sub="contagem e cubagem por foto · offline",
           legend=[("ring", AMB, "tora detectada"), ("line", CY, "contorno da pilha")], scale="1 m"))

# 6 ARGOS
def bug_sprite(male, ang, seed):
    S = 3; s = 46 * S; im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = s / 2
    body = (60, 40, 24) if male else (150, 108, 44)
    for sg in (-1, 1):
        d.ellipse([c - 4 * S, c + sg * 3 * S - 5 * S, c + 16 * S, c + sg * 3 * S + 5 * S], fill=(205, 220, 235, 120), outline=(150, 170, 190, 160))
    d.ellipse([c - 13 * S, c - 4 * S, c + 1 * S, c + 4 * S], fill=body)
    d.ellipse([c - 1 * S, c - 3.5 * S, c + 7 * S, c + 3.5 * S], fill=body)
    d.ellipse([c + 6 * S, c - 3 * S, c + 11 * S, c + 3 * S], fill=body)
    w = 2 * S if male else S
    for sg in (-1, 1): d.line([(c + 10 * S, c + sg * S), (c + 15 * S, c + sg * 6 * S), (c + 19 * S, c + sg * 7 * S)], fill=body, width=w)
    im = im.resize((46, 46), Image.LANCZOS).rotate(ang, Image.BICUBIC, expand=False); return im
def s_argos():
    v = noise(W, MH, 61, 3, 4); bg = cmap(v, [(0, (232, 230, 220)), (1, (246, 244, 236))])
    d0 = ImageDraw.Draw(bg)
    for x in range(0, W, 48): d0.line([(x, 0), (x, MH)], fill=(220, 218, 206))
    for y in range(0, MH, 48): d0.line([(0, y), (W, y)], fill=(220, 218, 206))
    rng = random.Random(6); bugs = []
    while len(bugs) < 26:
        x, y = rng.uniform(40, W - 40), rng.uniform(40, MH - 40)
        if all(math.hypot(x - b[0], y - b[1]) > 70 for b in bugs): bugs.append((x, y, rng.uniform(0, 360), rng.random() < 0.45))
    for i, (x, y, a, male) in enumerate(bugs):
        sp = bug_sprite(male, a, i); bg.paste(sp, (int(x - 23), int(y - 23)), sp)
    order = sorted(range(len(bugs)), key=lambda i: bugs[i][0])
    def ov(d, t, m):
        n = int(len(bugs) * seg(t, 0.03, 0.85)); mm = ff = 0
        for k in order[:n]:
            x, y, a, male = bugs[k]; col = BLU if male else ORN; conf = 0.90 + (k * 37 % 9) / 100
            d.rectangle([x - 26, y - 26, x + 26, y + 26], outline=col, width=3)
            lab = f"{'macho' if male else 'fêmea'} {conf:.2f}"
            tw = d.textlength(lab, font=FXS); d.rectangle([x - 26, y - 46, x - 26 + tw + 10, y - 26], fill=col)
            d.text((x - 21, y - 36), lab, font=FXS, fill=WH, anchor="lm"); mm += male; ff += not male
        chip(d, 18, MH - 50, f"machos {mm}", dot=BLU); chip(d, 170, MH - 50, f"fêmeas {ff}", dot=ORN)
    render("argos", bg, ov, dict(title="ARGOS", sub="contagem e sexagem de vespas · celular",
           legend=[("box", BLU, "macho"), ("box", ORN, "fêmea")], scale="2 mm"))

# 7 CRIVO
def s_crivo():
    rng = random.Random(7); tiles = []
    labs = ["S", "N", "S", "D", "S", "N"]
    for i, lab in enumerate(labs):
        t = forest_floor(256, 256, 70 + i); dd = ImageDraw.Draw(t)
        trees = [(rng.uniform(0, 256), rng.uniform(0, 256), rng.randint(8, 13), rng.choice(GREENS)) for _ in range(120)]
        rp = [(x, 128 + 60 * math.sin(x / 50 + i)) for x in range(-10, 270, 6)]
        dd.line(rp, fill=(170, 142, 104), width=20)
        trees = [tr for tr in trees if abs(tr[1] - (128 + 60 * math.sin(tr[0] / 50 + i))) > 16]
        t = plant(t, trees); dd = ImageDraw.Draw(t, "RGBA")
        mp = rp if lab != "N" else [(x, y + 70) for x, y in rp]
        dd.line(mp, fill=AMB + (130,), width=20 if lab != "D" else 10)
        tiles.append((t, lab))
    COL = {"S": GRN, "N": RED, "D": (160, 170, 178)}; NAME = {"S": "sim", "N": "não", "D": "dúvida"}
    cx = {"S": 610, "N": 730, "D": 850}
    def base(t): return Image.new("RGB", (W, MH), (28, 37, 44))
    def ov(d, t, m):
        BX, BY, BS = 40, 40, 340
        d.text((BX, 22), "tile atual", font=FXS, fill=MUT, anchor="lm")
        for k, x in cx.items():
            d.text((x + 50, 22), NAME[k], font=FSB, fill=COL[k], anchor="mm"); d.line([(x, 36), (x + 100, 36)], fill=COL[k], width=2)
        cnt = {"S": 0, "N": 0, "D": 0}; u_all = t * len(tiles) * 1.02
        for i, (tile, lab) in enumerate(tiles):
            u = u_all - i
            slot = (cx[lab], 50 + cnt[lab] * 82)
            if u >= 1:
                m.paste(tile.resize((100, 72)), slot); d = ImageDraw.Draw(m, "RGBA"); d.rectangle([slot[0], slot[1], slot[0] + 99, slot[1] + 71], outline=COL[lab], width=2)
                cnt[lab] += 1; continue
            if u < 0: break
            if u < 0.62:
                m.paste(tile.resize((BS, BS)), (BX, BY)); d = ImageDraw.Draw(m, "RGBA")
                if u > 0.3:
                    d.rectangle([BX, BY, BX + BS - 1, BY + BS - 1], outline=COL[lab], width=5)
                    chip(d, BX + BS - 12, BY + 12, NAME[lab], dot=COL[lab], anchor="r")
            else:
                f = ease((u - 0.62) / 0.38); x = lerp(BX, slot[0], f); y = lerp(BY, slot[1], f); s = lerp(BS, 100, f)
                m.paste(tile.resize((int(s), int(s * lerp(1, 0.72, f)))), (int(x), int(y))); d = ImageDraw.Draw(m, "RGBA")
        for j, k in enumerate("SND"):
            on = any(0.3 < u_all - i < 0.62 and lab == k for i, (_, lab) in enumerate(tiles))
            x = BX + j * 70; y = BY + BS + 14
            d.rounded_rectangle([x, y, x + 56, y + 40], 8, fill=COL[k] if on else SL2, outline=COL[k], width=2)
            d.text((x + 28, y + 20), k, font=FSB, fill=SL if on else WH, anchor="mm")
        if u_all >= len(tiles):
            d.rectangle([BX, BY, BX + BS - 1, BY + BS - 1], outline=(60, 72, 82), width=2)
            d.text((BX + BS / 2, BY + BS / 2 - 14), "fila revisada", font=FSB, fill=GRN, anchor="mm")
            d.text((BX + BS / 2, BY + BS / 2 + 14), "pronta para o treino", font=FXS, fill=MUT, anchor="mm")
        chip(d, BX + 230, BY + BS + 17, f"revisados {sum(cnt.values())}", font=FXS)
    render("crivo", base, ov, dict(title="CRIVO", sub="revisão de rótulos antes do treino",
           legend=[("key", GRN, "S  sim"), ("key", RED, "N  não"), ("key", (160, 170, 178), "D  dúvida")]), nf=66)

# 8 SULCO
SU_CH = [[(150, -10), (190, 110), (170, 230), (240, 330), (220, MH + 10)], [(480, -10), (450, 130), (510, 250), (490, MH + 10)],
         [(190, 110), (320, 160), (450, 130)], [(700, 40), (660, 200), (730, 330), (720, MH + 10)]]
def s_sulco():
    z = dem(81, SU_CH, 0.12, (0.15, 0.25)); hs = hillshade(z, 1100)
    zn = (z - z.min()) / (z.max() - z.min())
    pc = Image.new("RGB", (W, MH), (14, 18, 22)); px = pc.load(); rng = np.random.default_rng(8)
    stops = [(0, (68, 1, 84)), (0.35, (59, 82, 139)), (0.6, (33, 145, 140)), (0.8, (94, 201, 98)), (1, (253, 231, 37))]
    for _ in range(70000):
        x, y = int(rng.uniform(0, W)), int(rng.uniform(0, MH)); v = zn[y, x]
        col = tuple(int(np.interp(v, [s[0] for s in stops], [s[1][c] for s in stops])) for c in range(3)); px[x, y] = col
        if x + 1 < W: px[x + 1, y] = col
        if y + 1 < MH: px[x, y + 1] = col
    total = sum(polyline_len(c) for c in SU_CH)
    def base(t):
        sy = int(lerp(0, MH, seg(t, 0.03, 0.5))); m = pc.copy()
        if sy > 0: m.paste(hs.crop((0, 0, W, sy)), (0, 0))
        return m
    def ov(d, t, m):
        sy = lerp(0, MH, seg(t, 0.03, 0.5))
        if 0 < sy < MH: d.line([(0, sy), (W, sy)], fill=CY, width=3); chip(d, W - 18, sy + 10, "nuvem → MDT", anchor="r", font=FXS)
        u = seg(t, 0.55, 0.95)
        if u > 0:
            gl = Image.new("RGBA", m.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
            for c in SU_CH: gd.line(partial(c, u), fill=RED + (200,), width=16, joint="curve")
            m.paste(gl.filter(ImageFilter.GaussianBlur(6)), (0, 0), gl.filter(ImageFilter.GaussianBlur(6)))
            d = ImageDraw.Draw(m, "RGBA")
            for c in SU_CH: d.line(partial(c, u), fill=(255, 90, 90), width=5, joint="curve")
        if t > 0.55: chip(d, 18, 16, f"sulcos: 4  ·  {1.3 * u:.1f} km".replace(".", ","), dot=RED)
        north(d)
    render("sulco", base, ov, dict(title="SULCO", sub="erosão em modelo de terreno LiDAR",
           legend=[("dot", (33, 145, 140), "nuvem de pontos"), ("box", (200, 200, 190), "MDT sombreado"), ("line", RED, "sulco")], scale="50 m"))

# 9 ECOSUCESSAO
def s_eco():
    xs = np.linspace(0, 1, 220); prof = noise(220, 2, 91, 4, 6)[0]; prof = 0.25 + 0.75 * prof
    start = noise(220, 2, 92, 3, 3)[0] * 0.5
    X0, X1, Y0, Y1 = 90, W - 40, 40, MH - 60
    def ycoord(hm): return Y1 - (Y1 - Y0) * hm / 30
    CLS = [(5, (198, 220, 120)), (12, (96, 168, 84)), (99, (34, 102, 54))]
    def base(t):
        m = Image.new("RGB", (W, MH), (247, 248, 246)); d = ImageDraw.Draw(m)
        for hm in (0, 10, 20, 30):
            y = ycoord(hm); d.line([(X0, y), (X1, y)], fill=(222, 226, 228), width=2); d.text((X0 - 14, y), f"{hm}", font=FSM, fill=(110, 120, 128), anchor="rm")
        d.text((X0 - 14, Y0 - 24), "m", font=FSM, fill=(110, 120, 128), anchor="rm")
        d.text(((X0 + X1) / 2, Y1 + 26), "transecto na área de conservação", font=FSM, fill=(110, 120, 128), anchor="mm")
        return m
    def ov(d, t, m):
        g = seg(t, 0.03, 0.95); bw = (X1 - X0) / len(xs); top = []
        for i, p in enumerate(prof):
            gi = max(0.0, (g - start[i]) / (1 - start[i])); hm = 1.5 + 26 * p * gi
            col = next(c for lim, c in CLS if hm < lim); x = X0 + i * bw
            d.rectangle([x, ycoord(hm), x + bw + 0.6, Y1], fill=col); top.append((x + bw / 2, ycoord(hm)))
        d.line(top, fill=(20, 60, 34), width=3)
        nd = mix((176, 140, 96), (60, 140, 70), g)
        d.rounded_rectangle([X0, 6, X0 + 330, 30], 6, fill=nd); d.text((X0 + 10, 18), "NDVI Sentinel-2", font=FXS, fill=WH, anchor="lm")
        d.rounded_rectangle([X1 - 150, 4, X1, 44], 10, fill=SL); d.text((X1 - 75, 24), f"ano {1 + int(g * 9)}", font=FSB, fill=WH, anchor="mm")
    render("ecosucessao", base, ov, dict(title="EcoSucessão", sub="altura do dossel (LiDAR) + Sentinel-2",
           legend=[("box", CLS[0][1], "inicial < 5 m"), ("box", CLS[1][1], "média 5–12 m"), ("box", CLS[2][1], "avançada > 12 m")]))

# 10 IGNIS
def s_ignis():
    v = noise(W, MH, 101, 4, 5); img = cmap(v, [(0, (24, 29, 35)), (1, (34, 40, 47))]); d = ImageDraw.Draw(img)
    rng = random.Random(10)
    for j in range(4):
        for i in range(6):
            x, y = 20 + i * 160, 20 + j * 104; p = [(x + rng.uniform(0, 12), y + rng.uniform(0, 10)), (x + 150 - rng.uniform(0, 12), y + rng.uniform(0, 10)),
                                                     (x + 150 - rng.uniform(0, 12), y + 96 - rng.uniform(0, 10)), (x + rng.uniform(0, 12), y + 96 - rng.uniform(0, 10))]
            d.polygon(p, fill=(36, 48, 44), outline=(62, 84, 74))
    d.ellipse([60, 300, 190, 380], fill=(30, 52, 78))
    ROADS = [[(0, 410), (300, 330), (520, 300), (700, 180), (W, 140)], [(300, 330), (330, 0)], [(520, 300), (640, MH)]]
    for r in ROADS: d.line(r, fill=(78, 88, 98), width=5, joint="curve")
    route = [(40, 400), (300, 330), (520, 300), (575, 264)]
    def ov(d, t, m):
        g = seg(t, 0.0, 1.0); fx, fy = 730, 180
        per = blob(fx, fy, 50 + 110 * g, 35 + 75 * g, 7, 60, 0.22)
        gl = Image.new("RGBA", m.size, (0, 0, 0, 0)); ImageDraw.Draw(gl).polygon(per, fill=RED + (150,))
        m.paste(gl.filter(ImageFilter.GaussianBlur(14)), (0, 0), gl.filter(ImageFilter.GaussianBlur(14)))
        d = ImageDraw.Draw(m, "RGBA"); d.polygon(per, fill=RED + (70,), outline=ORN, width=3)
        rr = random.Random(3)
        for k in range(9):
            a = rr.uniform(0, 6.28); rad = rr.uniform(0.2, 0.8); px = fx + (50 + 110 * g) * rad * math.cos(a); py = fy + (35 + 75 * g) * rad * math.sin(a)
            pu = 0.5 + 0.5 * math.sin(t * 30 + k); d.ellipse([px - 4 - 6 * pu, py - 4 - 6 * pu, px + 4 + 6 * pu, py + 4 + 6 * pu], fill=ORN + (int(90 * (1 - pu)),))
            d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=YEL)
        u = seg(t, 0.1, 0.92); rp = partial(route, u)
        d.line(route, fill=CY + (60,), width=6, joint="curve"); d.line(rp, fill=CY, width=6, joint="curve")
        tx, ty = rp[-1]; d.ellipse([tx - 14, ty - 14, tx + 14, ty + 14], fill=CY, outline=WH, width=3)
        chip(d, tx - 20, ty + 22, f"ETA {max(0, int(14 * (1 - u)))} min", font=FXS)
        chip(d, 18, 16, f"perímetro {int(80 + 340 * g)} ha", dot=RED)
        wx, wy = W - 60, MH - 80
        d.ellipse([wx - 22, wy - 22, wx + 22, wy + 22], fill=SL + (200,), outline=MUT, width=2); d.line([(wx + 10, wy + 10), (wx - 10, wy - 10)], fill=WH, width=3)
        d.polygon([(wx - 12, wy - 12), (wx - 12, wy), (wx, wy - 12)], fill=WH); d.text((wx, wy + 36), "vento", font=FXS, fill=MUT, anchor="mm")
        north(d)
    render("ignis", img, ov, dict(title="IGNIS", sub="apoio à decisão no combate · web",
           legend=[("box", RED, "perímetro"), ("dot", YEL, "foco ativo"), ("line", CY, "rota da equipe")], scale="1 km"))

# 11 ACEIRO
def phone(m, x, y, screen):
    d = ImageDraw.Draw(m, "RGBA"); w, h = 190, 362
    d.rounded_rectangle([x + 6, y + 10, x + w + 6, y + h + 10], 30, fill=(0, 0, 0, 90))
    d.rounded_rectangle([x, y, x + w, y + h], 30, fill=(18, 20, 24), outline=(70, 76, 84), width=2)
    m.paste(screen, (x + 10, y + 34)); d.rounded_rectangle([x + 70, y + 12, x + 120, y + 20], 4, fill=(50, 54, 60))
def s_aceiro():
    mp = cmap(noise(170, 300, 111, 4, 3), [(0, (206, 222, 196)), (1, (232, 238, 222))]); dm = ImageDraw.Draw(mp)
    dm.line([(0, 220), (80, 160), (170, 140)], fill=(250, 250, 250), width=6); dm.line([(60, 0), (90, 300)], fill=(250, 250, 250), width=4)
    bgv = noise(W, MH, 112, 3, 2)
    bg = cmap(bgv, [(0, (30, 40, 48)), (1, (42, 54, 63))])
    def ov(d, t, m):
        a = mp.copy(); da = ImageDraw.Draw(a, "RGBA"); press = 0.25 < t < 0.33
        da.ellipse([70, 90, 96, 116], fill=ORN, outline=WH, width=3)
        bx = 15; by = 210; sc = 0.94 if press else 1.0
        da.rounded_rectangle([bx + 70 * (1 - sc), by, bx + 140 - 70 * (1 - sc), by + 56 * sc], 14, fill=RED if t < 0.33 else (120, 130, 138))
        da.text((85, by + 28), "AVISAR FOGO" if t < 0.33 else "ENVIADO", font=FXS, fill=WH, anchor="mm")
        phone(m, 120, 8, a)
        b = mp.copy(); db = ImageDraw.Draw(b, "RGBA")
        if t > 0.62:
            pu = (t * 3) % 1; db.ellipse([85 - 30 * pu, 103 - 30 * pu, 85 + 30 * pu, 103 + 30 * pu], outline=RED + (int(255 * (1 - pu)),), width=3)
            db.ellipse([75, 93, 95, 113], fill=RED, outline=WH, width=3)
            f = seg(t, 0.62, 0.75); yy = lerp(-90, 10, f)
            db.rounded_rectangle([6, yy, 164, yy + 78], 12, fill=(250, 250, 250), outline=(220, 220, 220))
            db.rectangle([6, yy + 8, 12, yy + 70], fill=RED)
            db.text((22, yy + 22), "Alerta de fogo", font=FXS, fill=(30, 30, 30), anchor="lm")
            db.text((22, yy + 48), "talhão 12 · 2,3 km", font=FXS, fill=(100, 100, 100), anchor="lm")
        phone(m, W - 310, 8, b)
        d = ImageDraw.Draw(m, "RGBA")
        x0, x1, y = 330, W - 330, 200
        for k in range(14):
            xx = lerp(x0, x1, k / 13); d.ellipse([xx - 3, y - 3 - 40 * math.sin(math.pi * k / 13), xx + 3, y + 3 - 40 * math.sin(math.pi * k / 13)], fill=(90, 100, 110))
        if 0.33 < t < 0.64:
            for j in range(3):
                u = ((t - 0.33) / 0.31 * 1.6 - j * 0.3)
                if 0 <= u <= 1:
                    xx = lerp(x0, x1, u); yy = y - 40 * math.sin(math.pi * u); d.ellipse([xx - 9, yy - 9, xx + 9, yy + 9], fill=ORN)
        chip(d, W / 2, 250, "sem internet", anchor="c", dot=MUT)
        d.text((215, 396), "produtor", font=FSB, fill=LT, anchor="mm"); d.text((W - 215, 396), "brigada", font=FSB, fill=LT, anchor="mm")
    render("aceiro", bg, ov, dict(title="Aceiro", sub="alerta de fogo do produtor para a brigada",
           legend=[("dot", ORN, "alerta enviado sem internet"), ("dot", RED, "local do fogo")], done="alerta recebido", busy="aguardando"))

# 12 IGNIS MAPAS
def s_queimada():
    rng = random.Random(12)
    before = plant(forest_floor(W, MH, 121), [(rng.uniform(0, W), rng.uniform(0, MH), rng.randint(11, 18), rng.choice(GREENS)) for _ in range(1500)])
    poly = blob(480, 214, 250, 150, 12, 70, 0.3)
    mk = Image.new("L", (W, MH), 0); ImageDraw.Draw(mk).polygon(poly, fill=255); mk = mk.filter(ImageFilter.GaussianBlur(10))
    char = cmap(0.7 * noise(W, MH, 123, 4, 6) + 0.3 * noise(W, MH, 124, 3, 50), [(0, (26, 22, 20)), (0.6, (58, 48, 40)), (1, (110, 88, 62))])
    edge = mk.filter(ImageFilter.GaussianBlur(18))
    after = Image.composite(Image.blend(before, Image.new("RGB", (W, MH), (120, 90, 50)), 0.45), before, edge)
    after = Image.composite(char, after, mk)
    def base(t):
        sx = int(lerp(-2, W + 2, seg(t, 0.03, 0.55))); m = before.copy()
        if sx > 0: m.paste(after.crop((0, 0, sx, MH)), (0, 0))
        return m
    def ov(d, t, m):
        sx = lerp(-2, W + 2, seg(t, 0.03, 0.55))
        if 0 < sx < W:
            d.line([(sx, 0), (sx, MH)], fill=WH, width=4)
            if sx > 110: chip(d, sx - 12, 16, "depois", anchor="r")
            if sx < W - 110: chip(d, sx + 12, 16, "antes")
        u = seg(t, 0.6, 0.92)
        if u > 0:
            p = partial(poly + [poly[0]], u); d.line(p, fill=ORN, width=4, joint="curve")
            for q in poly[:int(len(poly) * u):3]: d.ellipse([q[0] - 4, q[1] - 4, q[0] + 4, q[1] + 4], fill=WH, outline=ORN)
            chip(d, 18, 16, f"área queimada: {int(312 * seg(t, 0.6, 1))} ha", dot=ORN)
        north(d)
    render("ignis_mapas", base, ov, dict(title="IGNIS Mapas", sub="área queimada por satélite",
           legend=[("box", (58, 48, 40), "área queimada"), ("line", ORN, "perímetro")], scale="500 m"))

# 13 HARPIA
def s_harpia():
    MW = 560; rng = random.Random(13)
    fo = plant(forest_floor(MW, MH, 131), [(rng.uniform(0, MW), rng.uniform(0, MH), rng.randint(10, 16), rng.choice(GREENS)) for _ in range(900)])
    pa = cmap(noise(MW, MH, 132, 4, 8), [(0, (178, 168, 112)), (1, (206, 196, 140))])
    clr = noise(MW, MH, 133, 4, 3); yy, xx = np.mgrid[0:MH, 0:MW]; clr = 0.65 * clr + 0.35 * (xx / MW)
    prop = [(60, 50), (500, 70), (520, 380), (90, 400)]
    pm = Image.new("L", (MW, MH), 0); ImageDraw.Draw(pm).polygon(prop, fill=1); pmask = np.asarray(pm, bool)
    Y0, Y1 = 1985, 2024
    years = list(range(Y0, Y1 + 1))
    def thr(y): return 1 - 0.55 * ((y - Y0) / (Y1 - Y0)) ** 1.3
    cover = [float((clr[pmask] < thr(y)).mean() * 100) for y in years]
    def base(t):
        y = years[int(round(seg(t, 0.02, 0.95) * (len(years) - 1)))]
        msk = Image.fromarray(((clr >= thr(y)) * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(1.5))
        mp = Image.composite(pa, fo, msk); m = Image.new("RGB", (W, MH), (28, 37, 44)); m.paste(mp, (0, 0)); return m
    def ov(d, t, m):
        k = int(round(seg(t, 0.02, 0.95) * (len(years) - 1))); y = years[k]
        d.polygon(prop, outline=YEL, width=3)
        rr = random.Random(5)
        for j in range(16):
            ax, ay, ay0 = rr.uniform(80, 500), rr.uniform(70, 380), rr.randint(2002, 2024)
            if y >= ay0 and clr[int(ay), int(ax)] >= thr(ay0): d.rectangle([ax - 6, ay - 6, ax + 6, ay + 6], outline=RED, width=3)
        for j in range(10):
            fx, fy, fy0 = rr.uniform(80, 500), rr.uniform(70, 380), rr.randint(1998, 2024)
            if y == fy0 or y == fy0 + 1: d.ellipse([fx - 6, fy - 6, fx + 6, fy + 6], fill=ORN, outline=WH)
        PX0, PX1, PY0, PY1 = MW + 50, W - 30, 90, MH - 70
        d.text((MW + 30, 26), f"{y}", font=FBIG, fill=WH, anchor="lm")
        d.text((MW + 30, 62), "cobertura florestal no imóvel", font=FXS, fill=MUT, anchor="lm")
        for v in (0, 50, 100):
            yy_ = lerp(PY1, PY0, v / 100); d.line([(PX0, yy_), (PX1, yy_)], fill=(60, 72, 82), width=1); d.text((PX0 - 8, yy_), f"{v}%", font=FXS, fill=MUT, anchor="rm")
        pts = [(lerp(PX0, PX1, i / (len(years) - 1)), lerp(PY1, PY0, cover[i] / 100)) for i in range(k + 1)]
        if len(pts) > 1:
            d.polygon(pts + [(pts[-1][0], PY1), (PX0, PY1)], fill=GRN + (50,)); d.line(pts, fill=GRN, width=3)
        d.ellipse([pts[-1][0] - 6, pts[-1][1] - 6, pts[-1][0] + 6, pts[-1][1] + 6], fill=GRN, outline=WH, width=2)
        for yl in (1985, 2005, 2024): d.text((lerp(PX0, PX1, (yl - Y0) / (Y1 - Y0)), PY1 + 18), str(yl), font=FXS, fill=MUT, anchor="mm")
    render("harpia", base, ov, dict(title="HARPIA", sub="histórico do imóvel · MapBiomas, PRODES, fogo",
           legend=[("box", (40, 90, 46), "floresta"), ("box", (200, 190, 130), "outros usos"), ("ring", RED, "alerta PRODES"), ("dot", ORN, "foco de fogo")]))

# 14 SPAA
def s_spaa():
    rng = random.Random(14)
    img = plant(soil(W, MH, 141), rows_trees(14, 22, 22, 12, jitter=2))
    poly = [(110, 40), (820, 24), (860, 390), (90, 404)]
    def yrange(x):
        ys = []
        for i in range(4):
            (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % 4]
            if (x1 - x) * (x2 - x) <= 0 and x1 != x2: ys.append(y1 + (y2 - y1) * (x - x1) / (x2 - x1))
        return min(ys) + 14, max(ys) - 14
    path = []
    for i, x in enumerate(range(140, 840, 56)):
        a, b = yrange(x); path += [(x, a), (x, b)] if i % 2 == 0 else [(x, b), (x, a)]
    pm = Image.new("L", (W, MH), 0); ImageDraw.Draw(pm).polygon(poly, fill=255)
    out = Image.composite(img, Image.blend(img, Image.new("RGB", (W, MH), (20, 26, 30)), 0.55), pm)
    def ov(d, t, m):
        u = seg(t, 0.03, 0.95); done = partial(path, u)
        sw = Image.new("RGBA", m.size, (0, 0, 0, 0)); ImageDraw.Draw(sw).line(done, fill=CY + (95,), width=54, joint="curve")
        m.paste(sw, (0, 0), Image.fromarray(np.minimum(np.asarray(sw)[..., 3], np.asarray(pm)).astype(np.uint8), "L"))
        d = ImageDraw.Draw(m, "RGBA"); d.polygon(poly, outline=YEL, width=3)
        for i in range(len(path) - 1):
            (x1, y1), (x2, y2) = path[i], path[i + 1]; L = math.dist(path[i], path[i + 1])
            for s in np.arange(0, L, 16):
                f0, f1 = s / L, min(1, (s + 8) / L); d.line([(lerp(x1, x2, f0), lerp(y1, y2, f0)), (lerp(x1, x2, f1), lerp(y1, y2, f1))], fill=WH + (150,), width=2)
        x, y = done[-1]
        d.ellipse([x - 26 + 10, y - 26 + 14, x + 26 + 10, y + 26 + 14], fill=(0, 0, 0, 70))
        for a in (45, 135):
            ca, sa = 24 * math.cos(math.radians(a)), 24 * math.sin(math.radians(a))
            d.line([(x - ca, y - sa), (x + ca, y + sa)], fill=(30, 30, 30), width=6)
            for s in (-1, 1): d.ellipse([x + s * ca - 10, y + s * sa - 10, x + s * ca + 10, y + s * sa + 10], fill=(200, 210, 220, 120), outline=(30, 30, 30), width=2)
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=ORN)
        chip(d, 18, MH - 50, f"cobertura {int(100 * u)}%", dot=CY); chip(d, 200, MH - 50, "faixa 6 m", font=FXS); north(d)
    render("spaa", out, ov, dict(title="SPAA", sub="planejamento de aplicação aérea",
           legend=[("dash", WH, "linha de voo"), ("box", CY, "faixa aplicada"), ("line", YEL, "talhão")], scale="100 m"))

# 15 BARRAGINHA
def s_barraginha():
    z = dem(151, (), 0, (0.6, 0.0)); hs = hillshade(z, 700)
    road = [(0, 90), (W, 360)]
    def ry(x): return 90 + 270 * x / W
    img = hs.copy(); d0 = ImageDraw.Draw(img); d0.line(road, fill=(150, 128, 98), width=34); d0.line(road, fill=(196, 172, 134), width=22)
    rng = random.Random(15)
    img = plant(img, [(x, y, r, c) for x, y, r, c in [(rng.uniform(0, W), rng.uniform(0, MH), rng.randint(9, 14), rng.choice(GREENS)) for _ in range(160)] if abs(y - ry(x)) > 40], 0.4)
    flows = [[(120, 0), (150, 60), (190, ry(190) - 14)], [(330, 0), (360, 80), (400, ry(400) - 14)], [(560, 0), (600, 120), (650, ry(650) - 14)],
             [(820, 40), (840, 200), (860, ry(860) - 14)]]
    basins = [(250, ry(250) + 70), (520, ry(520) + 70), (790, ry(790) + 70)]
    def ov(d, t, m):
        for f in flows: d.line(f, fill=BLU + (110,), width=5, joint="curve")
        off = (t * 120) % 24
        for f in flows + [[(0, ry(0) - 6), (W, ry(W) - 6)]]:
            L = polyline_len(f); s = off
            while s < L:
                p = partial(f, s / L)[-1]; d.ellipse([p[0] - 4, p[1] - 4, p[0] + 4, p[1] + 4], fill=(120, 180, 255)); s += 24
        for j, (bx, by) in enumerate(basins):
            u = seg(t, 0.3 + j * 0.12, 0.45 + j * 0.12)
            if u <= 0: continue
            d.line([(bx - 40, ry(bx - 40) + 10), (bx - 10, by - 20)], fill=(120, 180, 255), width=5)
            rx, rr_ = 56 * u, 32 * u
            d.ellipse([bx - rx - 6, by - rr_ - 6, bx + rx + 6, by + rr_ + 6], fill=(120, 92, 60))
            lv = seg(t, 0.55 + j * 0.1, 0.9 + j * 0.03)
            d.ellipse([bx - rx, by - rr_, bx + rx, by + rr_], fill=mix((150, 118, 82), (52, 116, 200), lv))
            if u > 0.9: chip(d, bx, by + 42, f"bacia {j + 1}", anchor="c", font=FXS)
        chip(d, 18, MH - 50, f"bacias sugeridas: {sum(seg(t, 0.3 + j * 0.12, 0.45 + j * 0.12) > 0.9 for j in range(3))}", dot=BLU); north(d)
    render("barraginha", img, ov, dict(title="BARRAGINHA", sub="bacias de contenção ao longo da estrada",
           legend=[("line", BLU, "escoamento"), ("box", (52, 116, 200), "bacia sugerida"), ("box", (196, 172, 134), "estrada")], scale="50 m"))

# 16 TECELAO
def s_tecelao():
    L = forest_floor(W, MH, 161); d0 = ImageDraw.Draw(L); rng = random.Random(16)
    for _ in range(140):
        x, y, w, h = rng.uniform(-40, W), rng.uniform(-40, MH), rng.uniform(40, 130), rng.uniform(30, 100)
        d0.polygon([(x, y), (x + w, y + rng.uniform(-8, 8)), (x + w + rng.uniform(-8, 8), y + h), (x, y + h)], fill=rng.choice([(196, 180, 128), (150, 170, 90), (120, 150, 80), (210, 196, 150)]))
    L = Image.blend(L, forest_floor(W, MH, 162), 0.25)
    state = blob(480, 214, 330, 180, 16, 80, 0.18); sm = Image.new("L", (W, MH), 0); ImageDraw.Draw(sm).polygon(state, fill=255)
    cl = noise(W, MH, 163, 4, 6); cloud = Image.fromarray((np.clip((cl - 0.62) * 5, 0, 1) * 230).astype(np.uint8), "L")
    TW, TH = 230, 170; tiles = []
    for j in range(3):
        for i in range(5):
            x, y = 70 + i * 165, 10 + j * 135; tiles.append((x, y, rng.uniform(-0.25, 0.25), rng.random() < 0.5))
    def base(t):
        m = Image.new("RGB", (W, MH), (28, 37, 44)); h = seg(t, 0.55, 0.82); cut = seg(t, 0.84, 0.96)
        for k, (x, y, b, cloudy) in enumerate(tiles):
            u = seg(t, k * 0.032, k * 0.032 + 0.12)
            if u <= 0: continue
            crop = L.crop((x, y, x + TW, y + TH))
            crop = Image.blend(crop, Image.new("RGB", crop.size, (255, 240, 220) if b > 0 else (40, 60, 90)), abs(b) * (1 - h))
            if cloudy and h < 1: crop = Image.composite(Image.new("RGB", crop.size, (245, 247, 250)), crop, cloud.crop((x, y, x + TW, y + TH)).point(lambda v: int(v * (1 - h))))
            m.paste(crop, (x, int(y - 30 * (1 - u))))
        if cut > 0: m = Image.composite(m, Image.blend(m, Image.new("RGB", m.size, (28, 37, 44)), cut * 0.85), sm)
        return m
    def ov(d, t, m):
        h = seg(t, 0.55, 0.82)
        for k, (x, y, b, c) in enumerate(tiles):
            u = seg(t, k * 0.032, k * 0.032 + 0.12)
            if u > 0 and h < 1: d.rectangle([x, y - 30 * (1 - u), x + TW, y + TH - 30 * (1 - u)], outline=WH + (int(160 * (1 - h)),), width=2)
        d.line(state + [state[0]], fill=YEL, width=3)
        n = sum(seg(t, k * 0.032, k * 0.032 + 0.12) > 0.99 for k in range(len(tiles)))
        chip(d, 18, MH - 50, f"cenas: {n}/15" if t < 0.55 else ("equalizando cores e removendo nuvens" if t < 0.84 else "mosaico pronto"), dot=YEL)
    render("tecelao", base, ov, dict(title="TECELÃO", sub="mosaico de satélite para um estado inteiro",
           legend=[("line", WH, "limite da cena"), ("line", YEL, "limite estadual")]))

for f in (s_tracado, s_clareia, s_joio, s_censo, s_pilha, s_argos, s_crivo, s_sulco, s_eco, s_ignis, s_aceiro, s_queimada, s_harpia, s_spaa, s_barraginha, s_tecelao):
    nm = f.__name__[2:]
    alias = {"censo": "censo_mudas", "pilha": "pilhacerta", "eco": "ecosucessao", "queimada": "ignis_mapas"}.get(nm, nm)
    if ONLY and alias not in ONLY: continue
    f()

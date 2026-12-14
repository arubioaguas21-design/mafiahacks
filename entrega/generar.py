"""Genera los archivos de la colección "CUMBRE" (pegatina, vinilo pared,
vinilo camiseta, ilustración). Todo en milímetros. Textos convertidos a curvas.
Uso: python3 generar.py   (requiere reportlab, fonttools, poppler: pdftops/pdftoppm)
"""
import math, random, shutil, subprocess, os
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor, CMYKColor, CMYKColorSep, Color
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen

OUT = os.path.dirname(os.path.abspath(__file__))
FONTS = "/usr/share/fonts/opentype/inter/"
EVEN_ODD, NON_ZERO = 0, 1

# --- colores ------------------------------------------------------------
NAVY, TEAL, SAND = HexColor("#1d2b4f"), HexColor("#2a9d8f"), HexColor("#e9c46a")
ORANGE, RED, CREAM = HexColor("#f4a261"), HexColor("#e76f51"), HexColor("#fdf6e3")
CUT = CMYKColorSep(0, 1, 0, 0, spotName="CutContour", density=1)   # tinta plana de corte
HAIR = 0.25 * 0.3528                                                # 0,25 pt en mm

# --- texto a curvas ----------------------------------------------------
_fonts = {}
def font(name):
    if name not in _fonts:
        _fonts[name] = TTFont(FONTS + name)
    return _fonts[name]

class _Pen(BasePen):
    def __init__(self, gs, path, s, dx, dy):
        super().__init__(gs); self.p, self.s, self.dx, self.dy = path, s, dx, dy
    def t(self, pt): return (self.dx + pt[0] * self.s, self.dy + pt[1] * self.s)
    def _moveTo(self, pt): self.p.moveTo(*self.t(pt))
    def _lineTo(self, pt): self.p.lineTo(*self.t(pt))
    def _curveToOne(self, a, b, c): self.p.curveTo(*self.t(a), *self.t(b), *self.t(c))
    def _closePath(self): self.p.close()
    def _endPath(self): self.p.close()

def text_width(txt, fname, size, track=0.0):
    f = font(fname); s = size / f["head"].unitsPerEm; cmap = f.getBestCmap()
    w = sum(f["hmtx"][cmap[ord(ch)]][0] * s + track * size for ch in txt)
    return w - track * size

def text_path(p, txt, fname, size, x, y, track=0.0):
    """Añade el texto como curvas al path p (línea base en y). Devuelve ancho."""
    f = font(fname); gs = f.getGlyphSet(); s = size / f["head"].unitsPerEm
    cmap = f.getBestCmap(); x0 = x
    for ch in txt:
        g = cmap[ord(ch)]
        gs[g].draw(_Pen(gs, p, s, x, y))
        x += f["hmtx"][g][0] * s + track * size
    return x - x0 - track * size

def cap_height(fname, size):
    f = font(fname); return f["OS/2"].sCapHeight / f["head"].unitsPerEm * size

def text_centered(c, txt, fname, size, cx, y, track=0.0):
    w = text_width(txt, fname, size, track)
    p = c.beginPath(); text_path(p, txt, fname, size, cx - w / 2, y, track)
    c.drawPath(p, stroke=0, fill=1, fillMode=NON_ZERO)

# --- geometría ---------------------------------------------------------
def arc(p, cx, cy, r, a0, a1, move=False):
    """Arco circular con béziers (grados, a1>a0 antihorario)."""
    n = max(1, math.ceil(abs(a1 - a0) / 90)); d = (a1 - a0) / n
    k = 4 / 3 * math.tan(math.radians(d) / 4)
    for i in range(n):
        t0, t1 = math.radians(a0 + i * d), math.radians(a0 + (i + 1) * d)
        x0, y0 = cx + r * math.cos(t0), cy + r * math.sin(t0)
        x1, y1 = cx + r * math.cos(t1), cy + r * math.sin(t1)
        if i == 0:
            (p.moveTo if move else p.lineTo)(x0, y0)
        p.curveTo(x0 - k * r * math.sin(t0), y0 + k * r * math.cos(t0),
                  x1 + k * r * math.sin(t1), y1 - k * r * math.cos(t1), x1, y1)

def circle(p, cx, cy, r, ccw=True):
    if ccw: arc(p, cx, cy, r, 0, 360, move=True)
    else:   arc(p, cx, cy, r, 360, 0, move=True)
    p.close()

def poly(p, pts):
    p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    p.close()

def snow_cap(P, L, R, depth, zig, margin=0.0):
    """Polígono de nieve bajo el pico P (L y R: valles vecinos).
    margin>0 lo mete hacia dentro (para huecos en vinilo de un color)."""
    def side(Q):
        s = abs((P[1] - Q[1]) / (P[0] - Q[0]))
        h = margin * math.sqrt(1 + s * s) / s
        x = P[0] + (Q[0] - P[0]) / abs(Q[0] - P[0]) * (depth / s - h)
        return x, s
    xl, sl = side(L); xr, sr = side(R); yb = P[1] - depth
    top = (P[0], P[1] - margin * math.sqrt(1 + ((sl + sr) / 2) ** 2))
    w = xr - xl
    return [top, (xr, yb), (xl + w * 0.75, yb - zig), (xl + w * 0.5, yb - zig * 0.25),
            (xl + w * 0.25, yb - zig), (xl, yb)]

def save(c, path_noext, eps=True):
    c.showPage(); c.save()
    pdf = path_noext + ".pdf"
    shutil.copy(pdf, path_noext + ".ai")          # .ai compatible PDF (abre en Illustrator)
    if eps:
        subprocess.run(["pdftops", "-level3", "-eps", pdf, path_noext + ".eps"], check=True)

def preview(pdf, png, dpi=150):
    subprocess.run(["pdftoppm", "-png", "-r", str(dpi), "-singlefile", pdf, png[:-4]], check=True)

def new_canvas(path_noext, w, h, title):
    c = canvas.Canvas(path_noext + ".pdf", pagesize=(w * mm, h * mm))
    c.setTitle(title); c.setAuthor("Colección CUMBRE"); c.scale(mm, mm)
    return c

# =====================================================================
# 1. PEGATINA  (impresión a color + trazado de corte CutContour)
# =====================================================================
def pegatina(S=80):
    d = os.path.join(OUT, "01_pegatina"); os.makedirs(d, exist_ok=True)
    base = os.path.join(d, "pegatina_cumbre_%dmm" % S)
    c = new_canvas(base, S, S, "Pegatina CUMBRE"); k = S / 100.0
    c.saveState(); c.scale(k, k)                       # se diseña en 100x100
    cx = cy = 50
    # contenido recortado a r=42; anillo blanco 42..45; corte en 45
    c.saveState(); p = c.beginPath(); circle(p, cx, cy, 42.0); c.clipPath(p, stroke=0, fill=0)
    c.setFillColor(SAND); c.rect(0, 0, 100, 100, stroke=0, fill=1)
    c.setFillColor(ORANGE); p = c.beginPath(); circle(p, 62, 60, 15); c.drawPath(p, stroke=0, fill=1)
    back = [(0, 30), (18, 52), (30, 42), (48, 66), (66, 44), (80, 56), (100, 36), (100, 0), (0, 0)]
    c.setFillColor(TEAL); p = c.beginPath(); poly(p, back); c.drawPath(p, stroke=0, fill=1)
    c.setFillColor(CREAM); p = c.beginPath(); poly(p, snow_cap((48, 66), (30, 42), (66, 44), 9, 2.2))
    c.drawPath(p, stroke=0, fill=1)
    front = [(0, 22), (22, 44), (34, 36), (44, 46), (62, 30), (100, 24), (100, 0), (0, 0)]
    c.setFillColor(NAVY); p = c.beginPath(); poly(p, front); c.drawPath(p, stroke=0, fill=1)
    c.setFillColor(CREAM); p = c.beginPath(); poly(p, snow_cap((22, 44), (0, 22), (34, 36), 6, 1.6))
    c.drawPath(p, stroke=0, fill=1)
    c.setFillColor(CREAM); text_centered(c, "CUMBRE", "Inter-Black.otf", 11, cx, 15.5, 0.06)
    c.restoreState()
    c.restoreState()
    # trazado de corte (tamaño real)
    c.setStrokeColor(CUT); c.setLineWidth(HAIR)
    p = c.beginPath(); circle(p, cx * k, cy * k, 45 * k); c.drawPath(p, stroke=1, fill=0)
    save(c, base); preview(base + ".pdf", base + "_preview.png", 200)
    return base

# =====================================================================
# 2. VINILO PARED  (1 color, curvas limpias, sin solapes)
# =====================================================================
def vinilo_pared(W=450, H=180):
    d = os.path.join(OUT, "02_vinilo_pared"); os.makedirs(d, exist_ok=True)
    base = os.path.join(d, "vinilo_pared_cumbre_%dx%dmm" % (W, H))
    c = new_canvas(base, W, H, "Vinilo pared CUMBRE")
    c.setFillColor(CMYKColor(0, 0, 0, 1))
    # sol: anillo (un solo trazado con hueco)
    p = c.beginPath(); circle(p, 300, 150, 16, True); circle(p, 300, 150, 11, False)
    c.drawPath(p, stroke=0, fill=1, fillMode=EVEN_ODD)
    # montaña con nieve como hueco
    M = [(150, 95), (200, 125), (220, 113), (250, 140), (285, 108), (302, 119), (330, 95)]
    p = c.beginPath(); poly(p, M)
    cap = snow_cap((250, 140), (220, 113), (285, 108), 13, 3.0, margin=2.6)
    poly(p, cap[::-1])
    c.drawPath(p, stroke=0, fill=1, fillMode=EVEN_ODD)
    # texto justificado en bloque
    lines = ["CADA CIMA EMPIEZA", "CON UN PASO"]; F = "Inter-Black.otf"; tr = 0.04
    width = 330; sizes = [width / text_width(t, F, 1, tr) for t in lines]
    gap = 6; top = 86; heights = [cap_height(F, s) for s in sizes]
    y = top
    for t, s, h in zip(lines, sizes, heights):
        y -= h; p = c.beginPath(); text_path(p, t, F, s, (W - width) / 2, y, tr)
        c.drawPath(p, stroke=0, fill=1, fillMode=NON_ZERO); y -= gap
    assert y > 5, "el texto no cabe"
    save(c, base); preview(base + ".pdf", base + "_preview.png", 100)
    return base

# =====================================================================
# 3. VINILO CAMISETA  (3 colores de vinilo textil, sin superponer capas)
# =====================================================================
SHIRT = {
    "naranja": CMYKColorSep(0, 0.45, 0.65, 0, spotName="Vinilo_Naranja", density=1),
    "blanco":  CMYKColorSep(0.05, 0.03, 0.08, 0, spotName="Vinilo_Blanco", density=1),
    "amarillo": CMYKColorSep(0, 0.2, 0.7, 0, spotName="Vinilo_Amarillo", density=1),
}
def _camiseta_draw(c, only=None):
    def use(name):
        if only and only != name: return False
        c.setFillColor(SHIRT[name]); return True
    cx, cy, r = 125, 172, 60
    if use("naranja"):            # sol retro en franjas
        gaps = [(136, 139), (126, 130.5), (117, 122)]
        cuts = sorted(gaps, reverse=True); hi = cy + r; pieces = []
        for g0, g1 in cuts:
            pieces.append((g1, hi)); hi = g0
        pieces.append((max(hi - 9, cy - r + 0.01), hi))
        pieces = [q for q in pieces if q[0] < q[1]]
        for y1, y2 in pieces:
            y1 = max(y1, cy - r + 0.5)  # el sol queda cortado por abajo en recta
            a1 = math.degrees(math.asin((y1 - cy) / r))
            a2 = math.degrees(math.asin(min(1, (y2 - cy) / r)))
            p = c.beginPath(); arc(p, cx, cy, r, a1, a2, move=True)
            if a2 < 89.99: p.lineTo(cx - r * math.cos(math.radians(a2)), y2)
            arc(p, cx, cy, r, 180 - a2, 180 - a1); p.close()
            c.drawPath(p, stroke=0, fill=1)
    if use("blanco"):            # cordillera con nieve en hueco
        M = [(15, 62), (60, 92), (80, 80), (118, 106), (150, 78), (178, 96), (205, 76), (235, 62)]
        p = c.beginPath(); poly(p, M)
        for P, L, R, dep in [((118, 106), (80, 80), (150, 78), 12), ((60, 92), (15, 62), (80, 80), 8),
                             ((178, 96), (150, 78), (205, 76), 8)]:
            poly(p, snow_cap(P, L, R, dep, 2.6, margin=2.2)[::-1])
        c.drawPath(p, stroke=0, fill=1, fillMode=EVEN_ODD)
    if use("amarillo"):          # texto
        F = "Inter-Black.otf"; s = 200 / text_width("CUMBRE", F, 1, 0.05)
        text_centered(c, "CUMBRE", F, s, 125, 57 - cap_height(F, s), 0.05)
        F2 = "Inter-Bold.otf"; s2 = 200 / text_width("CADA CIMA EMPIEZA CON UN PASO", F2, 1, 0.12)
        text_centered(c, "CADA CIMA EMPIEZA CON UN PASO", F2, s2, 125, 6, 0.12)

def vinilo_camiseta():
    d = os.path.join(OUT, "03_vinilo_camiseta"); os.makedirs(d, exist_ok=True)
    base = os.path.join(d, "vinilo_camiseta_cumbre_250x250mm")
    c = new_canvas(base, 250, 250, "Vinilo camiseta CUMBRE (vista normal)")
    _camiseta_draw(c); save(c, base)
    # vista sobre camiseta oscura (solo para ver)
    c = new_canvas(base + "_mockup", 250, 250, "Mockup")
    c.setFillColor(NAVY); c.rect(0, 0, 250, 250, stroke=0, fill=1); _camiseta_draw(c)
    c.showPage(); c.save(); preview(base + "_mockup.pdf", base + "_preview.png", 120)
    os.remove(base + "_mockup.pdf")
    # archivos de corte: un archivo por color, EN ESPEJO (vinilo textil termoadhesivo)
    for name in SHIRT:
        b = os.path.join(d, "CORTE_espejo_%s" % name)
        c = new_canvas(b, 250, 250, "Corte espejo %s" % name)
        c.translate(250, 0); c.scale(-1, 1); _camiseta_draw(c, only=name); save(c, b)
        os.remove(b + ".pdf")
    return base

# =====================================================================
# 4. ILUSTRACIÓN  (color, para papel adhesivo / láser color)
# =====================================================================
def ridge(rng, x0, x1, y, amp, n=7, rough=0.55):
    pts = [(x0, y + rng.uniform(-amp, amp) * .5), (x1, y + rng.uniform(-amp, amp) * .5)]
    a = amp
    for _ in range(n):
        new = [pts[0]]
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            new += [((xa + xb) / 2, (ya + yb) / 2 + rng.uniform(-a, a)), (xb, yb)]
        pts = new; a *= rough
    return pts

def ilustracion(W=150, H=200):
    d = os.path.join(OUT, "04_ilustracion"); os.makedirs(d, exist_ok=True)
    base = os.path.join(d, "ilustracion_cumbre_%dx%dmm" % (W, H))
    B, M = 3, 12                      # sangrado y margen para marcas de corte
    PW, PH = W + 2 * M, H + 2 * M
    c = new_canvas(base, PW, PH, "Ilustración CUMBRE"); rng = random.Random(2027)
    c.translate(M, M)
    c.saveState(); p = c.beginPath(); p.rect(-B, -B, W + 2 * B, H + 2 * B); c.clipPath(p, stroke=0, fill=0)
    c.linearGradient(0, H + B, 0, -B, (NAVY, HexColor("#5b3a6e"), RED, ORANGE, HexColor("#f6d28b")),
                     (0, 0.35, 0.62, 0.8, 1), extend=True)
    for _ in range(90):                # estrellas
        x, y = rng.uniform(-B, W + B), rng.uniform(H * 0.62, H + B)
        v = rng.uniform(0.6, 1); c.setFillColor(Color(v, v, v * 0.95))
        p = c.beginPath(); circle(p, x, y, rng.uniform(0.15, 0.55)); c.drawPath(p, stroke=0, fill=1)
    c.setFillColor(HexColor("#d99a7f")); p = c.beginPath(); circle(p, W * .5, 82, 34); c.drawPath(p, stroke=0, fill=1)
    c.setFillColor(HexColor("#fbe7a1")); p = c.beginPath(); circle(p, W * .5, 82, 26); c.drawPath(p, stroke=0, fill=1)
    layers = [(HexColor("#c96b5c"), 78, 22), (HexColor("#8e4a63"), 64, 20),
              (HexColor("#4a3560"), 48, 16), (HexColor("#2a2a4f"), 34, 12)]
    for col, y, amp in layers:
        pts = ridge(rng, -B - 1, W + B + 1, y, amp)
        c.setFillColor(col); p = c.beginPath(); poly(p, pts + [(W + B + 1, -B - 1), (-B - 1, -B - 1)])
        c.drawPath(p, stroke=0, fill=1)
    front = ridge(rng, -B - 1, W + B + 1, 20, 6, rough=0.5)
    dark = HexColor("#141a30"); c.setFillColor(dark)
    p = c.beginPath(); poly(p, front + [(W + B + 1, -B - 1), (-B - 1, -B - 1)]); c.drawPath(p, stroke=0, fill=1)
    for _ in range(26):                # pinos
        x = rng.uniform(-2, W + 2); yb = min(yy for xx, yy in front if abs(xx - x) < 3) - 1
        h = rng.uniform(10, 24); w = h * 0.42
        p = c.beginPath()
        for i in range(3):
            t = yb + h * (0.18 + i * 0.24); ww = w * (1 - i * 0.25)
            poly(p, [(x - ww / 2, t), (x + ww / 2, t), (x, t + h * 0.42)])
        p.rect(x - 0.5, yb, 1, h * 0.2); c.drawPath(p, stroke=0, fill=1, fillMode=NON_ZERO)
    c.setFillColor(CREAM); text_centered(c, "CUMBRE", "Inter-Black.otf", 20, W / 2, H - 30, 0.35)
    c.setFillColor(SAND); text_centered(c, "CADA CIMA EMPIEZA CON UN PASO", "Inter-Medium.otf", 3.6, W / 2, H - 38, 0.3)
    c.restoreState()
    # marcas de corte
    c.setStrokeColor(CMYKColorSep(1, 1, 1, 1, spotName="All", density=1)); c.setLineWidth(HAIR)
    for x in (0, W):
        for y0, y1 in ((-M + 1, -B - 2), (H + B + 2, H + M - 1)): c.line(x, y0, x, y1)
    for y in (0, H):
        for x0, x1 in ((-M + 1, -B - 2), (W + B + 2, W + M - 1)): c.line(x0, y, x1, y)
    # contorno de corte para plotter (esquinas redondeadas, en la línea de corte)
    c.setStrokeColor(CUT); c.roundRect(0, 0, W, H, 4, stroke=1, fill=0)
    save(c, base)
    preview(base + ".pdf", base + "_preview.png", 120)
    subprocess.run(["pdftoppm", "-png", "-r", "300", "-singlefile", base + ".pdf", base + "_300ppp"], check=True)
    return base

# =====================================================================
# Referencia de ocupación 50x50 (SOLO para comprobar que cabe; NO se entrega montado)
# =====================================================================
def referencia(peg, pared, cam, ilu):
    from reportlab.lib.utils import ImageReader
    b = os.path.join(OUT, "_REFERENCIA_ocupacion_50x50")
    c = new_canvas(b, 500, 500, "Referencia ocupación")
    c.setFillColor(HexColor("#f2f2f2")); c.rect(0, 0, 500, 500, stroke=0, fill=1)
    def img(png, x, y, w, h, label):
        c.drawImage(ImageReader(png), x, y, w, h)
        c.setStrokeColor(HexColor("#999999")); c.setLineWidth(0.3); c.rect(x, y, w, h)
        c.setFillColor(HexColor("#333333")); c.setFont("Helvetica", 5); c.drawString(x, y - 6, label)
    img(pared + "_preview.png", 25, 300, 450, 180, "Vinilo pared 45x18 cm (1 color)")
    img(cam + "_preview.png", 15, 30, 250, 250, "Vinilo camiseta 25x25 cm (3 colores)")
    img(ilu + "_preview.png", 280, 85, 170 * 150 / 174, 224 * 150 / 174, "Ilustración 15x20 cm")
    img(peg + "_preview.png", 280, 0 + 12, 0, 0, "") if False else None
    for i, x in enumerate((282, 372)):
        c.drawImage(ImageReader(peg + "_preview.png"), x, 5, 70, 70, mask="auto")
    c.setFillColor(HexColor("#333333")); c.drawString(282, 0.5, "Pegatinas 8 cm (x2) - ver archivo")
    c.setFont("Helvetica-Bold", 9); c.setFillColor(RED)
    c.drawString(25, 488, "SOLO REFERENCIA DE ESPACIO (50x50 cm). NO ES ARCHIVO DE PRODUCCIÓN.")
    c.showPage(); c.save(); preview(b + ".pdf", b + ".png", 40); os.remove(b + ".pdf")

if __name__ == "__main__":
    a = pegatina(); b = vinilo_pared(); cc = vinilo_camiseta(); dd = ilustracion()
    referencia(a, b, cc, dd)
    print("OK")

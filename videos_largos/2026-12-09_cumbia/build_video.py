# -*- coding: utf-8 -*-
"""
build_video.py — Render del largo "LA CUMBIA" (formato CARRERA DE RELEVOS, derivado del debate MATE VS CAFÉ).
Plantilla reutilizable para "largos tipo debate" (ver README_DEBATE.md).

  guion.json (guion_data.py) + audio por bloque (voz.py) + imágenes/hero clips
  → clips por segmento (PIL frame a frame: duelo animado, round cards, marcador, fichas,
    gráficas pixel animadas, ilustraciones con Ken Burns + personaje + dato)  + HUD de pelea
  → concat → pista de voz con timeline exacto + SFX sintetizados + música (Lyria) con ducking
  → loudnorm −14 LUFS → subtítulos karaoke quemados + .srt aparte + capítulos reales.

Uso:
  python build_video.py --draft      # 960x540, rápido, para revisar ritmo
  python build_video.py              # final 1920x1080 30 fps
"""
import json, math, os, random, re, subprocess, sys, time, wave
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

BASE = Path(__file__).parent
REPO = BASE.parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(BASE))

DRAFT = "--draft" in sys.argv
W, H = (960, 540) if DRAFT else (1920, 1080)
S = W / 1920.0                       # factor de escala de todo el layout
FPS = 30
OUT = BASE / ("render_draft" if DRAFT else "render")
WORK = Path(os.getenv("MVC_WORK")) if os.getenv("MVC_WORK") else OUT / "work"
IMG = BASE / "assets" / "img"
HERO = BASE / "assets" / "hero"
PJ = REPO / "images" / "personajes"
FF = "ffmpeg"

TOTAL_VUELTAS = 7
# Banderas pixel (simplificadas, sin escudos) y colores del carro por país
PAISES = {
    "CO": {"nombre": "COLOMBIA", "col": (252, 209, 22), "col2": (0, 56, 147)},
    "AR": {"nombre": "ARGENTINA", "col": (117, 170, 219), "col2": (245, 245, 245)},
    "PE": {"nombre": "PERÚ", "col": (217, 16, 35), "col2": (245, 245, 245)},
    "CL": {"nombre": "CHILE", "col": (0, 57, 166), "col2": (213, 43, 30)},
    "MX": {"nombre": "MÉXICO", "col": (0, 104, 71), "col2": (206, 17, 38)},
}


def bandera(cod, w, h):
    """Bandera pixel-art (dibujada a baja resolución y escalada NEAREST)."""
    sw, sh = 24, 16
    im = Image.new("RGBA", (sw, sh), (0, 0, 0, 255))
    d = ImageDraw.Draw(im)
    if cod == "CO":
        d.rectangle([0, 0, sw, 7], fill=(252, 209, 22)); d.rectangle([0, 8, sw, 11], fill=(0, 56, 147)); d.rectangle([0, 12, sw, sh], fill=(206, 17, 38))
    elif cod == "AR":
        d.rectangle([0, 0, sw, sh], fill=(117, 170, 219)); d.rectangle([0, 5, sw, 10], fill=(245, 245, 245)); d.rectangle([11, 7, 12, 8], fill=(246, 180, 14))
    elif cod == "PE":
        d.rectangle([0, 0, sw, sh], fill=(217, 16, 35)); d.rectangle([8, 0, 15, sh], fill=(245, 245, 245))
    elif cod == "MX":
        d.rectangle([0, 0, 7, sh], fill=(0, 104, 71)); d.rectangle([8, 0, 15, sh], fill=(245, 245, 245)); d.rectangle([16, 0, sw, sh], fill=(206, 17, 38)); d.rectangle([11, 7, 12, 8], fill=(140, 90, 40))
    elif cod == "CL":
        d.rectangle([0, 0, sw, 7], fill=(245, 245, 245)); d.rectangle([0, 8, sw, sh], fill=(213, 43, 30)); d.rectangle([0, 0, 7, 7], fill=(0, 57, 166)); d.rectangle([3, 3, 4, 4], fill=(245, 245, 245))
    d.rectangle([0, 0, sw - 1, sh - 1], outline=(12, 10, 8))
    return im.resize((int(w), int(h)), Image.NEAREST)


_CARRO = {}
def carro(cod, largo):
    """Kart pixel-art visto de lado (mira a la derecha) con los colores del país y la bandera en el alerón."""
    k = (cod, int(largo))
    if k in _CARRO:
        return _CARRO[k]
    c, c2 = PAISES[cod]["col"], PAISES[cod]["col2"]
    sw, sh = 48, 22
    im = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    N = (12, 10, 8)
    d.rectangle([2, 4, 7, 11], fill=c2, outline=N)                    # alerón trasero
    d.polygon([(6, 10), (40, 10), (46, 14), (46, 16), (4, 16), (4, 12)], fill=c, outline=N)   # carrocería
    d.rectangle([10, 12, 40, 13], fill=c2)                             # franja
    d.rectangle([18, 5, 26, 10], fill=(40, 40, 50), outline=N)         # cabina
    d.ellipse([19, 1, 25, 7], fill=(245, 240, 228), outline=N)         # casco
    d.rectangle([22, 3, 25, 5], fill=(60, 140, 200))                   # visor
    for x in (7, 35):
        d.ellipse([x, 13, x + 9, 21], fill=(25, 25, 28), outline=N); d.rectangle([x + 3, 16, x + 6, 18], fill=(150, 150, 150))
    im = im.resize((int(largo), int(largo * sh / sw)), Image.NEAREST)
    f = bandera(cod, largo * 0.16, largo * 0.11)
    im.alpha_composite(f, (int(largo * 0.03), int(largo * 0.02)))
    _CARRO[k] = im
    return im


CAFE = (150, 92, 48)      # marrón café
CAFE_L = (214, 150, 92)
MATE = (74, 150, 62)      # verde mate
MATE_L = (140, 214, 110)
ORO = (242, 197, 106)
BLANCO = (245, 240, 228)
NEGRO = (12, 10, 8)

# ─────────────────────────── utilidades ───────────────────────────

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise RuntimeError(f"cmd falló: {' '.join(map(str, cmd))[:300]}\n{r.stderr[-1500:]}")
    return r


def dur_de(p) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


_FONTS = {}
def font(px, cual="black"):
    px = max(8, int(px))
    k = (px, cual)
    if k not in _FONTS:
        f = {"black": "ariblk.ttf", "bold": "arialbd.ttf", "impact": "impact.ttf", "mono": "consolab.ttf"}[cual]
        _FONTS[k] = ImageFont.truetype(f"C:/Windows/Fonts/{f}", px)
    return _FONTS[k]


def texto_pixel(txt, alto_px, color, borde=NEGRO, cual="black", grosor=2):
    """Texto con look PIXEL: se dibuja chico SIN antialias y se escala NEAREST."""
    factor = 4
    f = font(max(10, alto_px / factor), cual)
    d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    bb = d0.textbbox((0, 0), txt, font=f, stroke_width=grosor)
    w, h = bb[2] - bb[0] + 4, bb[3] - bb[1] + 4
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.fontmode = "1"                     # sin antialias
    d.text((2 - bb[0], 2 - bb[1]), txt, font=f, fill=color + (255,), stroke_width=grosor, stroke_fill=borde + (255,))
    return im.resize((w * factor, h * factor), Image.NEAREST)


def escalar(im, alto):
    alto = max(1, int(alto))
    return im.resize((max(1, int(im.width * alto / im.height)), alto), Image.LANCZOS)


def pegar_centrado(base, im, cx, cy):
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def capa(fr, rgba):
    fr.alpha_composite(Image.new("RGBA", fr.size, rgba))


_LADO_FUENTE = {"v": "izq"}
def fuente_abajo(fr, txt, px=26):
    """Fuente abreviada ARRIBA A LA DERECHA (abajo chocaba con los subtítulos)."""
    f = texto_pixel(txt, px * S, (215, 205, 185), NEGRO, cual="bold", grosor=1)
    m = (270 if os.getenv("MVC_SHORT") else 26) * S     # en shorts se recorta 240 px por lado
    caja = Image.new("RGBA", (int(f.width + 16 * S), int(f.height + 8 * S)), (0, 0, 0, 150))
    caja.alpha_composite(f, (int(8 * S), int(4 * S)))
    fr.alpha_composite(caja, (int(W - m - caja.width), int((300 if os.getenv("MVC_SHORT") else 14) * S)))


def ease_out(t):
    t = min(1, max(0, t))
    return 1 - (1 - t) ** 3


def back_out(t):
    t = min(1, max(0, t)); c = 1.70158
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2

# ─────────────────────────── assets ───────────────────────────

_SPR = {}
BASTET_ALIAS = {"explica": "senala", "envivo": "REPORTE"}

def sprite(quien, pose, alto):
    if quien == "gato":
        p = PJ / "gato" / f"gato_{pose or 'explica'}.png"
        if not p.exists():
            p = PJ / "gato" / "gato_explica.png"
    else:
        pose = BASTET_ALIAS.get(pose, pose) or "pregunta"
        p = REPO / "assets" / "hero" / "Bastet_reporte.png" if pose == "REPORTE" else PJ / "bastet" / f"bastet_{pose}.png"
        if not p.exists():
            p = PJ / "bastet" / "bastet_pregunta.png"
    k = (str(p), int(alto))
    if k not in _SPR:
        im = Image.open(p).convert("RGBA")
        if p.name not in ("Bastet_reporte.png", "gato_dinero.png"):   # esas dos no tienen huecos
            from sprite_fix import reparar_alpha
            im = Image.fromarray(reparar_alpha(np.array(im)))
        im = limpiar_sprite(im)
        _SPR[k] = escalar(im, alto)
    return _SPR[k]


def limpiar_sprite(im):
    """Quita restos de los PNG de pose: el nombre de archivo escrito debajo de los pies (bloque separado
    por filas vacías) y columnas/filas de 1 px sueltas. Recorta al contenido real."""
    al = np.array(im.getchannel("A")) > 20
    filas = al.sum(1) > 3
    idx = np.where(filas)[0]
    if len(idx):
        fin = idx[-1]
        # buscar un hueco de ≥6 filas vacías en el 12 % inferior → lo de abajo es texto suelto
        lim = int(idx[0] + (idx[-1] - idx[0]) * 0.88)
        vacias = 0
        for r in range(lim, idx[-1] + 1):
            vacias = vacias + 1 if not filas[r] else 0
            if vacias >= 6:
                fin = r - vacias
                break
        cols = np.where(al[: fin + 1].sum(0) > 3)[0]
        im = im.crop((int(cols[0]), int(idx[0]), int(cols[-1]) + 1, int(fin) + 1))
    return im


_DARK = {}
def oscuro(sp, f):
    k = (id(sp), f)
    if k not in _DARK:
        _DARK[k] = ImageEnhance.Brightness(sp).enhance(f)
    return _DARK[k]


_BG = {}
def fondo(nombre, margen=1.12):
    """Imagen de fondo pre-escalada con margen para Ken Burns."""
    k = (nombre, margen)
    if k not in _BG:
        p = IMG / f"{nombre}.png"
        im = Image.open(p).convert("RGB")
        arr = np.asarray(im).astype(int).mean(2)          # recorta bordes negros (letterbox de la IA)
        fil = np.where(arr.mean(1) > 10)[0]; col = np.where(arr.mean(0) > 10)[0]
        im = im.crop((int(col[0]), int(fil[0]), int(col[-1]) + 1, int(fil[-1]) + 1))
        tw, th = int(W * margen), int(H * margen)
        r = max(tw / im.width, th / im.height)
        im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
        _BG[k] = im
    return _BG[k]


def ken_burns(im, p, mov):
    """p∈[0,1]. Devuelve frame W×H RGBA con zoom/paneo suave (subpíxel)."""
    iw, ih = im.size
    if mov == "zoom_out":
        z = 1.0 + 0.10 * (1 - p)
    elif mov in ("pan_left", "pan_right"):
        z = 1.04
    else:
        z = 1.0 + 0.10 * p
    cw0 = min(iw, ih * W / H); ch0 = cw0 * H / W
    cw, ch = cw0 / z, ch0 / z
    if mov == "pan_left":
        x0 = (iw - cw) * (1 - p)
    elif mov == "pan_right":
        x0 = (iw - cw) * p
    else:
        x0 = (iw - cw) / 2
    y0 = (ih - ch) / 2
    return im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch)).convert("RGBA")

# ─────────────────────────── HUD de pelea ───────────────────────────

def hud(orden, ronda_txt, serio=False):
    """HUD de carrera compacto: posiciones en UNA fila (número + bandera) arriba a la izquierda + vuelta arriba al centro."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0 = int(22 * S), int(18 * S)
    fh, fw = 34 * S, 51 * S
    if orden:
        paso = 26 * S + fw + 18 * S
        d.rectangle([x0 - 8 * S, y0 - 8 * S, x0 + paso * len(orden), y0 + fh + 8 * S], fill=(0, 0, 0, 175))
        for i, cod in enumerate(orden):
            x = x0 + i * paso
            pos = texto_pixel(f"{i+1}", 22 * S, ORO if i == 0 else BLANCO, NEGRO, grosor=1)
            im.alpha_composite(pos, (int(x), int(y0 + fh / 2 - pos.height / 2)))
            im.alpha_composite(bandera(cod, fw, fh), (int(x + 26 * S), int(y0)))
    if ronda_txt:
        rt = texto_pixel(ronda_txt, 30 * S, ORO, NEGRO, grosor=1)
        bx = W / 2 - rt.width / 2
        d.rectangle([bx - 18 * S, y0 - 8 * S, bx + rt.width + 18 * S, y0 + rt.height + 4 * S], fill=(0, 0, 0, 180), outline=ORO + (255,), width=max(1, int(3 * S)))
        im.alpha_composite(rt, (int(bx), int(y0 - 2 * S)))
    return im


def hud_pelea(cafe, mate, ronda_txt, serio=False):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pad, bh, bw = int(26 * S), int(34 * S), int(560 * S)
    y = int(22 * S)
    # barras tipo "vida" (puntos de 5)
    for lado in ("cafe", "mate"):
        col, coll = (CAFE, CAFE_L) if lado == "cafe" else (MATE, MATE_L)
        pts = cafe if lado == "cafe" else mate
        x0 = pad if lado == "cafe" else W - pad - bw
        d.rectangle([x0 - 4 * S, y - 4 * S, x0 + bw + 4 * S, y + bh + 4 * S], fill=(0, 0, 0, 200))
        d.rectangle([x0, y, x0 + bw, y + bh], fill=(40, 34, 30, 230))
        n = 5
        seg = (bw - (n - 1) * 6 * S) / n
        for i in range(n):
            j = i if lado == "cafe" else n - 1 - i
            xs = x0 + j * (seg + 6 * S)
            lleno = i < pts
            d.rectangle([xs, y + 4 * S, xs + seg, y + bh - 4 * S],
                        fill=(coll if lleno else (70, 62, 56)) + ((255,) if not serio else (170,)))
            if lleno:
                d.rectangle([xs, y + 4 * S, xs + seg, y + 10 * S], fill=(255, 255, 255, 90))
        nombre = texto_pixel("CAFÉ" if lado == "cafe" else "MATE", 40 * S, col if not serio else (120, 110, 100), BLANCO, grosor=1)
        nx = x0 if lado == "cafe" else x0 + bw - nombre.width
        im.alpha_composite(nombre, (int(nx), int(y + bh + 8 * S)))
        num = texto_pixel(str(pts), 54 * S, ORO, NEGRO)
        ux = x0 + bw + 14 * S if lado == "cafe" else x0 - 14 * S - num.width
        im.alpha_composite(num, (int(ux), int(y - 8 * S)))
    rt = texto_pixel(ronda_txt, 30 * S, BLANCO, NEGRO, grosor=1)
    pegar_centrado(im, rt, W / 2, y + bh / 2)
    return im


# ─────────────────────────── gráficas pixel animadas ───────────────────────────

def _fmt(v):
    if abs(v) >= 100:
        s = f"{v:,.0f}".replace(",", ".")
    elif abs(v) >= 10:
        s = f"{v:.1f}".rstrip("0").rstrip(".")
    elif abs(v) >= 1:
        s = f"{v:.2f}".rstrip("0").rstrip(".")
    else:
        s = f"{v:.2f}"
    return s.replace(".", ",") if "." in s and abs(v) < 100 else s


def color_label(lbl):
    for cod, v in PAISES.items():
        if v["nombre"].lower() in lbl.lower():
            return v["col"], ORO
    return (150, 120, 40), ORO


def grafica_frame(spec, t, dur, bg):
    fr = bg.copy()
    d = ImageDraw.Draw(fr)
    capa(fr, (10, 8, 6, 165)); d = ImageDraw.Draw(fr)
    p = ease_out(t / 1.3)
    tit = texto_pixel(spec["titulo"].upper(), 54 * S, ORO, NEGRO)
    if tit.width > W * 0.9:
        tit = escalar(tit, tit.height * W * 0.9 / tit.width)
    pegar_centrado(fr, tit, W / 2, 175 * S)
    datos = spec["datos"]
    unidad = spec.get("unidad", "")
    if spec.get("forma") == "numero":
        v = datos[0][1] * p
        num = texto_pixel(_fmt(v) if p < 1 else _fmt(datos[0][1]), 210 * S, BLANCO, NEGRO, grosor=3)
        pegar_centrado(fr, num, W / 2, 520 * S)
        u = texto_pixel(unidad.upper(), 64 * S, ORO, NEGRO)
        pegar_centrado(fr, u, W / 2, 700 * S)
        if datos[0][0]:
            l = texto_pixel(datos[0][0], 40 * S, (200, 190, 170), NEGRO, grosor=1)
            pegar_centrado(fr, l, W / 2, 800 * S)
    else:
        n = len(datos)
        vmax = max(v for _, v in datos) or 1
        x_lbl, x0, x1 = 60 * S, 720 * S, 1400 * S
        top, alto_fila = 300 * S, min(170 * S, 560 * S / n)
        for i, (lbl, v) in enumerate(datos):
            pi = ease_out((t - 0.15 * i) / 1.2)
            y = top + i * alto_fila + alto_fila * 0.15
            bh = alto_fila * 0.62
            col, coll = color_label(lbl)
            L = texto_pixel(lbl, 38 * S, BLANCO, NEGRO, grosor=1)
            if L.width > x0 - x_lbl - 20 * S:
                L = escalar(L, L.height * (x0 - x_lbl - 20 * S) / L.width)
            fr.alpha_composite(L, (int(x0 - 24 * S - L.width), int(y + bh / 2 - L.height / 2)))
            ancho = max(6 * S, (x1 - x0) * (v / vmax) * pi)
            d.rectangle([x0, y, x0 + ancho, y + bh], fill=col + (255,), outline=NEGRO + (255,), width=max(1, int(4 * S)))
            d.rectangle([x0 + 4 * S, y + 4 * S, x0 + max(4 * S, ancho - 4 * S), y + bh * 0.28], fill=coll + (255,))
            val = texto_pixel(f"{_fmt(v * pi) if pi < 1 else _fmt(v)} {unidad}", 44 * S, ORO, NEGRO)
            fr.alpha_composite(val, (int(x0 + ancho + 18 * S), int(y + bh / 2 - val.height / 2)))
    if spec.get("fuente"):
        fuente_abajo(fr, "Fuente: " + spec["fuente"])
    return fr


# ─────────────────────────── mapas pixel ───────────────────────────

def mapa(nombre):
    """Mapa pixel del Caribe colombiano con el río Magdalena y los pueblos que se disputan la cuna."""
    out = IMG / f"{nombre}.png"
    if out.exists():
        return
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MP
    feats = json.loads((REPO / "assets" / "geo" / "world_110m.geojson").read_text(encoding="utf-8"))["features"]
    def anillos(g):
        cs = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for pol in cs:
            yield pol[0]
    XMIN, XMAX, YMIN, YMAX = -81.0, -65.0, 1.5, 12.5
    w, h = 480, 270
    fig = plt.figure(figsize=(w / 100, h / 100), dpi=100)
    fig.patch.set_facecolor("#1b3a5c")
    ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off"); ax.set_facecolor("#1b3a5c")
    for ft in feats:
        n = ft["properties"].get("NAME")
        for ring in anillos(ft["geometry"]):
            ax.add_patch(MP(ring, closed=True, facecolor="#e0b43c" if n == "Colombia" else "#3d4a3a", edgecolor="#1b3a5c", linewidth=0.5))
    rio = [(-76.0, 2.0), (-75.3, 4.0), (-74.85, 5.6), (-74.6, 7.0), (-74.1, 8.3), (-73.98, 9.0), (-74.43, 9.25), (-74.6, 9.8), (-74.8, 10.4), (-74.85, 11.1)]
    ax.plot([x for x, _ in rio], [y for _, y in rio], color="#4fb3ff", lw=2.2, solid_capstyle="round")
    ax.set_xlim(XMIN, XMAX); ax.set_ylim(YMIN, YMAX)
    fig.savefig(out.with_suffix(".tmp.png"), facecolor="#1b3a5c", dpi=100)
    plt.close(fig)
    im = Image.open(out.with_suffix(".tmp.png")).convert("RGB").resize((1920, 1080), Image.NEAREST)
    d = ImageDraw.Draw(im)
    px = lambda lon, lat: ((lon - XMIN) / (XMAX - XMIN) * 1920, (YMAX - lat) / (YMAX - YMIN) * 1080)
    def punto(txt, lon, lat, dx, dy, col=BLANCO):
        x, y = px(lon, lat)
        d.rectangle([x - 9, y - 9, x + 9, y + 9], fill=(206, 17, 38), outline=NEGRO, width=3)
        t = texto_pixel(txt, 44, col, NEGRO)
        im.paste(t, (int(x + dx), int(y + dy - t.height / 2)), t)
    punto("BARRANQUILLA", -74.8, 11.0, 26, -10)
    punto("CARTAGENA", -75.5, 10.4, -330, 0)
    punto("MOMPOX", -74.43, 9.24, -260, 10)
    punto("EL BANCO", -73.98, 9.0, 26, 18)
    t = texto_pixel("RÍO MAGDALENA", 40, (150, 215, 255), NEGRO)
    x, y = px(-74.7, 6.6); im.paste(t, (int(x + 30), int(y)), t)
    t = texto_pixel("Fuente: MinCultura · Radio Nacional", 30, (210, 200, 180), NEGRO, cual="bold", grosor=1)
    im.paste(t, (1880 - t.width, 1030), t)
    im.save(out)
    out.with_suffix(".tmp.png").unlink()


# ─────────────────────────── datos en pantalla para ilustraciones ───────────────────────────

DATO_IMG = {
    "h_colegiala_francia": ("LA COLEGIALA: COMPUESTA EN PERÚ · 1975", "Wikipedia · BBC Mundo"),
    "v1_gaitas": ("INDÍGENA: GAITA Y CAÑA DE MILLO", "El Heraldo · MinCultura"),
    "v1_tambores": ("AFRICANO: TAMBORES · ESPAÑOL: VESTIDO Y COPLAS", "El Heraldo · Wikipedia"),
    "v2_discos_fuentes": ("DISCOS FUENTES · CARTAGENA, 1934", "Wikipedia · UdeA"),
    "v2_pollera_colora": ("LA POLLERA COLORÁ · 1960", "Canal Trece · Wikipedia"),
    "v2_tribunal": ("2000: MÚSICA DE MADERA, LETRA DE CHOPERENA", "El Heraldo · El Espectador"),
    "v2_sonora_dinamita": ("SONORA DINAMITA · CARTAGENA, 1960", "Radio Nacional · EcuRed"),
    "v2_piragua": ("JOSÉ BARROS · EL BANCO, MAGDALENA", "Semana · Radio Nacional"),
    "v3_estudiantes": ("LA PLATA · 1955", "El Litoral · Notife"),
    "v4_selva_banda": ("PUCALLPA · MOYOBAMBA · LIMA", "El Peruano · Radio Nacional"),
    "v4_colegiala": ("WALTER LEÓN · LOS ILUSIONISTAS · 1975", "Wikipedia · BBC Mundo"),
    "v4_shapis_estadio": ("LOS SHAPIS · HUANCAYO, 1981", "Wikipedia · Diario Correo"),
    "v5_amparito": ("AMPARITO JIMÉNEZ: COLOMBIANA EN CHILE", "La Tercera · Wikipedia"),
    "v5_sonora_palacios": ("SONORA PALACIOS · SANTIAGO, 1961–62", "La Tercera · Wikipedia"),
    "v6_tepito": ("SONIDO LA CHANGA · TEPITO, 1968", "El Financiero · Chilango"),
    "v6_monterrey_acordeon": ("CELSO PIÑA · MONTERREY, 2001", "Rolling Stone · Wikipedia"),
    "v6_frontera": ("NO SE VA: ORIGINAL DE MORAT (COLOMBIA)", "Billboard · Wikipedia"),
    "v7_ruta": ("GILDA · 1996", "Wikipedia · El Intransigente"),
    "v7_villa": ("CUMBIA VILLERA · CRISIS DE 2001", "Wikipedia · La Jornada"),
    "hero_07_santuario": ("SANTUARIO DE GILDA · RUTA 12", "Wikipedia · La Capital"),
}


def dato_overlay(clave, t):
    if clave not in DATO_IMG:
        return None
    txt, fuente = DATO_IMG[clave]
    p = ease_out((t - 0.4) / 0.35)
    if p <= 0:
        return None
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tt = texto_pixel(txt, 50 * S, ORO, NEGRO)
    if tt.width > W * 0.8:
        tt = escalar(tt, tt.height * W * 0.8 / tt.width)
    bx = W / 2 - tt.width / 2 - 26 * S
    by = 128 * S
    d = ImageDraw.Draw(im)
    d.rectangle([bx, by, bx + tt.width + 52 * S, by + tt.height + 30 * S], fill=(10, 8, 6, int(215 * p)), outline=ORO + (int(255 * p),), width=max(1, int(4 * S)))
    tt.putalpha(tt.getchannel("A").point(lambda a: int(a * p)))
    im.alpha_composite(tt, (int(bx + 26 * S), int(by + 15 * S)))
    fuente_abajo(im, "Fuente: " + fuente, 24)
    return im


# ─────────────────────────── escenas ───────────────────────────

def personajes(fr, t, quien, pose_g, pose_b, impacto=False, serio=False):
    """Gato a la izquierda, Bastet a la derecha. Habla el `quien`: rebota y brilla; el otro, atenuado."""
    altos = {"gato": 760 * S, "bastet": 740 * S}
    for pj, cx, pose in (("gato", 480 * S, pose_g), ("bastet", 1440 * S, pose_b)):
        habla = (pj == quien)
        alto = altos[pj] * (1.0 if habla else 0.90)
        sp = sprite(pj, pose, alto)
        if habla:
            dy = -abs(math.sin(2 * math.pi * 2.0 * t)) * 16 * S
            if t < 0.22:
                dy -= (1 - t / 0.22) * 40 * S
        else:
            dy = math.sin(2 * math.pi * 0.5 * t) * 5 * S
            sp = oscuro(sp, 0.55 if not serio else 0.45)
        # sombra
        sh = Image.new("RGBA", (int(sp.width * 0.8), int(46 * S)), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([0, 0, sh.width - 1, sh.height - 1], fill=(0, 0, 0, 110))
        base_y = H - 34 * S
        fr.alpha_composite(sh, (int(cx - sh.width / 2), int(base_y - sh.height / 2)))
        x = cx - sp.width / 2
        if impacto and not habla and t < 0.35:
            x += math.sin(t * 90) * 18 * S * (1 - t / 0.35)
        fr.alpha_composite(sp, (int(x), int(base_y - sp.height + dy)))


ENTRADA = ["CO", "AR", "PE", "CL", "MX"]


def bg_cabina():
    return fondo("cabina_carrera", 1.10)


def escena_duelo(seg, t, dur, ctx):
    p = t / max(dur, 0.01)
    fr = ken_burns(bg_cabina(), 0.5 + 0.5 * p if ctx["n"] % 2 else 0.5 - 0.5 * p, "zoom_in")
    personajes(fr, t, seg["quien"], ctx["pose_g"], ctx["pose_b"], impacto=seg.get("sfx") == "punch")
    return fr


def escena_img(seg, t, dur, ctx):
    nombre = seg["visual"]["img"]
    bg = fondo(nombre, 1.12)
    fr = ken_burns(bg, t / max(dur, 0.01), seg["visual"].get("mov", "zoom_in"))
    if seg["quien"] in ("gato", "bastet") and not nombre.startswith("mapa"):
        pose = seg["pose"]
        sp = sprite(seg["quien"], pose, 430 * S)
        pin = ease_out(t / 0.35)
        dy = -abs(math.sin(2 * math.pi * 2.0 * t)) * 8 * S
        x = (-sp.width + (sp.width + 30 * S) * pin) if seg["quien"] == "gato" else (W - (sp.width + 30 * S) * pin)
        fr.alpha_composite(sp, (int(x), int(H - sp.height + 18 * S + dy)))
    ov = dato_overlay(nombre, t)
    if ov:
        fr.alpha_composite(ov)
    return fr


def escena_grafica(seg, t, dur, ctx):
    bg = ken_burns(bg_cabina(), 0.5, "zoom_in").filter(ImageFilter.GaussianBlur(10 * S))
    fr = grafica_frame(seg["visual"]["spec"], t, dur, bg)
    if seg["quien"] in ("gato", "bastet"):
        sp = sprite(seg["quien"], seg["pose"], 300 * S)
        pin = ease_out(t / 0.3)
        x = (-sp.width + (sp.width + 10 * S) * pin) if seg["quien"] == "gato" else (W - (sp.width + 10 * S) * pin)
        fr.alpha_composite(sp, (int(x), int(H - sp.height + 10 * S - abs(math.sin(2 * math.pi * 2 * t)) * 6 * S)))
    return fr


def cuadros(d, x0, y0, x1, y1, lado, off=0.0):
    """Patrón a cuadros (bandera de meta)."""
    nx = int((x1 - x0) / lado) + 2
    ny = int((y1 - y0) / lado) + 1
    for i in range(-1, nx):
        for j in range(ny):
            if (i + j) % 2 == 0:
                x = x0 + i * lado + off % (2 * lado)
                d.rectangle([x, y0 + j * lado, x + lado, y0 + (j + 1) * lado], fill=(245, 245, 245))


def escena_round(seg, t, dur, ctx):
    v = seg["visual"]
    fr = Image.new("RGBA", (W, H), (14, 12, 16, 255))
    d = ImageDraw.Draw(fr)
    off = t * 700 * S
    cuadros(d, 0, 0, W, H * 0.16, 54 * S, -off)
    cuadros(d, 0, H * 0.84, W, H, 54 * S, off)
    for i in range(-4, 30):           # líneas de velocidad
        x = i * 120 * S - (t * 1400 * S) % (120 * S)
        d.polygon([(x, H * 0.18), (x + 50 * S, H * 0.18), (x + 50 * S - 260 * S, H * 0.82), (x - 260 * S, H * 0.82)],
                  fill=(40, 30, 22) if i % 2 else (24, 22, 30))
    d.rectangle([0, H * 0.30, W, H * 0.70], fill=(8, 6, 5, 235))
    k = back_out(t / 0.35) if t < 0.35 else 1.0
    z = 2.6 - 1.6 * k if t < 0.35 else 1.0
    big = texto_pixel(f"VUELTA {v['n']}/{TOTAL_VUELTAS}", 170 * S * z, ORO, NEGRO, grosor=3)
    sx = math.sin(t * 80) * 14 * S * max(0, 1 - (t - 0.3) / 0.25) if t > 0.3 else 0
    pegar_centrado(fr, big, W / 2 + sx, H * 0.44)
    if t > 0.45:
        sub = texto_pixel(v["nombre"], 70 * S, BLANCO, NEGRO)
        if sub.width > W * 0.9:
            sub = escalar(sub, sub.height * W * 0.9 / sub.width)
        a = ease_out((t - 0.45) / 0.3)
        sub.putalpha(sub.getchannel("A").point(lambda x: int(x * a)))
        pegar_centrado(fr, sub, W / 2, H * 0.61)
    # un carrito cruza la pantalla
    cod = ctx["orden"][0] if ctx["orden"] else "CO"
    c = carro(cod, 300 * S)
    cx = -c.width + (W + 2 * c.width) * min(1, t / max(dur * 0.9, 0.5))
    fr.alpha_composite(c, (int(cx), int(H * 0.82 - c.height)))
    if 0.30 < t < 0.40:
        fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(200 * (1 - (t - 0.3) / 0.1)))))
    return fr


def pista_base(t):
    """Fondo de la pista: tribuna (imagen IA) arriba + asfalto con carriles que corren."""
    bg = ken_burns(fondo("pista_carrera", 1.06), 0.5, "zoom_in")
    d = ImageDraw.Draw(bg)
    y0 = H * 0.50
    d.rectangle([0, y0, W, H], fill=(52, 52, 58, 255))
    # pianito (bordillo) arriba y abajo
    lado = 40 * S; off = (t * 900 * S) % (2 * lado)
    for y in (y0, H - 22 * S):
        for i in range(-2, int(W / lado) + 3):
            d.rectangle([i * lado - off, y, i * lado - off + lado, y + 22 * S], fill=(206, 17, 38) if i % 2 else (245, 245, 245))
    return bg


def escena_carrera(seg, t, dur, ctx):
    v = seg["visual"]
    orden = v["orden"]
    prev = ctx.get("orden_prev") or []
    fr = pista_base(t)
    d = ImageDraw.Draw(fr)
    carriles = [c for c in ENTRADA if c in orden]
    n = max(3, len(carriles))
    y_top, y_bot = H * 0.50 + 26 * S, H * 0.86
    alto = (y_bot - y_top) / n
    off = (t * 1600 * S) % (160 * S)
    for k in range(1, len(carriles)):
        y = y_top + k * alto
        for i in range(-1, int(W / (160 * S)) + 2):
            x = i * 160 * S - off
            d.rectangle([x, y - 3 * S, x + 80 * S, y + 3 * S], fill=(230, 230, 230))
    largo = min(300 * S, alto * 2.2)
    def xpos(rank):
        return W * 0.70 - rank * W * 0.14
    p = ease_out((t - 0.25) / 1.1)
    for cod in carriles:
        r1 = orden.index(cod)
        if cod in prev:
            x0 = xpos(prev.index(cod))
        else:
            x0 = -largo * 1.3
        x = x0 + (xpos(r1) - x0) * p
        x += math.sin(t * 3 + ENTRADA.index(cod)) * 8 * S
        lane = carriles.index(cod)
        c = carro(cod, largo)
        cy = y_top + lane * alto + alto / 2
        y = cy - c.height / 2 - abs(math.sin(t * 18 + lane)) * 3 * S
        if cod == v.get("foco"):
            glow = Image.new("RGBA", (int(c.width + 40 * S), int(c.height + 40 * S)), (0, 0, 0, 0))
            ImageDraw.Draw(glow).ellipse([0, 0, glow.width - 1, glow.height - 1], fill=ORO + (110,))
            glow = glow.filter(ImageFilter.GaussianBlur(14 * S))
            fr.alpha_composite(glow, (int(x - 20 * S), int(y - 20 * S)))
        # estela de velocidad
        for k in range(3):
            d.rectangle([x - (40 + 50 * k) * S, cy - 4 * S + k * 6 * S, x - (10 + 50 * k) * S, cy - 1 * S + k * 6 * S], fill=(200, 200, 210))
        fr.alpha_composite(c, (int(x), int(y)))
        pos = texto_pixel(f"{r1+1}º", 34 * S, ORO if r1 == 0 else BLANCO, NEGRO, grosor=1)
        fr.alpha_composite(pos, (int(x + c.width + 10 * S), int(cy - pos.height / 2)))
    # mensaje grande
    msg = texto_pixel(v["msg"], 84 * S, ORO, NEGRO, grosor=3)
    if msg.width > W * 0.92:
        msg = escalar(msg, msg.height * W * 0.92 / msg.width)
    a = ease_out((t - 0.1) / 0.3)
    caja = Image.new("RGBA", (int(msg.width + 60 * S), int(msg.height + 36 * S)), (8, 6, 5, int(220 * a)))
    ImageDraw.Draw(caja).rectangle([0, 0, caja.width - 1, caja.height - 1], outline=ORO + (int(255 * a),), width=max(1, int(5 * S)))
    caja.alpha_composite(msg, (int(30 * S), int(18 * S)))
    caja.putalpha(caja.getchannel("A").point(lambda x: int(x * a)))
    pegar_centrado(fr, caja, W / 2, H * 0.13 + (1 - a) * -60 * S)
    return fr


def escena_titulo(seg, t, dur, ctx):
    fr = ken_burns(fondo("pista_carrera", 1.10), t / max(dur, .01), "zoom_in")
    capa(fr, (0, 0, 0, 120))
    d = ImageDraw.Draw(fr)
    # semáforo: 4 luces rojas que se encienden una a una, luego verde
    nl = 4
    verde = t > 1.5
    bx0, by0 = W / 2 - 330 * S, 90 * S
    d.rectangle([bx0, by0, bx0 + 660 * S, by0 + 190 * S], fill=(20, 20, 24), outline=NEGRO, width=int(8 * S))
    for i in range(nl):
        cx = bx0 + 95 * S + i * 157 * S
        on = verde or t > 0.25 + i * 0.3
        col = (60, 230, 90) if verde else ((235, 40, 40) if on else (70, 20, 20))
        d.ellipse([cx - 58 * S, by0 + 37 * S, cx + 58 * S, by0 + 153 * S], fill=col, outline=NEGRO, width=int(5 * S))
        if on:
            d.ellipse([cx - 40 * S, by0 + 50 * S, cx - 10 * S, by0 + 80 * S], fill=(255, 255, 255))
    if verde:
        k = back_out((t - 1.5) / 0.4)
        t1 = texto_pixel("GRAN PREMIO", 110 * S * max(0.2, k), BLANCO, NEGRO, grosor=3)
        t2 = texto_pixel("DE LA CUMBIA", 170 * S * max(0.2, k), ORO, NEGRO, grosor=4)
        pegar_centrado(fr, t1, W / 2, H * 0.47)
        pegar_centrado(fr, t2, W / 2, H * 0.63)
        if t < 1.6:
            fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(200 * (1 - (t - 1.5) / 0.1)))))
    # parrilla
    for i, cod in enumerate(ENTRADA):
        c = carro(cod, 230 * S)
        x = 60 * S + i * 370 * S + (max(0, t - 1.5) ** 2) * 900 * S
        fr.alpha_composite(c, (int(x), int(H - c.height - 30 * S)))
    return fr


def trofeo(alto):
    sw, sh = 20, 24
    im = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    G, Gl, N = (226, 172, 40), (255, 222, 110), (12, 10, 8)
    d.rectangle([3, 1, 16, 10], fill=G, outline=N); d.rectangle([5, 2, 7, 8], fill=Gl)
    d.rectangle([0, 2, 3, 7], outline=N); d.rectangle([16, 2, 19, 7], outline=N)
    d.rectangle([8, 11, 11, 16], fill=G, outline=N)
    d.rectangle([4, 17, 15, 22], fill=(110, 70, 40), outline=N)
    return im.resize((int(alto * sw / sh), int(alto)), Image.NEAREST)


def escena_podio(seg, t, dur, ctx):
    v = seg["visual"]
    fr = ken_burns(fondo("pista_carrera", 1.10), 0.5, "zoom_in").filter(ImageFilter.GaussianBlur(8 * S))
    capa(fr, (0, 0, 0, 140))
    a = ease_out(t / 0.3)
    tit = texto_pixel(f"TROFEO {v['premio']}", 84 * S, ORO, NEGRO, grosor=3)
    pegar_centrado(fr, tit, W / 2, H * 0.14 + (1 - a) * -60 * S)
    k = back_out((t - 0.2) / 0.45) if t > 0.2 else 0
    if k > 0:
        tr = trofeo(470 * S * max(0.05, k))
        pegar_centrado(fr, tr, W * 0.62, H * 0.49)
        nm = texto_pixel(PAISES[v["pais"]]["nombre"], 96 * S, BLANCO, NEGRO, grosor=3)
        f = bandera(v["pais"], nm.height * 1.5, nm.height)
        ancho = f.width + 30 * S + nm.width
        fr.alpha_composite(f, (int(W * 0.62 - ancho / 2), int(H * 0.79 - f.height / 2)))
        fr.alpha_composite(nm, (int(W * 0.62 - ancho / 2 + f.width + 30 * S), int(H * 0.79 - nm.height / 2)))
    sp = sprite("gato", "senala", 520 * S)
    fr.alpha_composite(sp, (int(40 * S), int(H - sp.height)))
    if 0.2 < t < 0.3:
        fr.alpha_composite(Image.new("RGBA", (W, H), (255, 240, 200, int(160 * (1 - (t - 0.2) / 0.1)))))
    return fr


def escena_endscreen(seg, t, dur, ctx):
    t_abs = ctx["t_end"] + t
    fr = ken_burns(bg_cabina(), 0.5 + 0.02 * t_abs, "zoom_in").filter(ImageFilter.GaussianBlur(5 * S))
    capa(fr, (0, 0, 0, 120))
    titulo = texto_pixel("¿CUÁL ES LA CUMBIA DE TU PAÍS?", 80 * S, ORO, NEGRO, grosor=3)
    if titulo.width > W * 0.92:
        titulo = escalar(titulo, titulo.height * W * 0.92 / titulo.width)
    pegar_centrado(fr, titulo, W / 2, 150 * S)
    c = texto_pixel("TE LEO EN LOS COMENTARIOS", 44 * S, BLANCO, NEGRO, grosor=1)
    pegar_centrado(fr, c, W / 2, 245 * S)
    g = sprite("gato", "cierre" if seg["quien"] != "gato" else "senala", 380 * S)
    b = sprite("bastet", "senala" if seg["quien"] == "bastet" else "eureka", 370 * S)
    bob = lambda q: -abs(math.sin(2 * math.pi * 2 * t)) * 10 * S if seg["quien"] == q else 0
    fr.alpha_composite(g, (int(10 * S), int(H - g.height + bob("gato"))))
    fr.alpha_composite(b, (int(W - b.width - 10 * S), int(H - b.height + bob("bastet"))))
    return fr


ESCENAS = {"duelo": escena_duelo, "img": escena_img, "grafica": escena_grafica, "round": escena_round,
           "carrera": escena_carrera, "titulo": escena_titulo, "podio": escena_podio, "endscreen": escena_endscreen}

# ─────────────────────────── render por segmento ───────────────────────────

def ronda_txt(ronda):
    m = re.match(r"V(\d)", ronda)
    return f"VUELTA {m.group(1)}/{TOTAL_VUELTAS}" if m else {"HOOK": "GP DE LA CUMBIA", "FINAL": "FOTO-FINISH"}.get(ronda, "")


def render_segmento(job):
    seg, dur, ctx = job["seg"], job["dur"], job["ctx"]
    out = WORK / f"v{seg['n']:03d}.mp4"
    if out.exists() and out.stat().st_size > 5000 and job.get("cache_key") == (out.with_suffix(".key").read_text() if out.with_suffix(".key").exists() else None):
        return str(out)
    v = seg["visual"]
    sin_hud = v["t"] in ("round", "carrera", "titulo", "podio", "endscreen") or job.get("sin_hud")
    hud_im = None if sin_hud else hud(ctx["orden"], ronda_txt(seg["ronda"]))
    disclaimer = None
    if seg["ronda"].startswith("R4") and v["t"] in ("duelo", "img", "hero"):
        disclaimer = texto_pixel("Informativo · no reemplaza consejo médico", 24 * S, (230, 220, 200), NEGRO, cual="bold", grosor=1)
    nfr = max(1, int(round(dur * FPS)))
    if v["t"] == "hero":
        clip = HERO / f"{v['clip']}.mp4"
        if clip.exists():
            off = v.get("offset", 0.0)
            # ping-pong (va y vuelve) para que nunca "reinicie" si el segmento es más largo que el clip
            pp = WORK / f"pp_{v['clip']}.mp4"
            if not pp.exists():
                run([FF, "-y", "-loglevel", "error", "-i", str(clip), "-filter_complex", "[0:v]fps=30,scale=1920:1080,setsar=1[a];[a]split[x][y];[y]reverse[r];[x][r]concat=n=2:v=1:a=0[v]", "-map", "[v]", "-an", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(pp)])
            capas = [hud_im] if hud_im else []
            if disclaimer is not None:
                c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); c.alpha_composite(disclaimer, (int(W - disclaimer.width - (270 if os.getenv("MVC_SHORT") else 30) * S), int(232 * S))); capas.append(c)
            filtro = f"[0:v]scale={W}:{H},setsar=1,fps={FPS}"
            if seg["ronda"].startswith("R7"):
                filtro += ",eq=saturation=0.75"
            filtro += "[b]"
            cmd = [FF, "-y", "-loglevel", "error", "-stream_loop", "-1", "-ss", f"{off:.2f}", "-i", str(pp)]
            last = "[b]"
            ovs = []
            dato = None
            _LADO_FUENTE["v"] = "der" if seg["quien"] == "gato" else "izq"
            if v["clip"] in DATO_IMG:
                # dato fijo (no animado) para hero
                dato = dato_overlay(v["clip"], 2.0)
            for i, c in enumerate([x for x in capas + [dato] if x is not None]):
                pth = WORK / f"ov_{seg['n']:03d}_{i}.png"
                c.save(pth)
                cmd += ["-i", str(pth)]
                ovs.append(f"{last}[{i+1}:v]overlay=0:0[o{i}]")
                last = f"[o{i}]"
            fc = filtro + (";" + ";".join(ovs) if ovs else "")
            cmd += ["-filter_complex", fc, "-map", last, "-frames:v", str(nfr), "-an", "-c:v", "libx264",
                    "-preset", "veryfast" if DRAFT else "medium", "-crf", "20", "-pix_fmt", "yuv420p", str(out)]
            run(cmd)
            out.with_suffix(".key").write_text(job.get("cache_key") or "")
            return str(out)
        v = {"t": "duelo"}          # sin clip → duelo
        seg = dict(seg, visual=v)
    fn = ESCENAS[v["t"]]
    _LADO_FUENTE["v"] = "der" if seg["quien"] == "gato" else "izq"
    proc = subprocess.Popen([FF, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-preset", "veryfast" if DRAFT else "medium",
                             "-crf", "20", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    for f in range(nfr):
        t = f / FPS
        fr = fn(seg, t, dur, ctx)
        if seg.get("sfx") == "punch" and t < 0.25 and v["t"] != "round":
            fr = fr.transform(fr.size, Image.AFFINE, (1, 0, math.sin(t * 95) * 14 * S * (1 - t / 0.25), 0, 1, 0))
        if hud_im is not None:
            fr.alpha_composite(hud_im)
        if disclaimer is not None:
            fr.alpha_composite(disclaimer, (int(W - disclaimer.width - (270 if os.getenv("MVC_SHORT") else 30) * S), int(232 * S)))
        if f < 3 and v["t"] in ("round", "titulo"):
            pass
        proc.stdin.write(fr.convert("RGB").tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError(f"ffmpeg falló seg {seg['n']}")
    out.with_suffix(".key").write_text(job.get("cache_key") or "")
    return str(out)

# ─────────────────────────── audio ───────────────────────────

SR = 48000

def cargar_audio(p) -> np.ndarray:
    r = subprocess.run([FF, "-v", "error", "-i", str(p), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True)
    return np.frombuffer(r.stdout, dtype=np.float32).reshape(-1, 2).copy()


def guardar_wav(x, p):
    x = np.clip(x, -1, 1)
    with wave.open(str(p), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())


def sfx(nombre) -> np.ndarray:
    """SFX sintetizados (8-bit) → licencia propia, cero Content ID. 'crowd' = despensa ElevenLabs del canal."""
    t = lambda d: np.arange(int(SR * d)) / SR
    if nombre == "bell":
        tt = t(2.2); env = np.exp(-tt * 2.2)
        y = sum(a * np.sin(2 * np.pi * f * tt) for f, a in ((880, .5), (1320, .25), (2093, .18), (2637, .1))) * env
        y += 0.3 * np.sign(np.sin(2 * np.pi * 440 * tt)) * np.exp(-tt * 9)
    elif nombre == "bell_suave":
        tt = t(2.5); y = 0.5 * np.sin(2 * np.pi * 660 * tt) * np.exp(-tt * 1.6) + .2 * np.sin(2 * np.pi * 990 * tt) * np.exp(-tt * 2)
    elif nombre == "punch":
        tt = t(0.35); rng = np.random.default_rng(3)
        y = rng.uniform(-1, 1, len(tt)) * np.exp(-tt * 28) * .8 + np.sin(2 * np.pi * (120 - 160 * tt) * tt) * np.exp(-tt * 12)
    elif nombre == "ko":
        tt = t(0.9); f = 880 * np.exp(-tt * 2.5)
        y = 0.45 * np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-tt * 2.2)
        y[: int(SR * .05)] *= np.linspace(0, 1, int(SR * .05))
    elif nombre == "coins":
        y = np.zeros(int(SR * .5));
        for k, (f0, st) in enumerate(((988, 0), (1319, .08))):
            tt = t(.35); s = 0.35 * np.sign(np.sin(2 * np.pi * f0 * tt)) * np.exp(-tt * 9)
            i0 = int(SR * st); y[i0:i0 + len(s)] += s[: len(y) - i0]
    elif nombre == "motor":
        tt = t(1.6)
        f = 70 + 160 * (tt / 1.6) ** 0.7                     # motor que acelera (diente de sierra 8-bit)
        ph = np.cumsum(f) / SR
        y = 0.55 * (2 * (ph % 1) - 1) + 0.25 * np.sign(np.sin(2 * np.pi * ph * 2))
        y *= np.minimum(1, tt / 0.08) * np.exp(-np.maximum(0, tt - 1.1) * 5)
    elif nombre == "crowd":
        c = cargar_audio(REPO / "assets" / "sfx" / "crowd_cheering.mp3")[: SR * 4]
        c[-SR:] *= np.linspace(1, 0, SR)[:, None]
        return c * 0.6
    else:
        return np.zeros((1, 2), np.float32)
    y = y / (np.abs(y).max() + 1e-9) * 0.7
    return np.stack([y, y], 1).astype(np.float32)


def musica_lyria(nombre, prompt):
    out = BASE / "assets" / "musica" / f"{nombre}.wav"
    if out.exists():
        return out
    from gen_img import _log
    import base64, requests
    from modules.gcp_client import vertex_headers, vertex_url
    for intento in range(3):
        r = requests.post(vertex_url("lyria-002", "predict"), json={"instances": [{"prompt": prompt, "negative_prompt": "vocals, singing, voice"}], "parameters": {"sample_count": 1}},
                          headers=vertex_headers(), timeout=180)
        if r.ok and r.json().get("predictions"):
            out.write_bytes(base64.b64decode(r.json()["predictions"][0]["bytesBase64Encoded"]))
            _log("costos.jsonl", {"t": time.strftime("%H:%M:%S"), "api": "vertex_lyria", "usd": 0.06, "ctx": out.name})
            _log("prompts/musica.jsonl", {"archivo": out.name, "modelo": "lyria-002", "prompt": prompt})
            return out
        time.sleep(10)
    raise RuntimeError(f"Lyria falló {nombre}: {r.status_code} {r.text[:200]}")


MUSICA = {
    "carrera": "upbeat instrumental cumbia played as 16-bit retro racing video game music, chiptune square-wave accordion-like lead melody, guacharaca scraper rhythm, tambora drum groove, bright and fast, catchy, instrumental loop",
    "carrera2": "playful bouncy instrumental cumbia groove in 8-bit chiptune style, retro arcade racing game, cheerful accordion-like square lead, scraper and conga rhythm, mid-fast tempo, instrumental loop",
    "selva": "psychedelic instrumental Peruvian chicha cumbia style as 16-bit retro game music, wah-wah electric guitar lead imitated with chiptune, scraper rhythm, groovy, instrumental loop",
    "menu": "calm retro 16-bit chiptune race select screen music with a gentle cumbia rhythm, light, groovy, mid tempo, instrumental loop",
    "final": "triumphant retro 16-bit victory fanfare with a cumbia rhythm, celebratory podium music, uplifting, arcade ending theme, instrumental",
}
MUSICA_POR_RONDA = {"HOOK": "carrera", "V1": "carrera2", "V2": "carrera", "V3": "carrera2", "V4": "selva",
                    "V5": "carrera2", "V6": "carrera", "V7": "carrera2", "FINAL": "final"}


def cama_musical(bloques, total):
    """bloques = [(inicio, fin, nombre)] → pista estéreo con crossfades de 1,2 s."""
    cama = np.zeros((int(total * SR) + SR, 2), np.float32)
    cache = {}
    xf = int(1.2 * SR)
    for ini, fin, nom in bloques:
        if nom not in cache:
            a = cargar_audio(musica_lyria(nom, MUSICA[nom]))
            cache[nom] = a / (np.abs(a).max() + 1e-9) * 0.9
        a = cache[nom]
        n = int((fin - ini) * SR) + xf
        reps = int(np.ceil(n / len(a))) + 1
        pista = np.concatenate([a] * reps)[:n]
        env = np.ones(n, np.float32)
        env[:xf] = np.linspace(0, 1, xf); env[-xf:] = np.linspace(1, 0, xf)
        i0 = int(ini * SR)
        cama[i0:i0 + n] += (pista * env[:, None])[: len(cama) - i0]
    return cama[: int(total * SR)]

# ─────────────────────────── subtítulos ───────────────────────────

def limpiar(t):
    return re.sub(r"\s+", " ", re.sub(r"\[[^\]]+\]", "", t)).strip()


def palabras_segmentos(segs, inicios, audios):
    """Tiempos por palabra usando whisper POR SEGMENTO, alineado al texto exacto del guion."""
    cache = WORK / "palabras.json"
    if cache.exists():
        return json.loads(cache.read_text(encoding="utf-8"))
    from faster_whisper import WhisperModel
    m = WhisperModel("small", device="cpu", compute_type="int8")
    out = []
    for s, t0, a in zip(segs, inicios, audios):
        txt = limpiar(s["texto"])
        ws = txt.split()
        res, _ = m.transcribe(str(a), language="es", word_timestamps=True)
        wt = [w for r in res for w in (r.words or [])]
        d = dur_de(a)
        if wt:
            a0, a1 = wt[0].start, wt[-1].end
        else:
            a0, a1 = 0.05, d - 0.05
        # repartir las palabras del GUION en la ventana hablada, proporcional a la longitud (alineado con whisper si coincide el conteo)
        if len(wt) == len(ws):
            tiempos = [(w.start, w.end) for w in wt]
        else:
            L = [len(w) + 2 for w in ws]; tot = sum(L); acc = a0; tiempos = []
            for l in L:
                dd = (a1 - a0) * l / tot; tiempos.append((acc, acc + dd)); acc += dd
        for w, (st, en) in zip(ws, tiempos):
            out.append({"w": w, "i": round(t0 + st, 3), "f": round(t0 + en, 3), "n": s["n"], "q": s["quien"]})
    cache.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    return out


def _ts(x, srt=True):
    h, r = divmod(x, 3600); m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)) % 1000:03d}" if srt else f"{int(h)}:{int(m):02d}:{s:05.2f}"


def escribir_srt(pal, p):
    bloques, cur = [], []
    for w in pal:
        if cur and (w["n"] != cur[-1]["n"] or len(" ".join(x["w"] for x in cur + [w])) > 42 or cur[-1]["w"][-1] in ".?!"):
            bloques.append(cur); cur = []
        cur.append(w)
    if cur:
        bloques.append(cur)
    lines = []
    for i, b in enumerate(bloques, 1):
        lines += [str(i), f"{_ts(b[0]['i'])} --> {_ts(b[-1]['f'] + 0.15)}", " ".join(x["w"] for x in b), ""]
    p.write_text("\n".join(lines), encoding="utf-8")


def escribir_ass(pal, p):
    """Karaoke: bloques de hasta 5 palabras; palabra activa en DORADO; color de borde según quién habla."""
    res_w, res_h = W, H
    tam = int(60 * S)
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {res_w}
PlayResY: {res_h}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: gato,Arial Black,{tam},&H00F0F5FA,&H00F0F5FA,&H00203C5C,&H64000000,1,0,0,0,100,100,0,0,1,{max(2,int(5*S))},{max(1,int(2*S))},2,{int(440*S)},{int(440*S)},{int(58*S)},1
Style: bastet,Arial Black,{tam},&H00F0F5FA,&H00F0F5FA,&H00244A2A,&H64000000,1,0,0,0,100,100,0,0,1,{max(2,int(5*S))},{max(1,int(2*S))},2,{int(440*S)},{int(440*S)},{int(58*S)},1
Style: locutor,Arial Black,{int(tam*1.05)},&H006AC5F2,&H006AC5F2,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,{max(2,int(5*S))},{max(1,int(2*S))},2,{int(440*S)},{int(440*S)},{int(58*S)},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    i = 0
    while i < len(pal):
        blk = [pal[i]]
        while i + len(blk) < len(pal) and len(blk) < 5 and pal[i + len(blk)]["n"] == blk[0]["n"] and blk[-1]["w"][-1] not in ".?!":
            blk.append(pal[i + len(blk)])
        for j, w in enumerate(blk):
            st = w["i"]; en = blk[j + 1]["i"] if j + 1 < len(blk) else w["f"] + 0.12
            if i + len(blk) < len(pal):
                en = min(en, pal[i + len(blk)]["i"] - 0.01)   # nunca dos bloques a la vez
            partes = []
            for k, x in enumerate(blk):
                tx = x["w"].replace("{", "").replace("}", "")
                partes.append("{\\c&H006AC5F2&}" + tx + "{\\c&H00F0F5FA&}" if k == j and blk[0]["q"] != "locutor" else tx)
            ev.append(f"Dialogue: 0,{_ts(st, False)},{_ts(en, False)},{blk[0]['q']},,0,0,0,,{' '.join(partes)}")
        i += len(blk)
    p.write_text(head + "\n".join(ev) + "\n", encoding="utf-8-sig")

# ─────────────────────────── principal ───────────────────────────

PAD = {"round": 0.9, "carrera": 1.4, "titulo": 2.4, "podio": 0.8, "hero": 0.35}


def main():
    t_ini = time.time()
    OUT.mkdir(parents=True, exist_ok=True); WORK.mkdir(parents=True, exist_ok=True)
    from voz import ruta as ruta_voz, texto_tts
    data = json.loads((BASE / "guion.json").read_text(encoding="utf-8"))
    segs = data["segmentos"]
    mapa("mapa_magdalena")
    audios = [ruta_voz(s) for s in segs]
    falt = [a for a in audios if not a.exists()]
    if falt:
        sys.exit(f"faltan audios: {falt[:3]} → corre voz.py")
    durs, inicios = [], []
    t = 0.0
    for s, a in zip(segs, audios):
        d = dur_de(a) + PAD.get(s["visual"]["t"], 0.22) + float(s["visual"].get("cola", 0))
        # respiro extra en el round serio
        if s["ronda"].startswith("R7"):
            d += 0.25
        inicios.append(t); durs.append(d); t += d
    total = t
    print(f"duración total: {total/60:.2f} min ({len(segs)} segmentos)")

    # contexto por segmento (poses vigentes, marcador, etc.)
    jobs = []
    pose = {"gato": "explica", "bastet": "pregunta"}
    orden = ["CO"]
    t_end = None
    for s, d, t0 in zip(segs, durs, inicios):
        if s["quien"] in pose and s["pose"]:
            pose[s["quien"]] = s["pose"]
        prev = orden
        if s["visual"]["t"] == "carrera":
            orden = s["visual"]["orden"]
        if s["visual"]["t"] == "endscreen" and t_end is None:
            t_end = 0.0
        ctx = {"pose_g": pose["gato"], "pose_b": pose["bastet"], "orden": orden if s["visual"]["t"] != "carrera" else prev,
               "orden_prev": prev, "n": s["n"], "t_end": (t0 - [x for x, y in zip(inicios, segs) if y["visual"]["t"] == "endscreen"][0]) if s["visual"]["t"] == "endscreen" else 0}
        key = json.dumps([s["visual"], s["quien"], s["pose"], round(d, 3), ctx["pose_g"], ctx["pose_b"], ctx["orden"], ctx["orden_prev"], W, s.get("sfx")], ensure_ascii=False)
        jobs.append({"seg": s, "dur": d, "ctx": ctx, "cache_key": key})

    with ProcessPoolExecutor(int(os.getenv("MVC_PROCS", "6"))) as ex:
        clips = list(ex.map(render_segmento, jobs))
    print(f"clips listos ({(time.time()-t_ini)/60:.1f} min)")

    # concat video
    lst = WORK / "concat.txt"
    lst.write_text("".join(f"file '{Path(c).as_posix()}'\n" for c in clips), encoding="utf-8")
    video = WORK / "video_mudo.mp4"
    run([FF, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(video)])

    # pista de voz con timeline exacto + SFX
    voz = np.zeros((int(total * SR) + SR, 2), np.float32)
    efx = np.zeros_like(voz)
    for s, a, t0 in zip(segs, audios, inicios):
        x = cargar_audio(a)
        i0 = int((t0 + (0.12 if s["visual"]["t"] in ("round", "carrera") else (1.6 if s["visual"]["t"] == "titulo" else 0.04))) * SR)
        voz[i0:i0 + len(x)] += x[: len(voz) - i0]
        if s.get("sfx"):
            e = sfx(s["sfx"]) * (0.55 if s["sfx"] in ("bell", "bell_suave", "crowd") else (0.35 if s["sfx"] == "motor" else 0.45))
            j0 = int(t0 * SR)
            efx[j0:j0 + len(e)] += e[: len(efx) - j0]
    voz = voz[: int(total * SR)]; efx = efx[: int(total * SR)]
    guardar_wav(voz, WORK / "voz.wav"); guardar_wav(efx, WORK / "sfx.wav")

    # música por bloques de ronda
    bloques = []
    for s, t0, d in zip(segs, inicios, durs):
        clave = s["ronda"].split()[0]
        nom = MUSICA_POR_RONDA.get(clave, "pelea")
        if s["visual"]["t"] == "endscreen":
            nom = "menu"
        if bloques and bloques[-1][2] == nom:
            bloques[-1] = (bloques[-1][0], t0 + d, nom)
        else:
            bloques.append((t0, t0 + d, nom))
    guardar_wav(cama_musical(bloques, total), WORK / "musica.wav")

    # mezcla: música con ducking (sidechain con la voz) + sfx + voz → loudnorm −14 LUFS (2 pasadas)
    mezcla = WORK / "mezcla.wav"
    fc = ("[0:a]asplit=2[vx][sc];[2:a]volume=0.30[mu];[mu][sc]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=350[duck];"
          "[vx][1:a][duck]amix=inputs=3:normalize=0:duration=first[m]")
    run([FF, "-y", "-loglevel", "error", "-i", str(WORK / "voz.wav"), "-i", str(WORK / "sfx.wav"), "-i", str(WORK / "musica.wav"),
         "-filter_complex", fc, "-map", "[m]", "-ar", str(SR), str(mezcla)])
    r = run([FF, "-hide_banner", "-i", str(mezcla), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"])
    js = json.loads(r.stderr[r.stderr.rfind("{"): r.stderr.rfind("}") + 1])
    audio_final = WORK / "audio_final.wav"
    run([FF, "-y", "-loglevel", "error", "-i", str(mezcla), "-af",
         f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true",
         "-ar", str(SR), str(audio_final)])

    # subtítulos
    pal = palabras_segmentos(segs, inicios, audios)
    srt = OUT / "cumbia.es.srt"; ass = WORK / "subs.ass"
    escribir_srt(pal, srt); escribir_ass(pal, ass)

    final = OUT / ("cumbia_DRAFT.mp4" if DRAFT else "cumbia_FINAL.mp4")
    ass_ff = str(ass).replace("\\", "/").replace(":", "\\:")
    run([FF, "-y", "-loglevel", "error", "-i", str(video), "-i", str(audio_final), "-vf", f"ass='{ass_ff}'",
         "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast" if DRAFT else "slow", "-crf", "23" if DRAFT else "18",
         "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", str(final)])

    # capítulos reales + timeline para shorts
    caps, vistos = [], set()
    nombres = {"HOOK": "La largada", "V1": "Vuelta 1: La salida (Colombia)", "V2": "Vuelta 2: Del río al salón",
               "V3": "Vuelta 3: Argentina entra por una boda", "V4": "Vuelta 4: Perú le cambia el motor",
               "V5": "Vuelta 5: Chile y la fiesta", "V6": "Vuelta 6: México toma la punta",
               "V7": "Vuelta 7: Argentina y el corazón", "FINAL": "Foto-finish: ¿quién ganó?"}
    for s, t0 in zip(segs, inicios):
        k = s["ronda"].split()[0]
        if k not in vistos:
            vistos.add(k); caps.append({"t": round(t0, 2), "titulo": nombres[k], "ts": f"{int(t0//60)}:{int(t0%60):02d}"})
    caps[0]["t"] = 0; caps[0]["ts"] = "0:00"
    (OUT / "timeline.json").write_text(json.dumps({"total": total, "capitulos": caps,
        "segmentos": [{"n": s["n"], "i": round(t0, 3), "d": round(d, 3), "ronda": s["ronda"], "quien": s["quien"]} for s, t0, d in zip(segs, inicios, durs)]},
        ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n".join(f"{c['ts']} {c['titulo']}" for c in caps))
    print(f"LISTO: {final}  ({dur_de(final)/60:.2f} min) en {(time.time()-t_ini)/60:.1f} min")


if __name__ == "__main__":
    main()

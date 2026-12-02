# -*- coding: utf-8 -*-
"""
build_video.py — Render del largo "MATE VS CAFÉ" (formato DEBATE / PELEA POR ROUNDS).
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
    """Fuente abreviada en la esquina inferior CONTRARIA a la del personaje que habla."""
    f = texto_pixel(txt, px * S, (215, 205, 185), NEGRO, cual="bold", grosor=1)
    m = (270 if os.getenv("MVC_SHORT") else 30) * S     # en shorts se recorta 240 px por lado
    fr.alpha_composite(f, (int(W - m - f.width), int(30 * S)))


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

def badge(era):
    """Sello de la época del viaje (arriba a la izquierda)."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if not era:
        return im
    t = texto_pixel(era, 30 * S, ORO, NEGRO, grosor=1)
    d = ImageDraw.Draw(im)
    x, y = 28 * S, 24 * S
    hh = t.height + 18 * S
    d.rectangle([x, y, x + t.width + 40 * S, y + hh], fill=(12, 16, 32, 200), outline=ORO + (230,), width=max(1, int(3 * S)))
    d.ellipse([x + 10 * S, y + hh / 2 - 6 * S, x + 22 * S, y + hh / 2 + 6 * S], fill=ORO + (255,))
    im.alpha_composite(t, (int(x + 30 * S), int(y + 9 * S)))
    return im


def hud(cafe, mate, ronda_txt, serio=False):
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
    return (168, 120, 48), ORO


def _color_label_mate(lbl):
    l = lbl.lower()
    if any(k in l for k in ("yerba", "mate", "uruguay", "argentina", "ronda")) and "café" not in l:
        return MATE, MATE_L
    if any(k in l for k in ("café", "cafe", "taza", "brasil", "vietnam", "colombia", "finlandia", "bogotá", "cdmx", "buenos aires", "récord", "oct", "fincas", "familias", "personas", "estimación")):
        return CAFE, CAFE_L
    return (150, 130, 60), ORO


def grafica_frame(spec, t, dur, bg):
    fr = bg.copy()
    d = ImageDraw.Draw(fr)
    capa(fr, (10, 8, 6, 165)); d = ImageDraw.Draw(fr)
    p = ease_out(t / 1.3)
    tit = texto_pixel(spec["titulo"].upper(), 54 * S, ORO, NEGRO)
    lim = 0.68 if os.getenv("MVC_SHORT") else 0.9      # en shorts se recorta 240 px por lado
    if tit.width > W * lim:
        tit = escalar(tit, tit.height * W * lim / tit.width)
    pegar_centrado(fr, tit, W / 2, 205 * S)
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
        x_lbl, x0, x1 = (270 * S, 800 * S, 1430 * S) if os.getenv("MVC_SHORT") else (60 * S, 720 * S, 1400 * S)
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
        f = texto_pixel("Fuente: " + spec["fuente"], 24 * S, (225, 215, 195), NEGRO, cual="bold", grosor=1)
        pegar_centrado(fr, f, W / 2, 205 * S + tit.height / 2 + 12 * S + f.height / 2)
    return fr


# ─────────────────────────── mapas pixel ───────────────────────────

def mapa(nombre):
    out = IMG / f"{nombre}.png"
    if out.exists():
        return
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MP, FancyArrowPatch
    feats = json.loads((REPO / "assets" / "geo" / "world_110m.geojson").read_text(encoding="utf-8"))["features"]
    def anillos(g):
        cs = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for pol in cs:
            yield pol[0]
    resaltar = {"mapa_yerba": {"Argentina": "#5da84a", "Brazil": "#3f8a3a", "Paraguay": "#7cc35e", "Uruguay": "#c9e8a0"},
                "mapa_siria": {"Argentina": "#5da84a", "Syria": "#f2c56a", "Chile": "#a7d98a"}}[nombre]
    w, h = 480, 270                   # baja resolución → se escala NEAREST (pixel art)
    fig = plt.figure(figsize=(w / 100, h / 100), dpi=100)
    fig.patch.set_facecolor("#141a24")
    ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off"); ax.set_facecolor("#141a24")
    for ft in feats:
        n = ft["properties"].get("NAME")
        for ring in anillos(ft["geometry"]):
            ax.add_patch(MP(ring, closed=True, facecolor=resaltar.get(n, "#3a3a44"), edgecolor="#141a24", linewidth=0.4))
    if nombre == "mapa_yerba":
        ax.set_xlim(-95, -15); ax.set_ylim(-58, -13)
    else:
        ax.set_xlim(-110, 75); ax.set_ylim(-60, 50)
        ax.add_patch(FancyArrowPatch((-62, -33), (38, 35), connectionstyle="arc3,rad=-0.35", arrowstyle="-|>", mutation_scale=12, color="#f2c56a", lw=2))
    fig.savefig(out.with_suffix(".tmp.png"), facecolor="#141a24", dpi=100)
    plt.close(fig)
    im = Image.open(out.with_suffix(".tmp.png")).convert("RGB").resize((1920, 1080), Image.NEAREST)
    d = ImageDraw.Draw(im)
    def etiqueta(txt, x, y, col=BLANCO):
        t = texto_pixel(txt, 46, col, NEGRO)
        im.paste(t, (int(x - t.width / 2), int(y - t.height / 2)), t)
    if nombre == "mapa_yerba":
        etiqueta("ARGENTINA · 1º", 760, 640)
        etiqueta("BRASIL", 1450, 300)
        etiqueta("PARAGUAY", 860, 330, (230, 255, 200))
        etiqueta("URUGUAY: EL QUE MÁS TOMA", 1330, 690, (230, 255, 200))
        etiqueta("Fuente: Statista · Tridge · INYM", 1500, 1030, (210, 200, 180))
    else:
        etiqueta("ARGENTINA", 420, 900)
        etiqueta("SIRIA: +60% DE LO EXPORTADO", 1380, 250, ORO)
        etiqueta("CHILE · 2º (~13%)", 300, 760, (220, 255, 200))
        etiqueta("Fuente: INDEC 2025 · BCR", 1560, 1030, (210, 200, 180))
    im.save(out)
    out.with_suffix(".tmp.png").unlink()


# ─────────────────────────── datos en pantalla para ilustraciones ───────────────────────────

DATO_IMG = {
    "hero_08_velitas_barrio": ("7 DE DICIEMBRE · 7 P. M.", "Bogotá.gov.co · Wikipedia"),
    "hero_01_roma_1854": ("ROMA · 7 DE DICIEMBRE DE 1854", "El Colombiano · Semana"),
    "v1_inmaculada_pintura": ("INMACULADA CONCEPCIÓN ≠ NAVIDAD", "Wikipedia"),
    "hero_02_papa_bula": ("8 DIC 1854 · BULA INEFFABILIS DEUS", "ACI Prensa · Wikipedia"),
    "v2_duns_escoto": ("DUNS ESCOTO · PARÍS, ~1300", "Scripta Theologica"),
    "v2_frailes_debate": ("FRANCISCANOS vs DOMINICOS", "Dialnet"),
    "hero_03_sevilla_1613": ("SEVILLA · 1613", "Laboratorio de Arte (U. Sevilla)"),
    "v2_sevilla_coplas": ("1617 · PAULO V PROHÍBE PREDICAR EN CONTRA", "Dialnet"),
    "v2_juramento_universidad": ("VALENCIA 1530 · SALAMANCA 1618", "Cuadernos de Arte U. Granada"),
    "v2_carlos_iii": ("1760 · PATRONA DE ESPAÑA", "Dialnet"),
    "hero_04_velas_sebo": ("VELA DE SEBO: BARATA, HUMO Y OLOR", "History of candle making"),
    "v3_cera_altar": ("CERA DE ABEJA: LIMPIA Y CARA", "History of candle making"),
    "v3_vela_ventana": ("PARAFINA (1830): VELAS PARA TODOS", "History of candle making · Academia-Lab"),
    "hero_13_faraday": ("FARADAY · CHARLAS DE NAVIDAD", "Royal Society of Chemistry"),
    "v3_llama_ciencia": ("ARDE EL VAPOR DE LA CERA", "Faraday, 1861"),
    "v3_bogota_colonial": ("SANTA FE COLONIAL · LÁMPARAS DE SEBO", "Museo de Bogotá"),
    "v3_bogota_arco": ("7 DE DICIEMBRE DE 1889 · 1ª PRUEBA", "Amelica · Las2orillas"),
    "v4_columna_roma": ("ROMA · COLUMNA DE 1857", "Turismo Roma"),
    "hero_14_bomberos_roma": ("220 BOMBEROS LA LEVANTARON", "Turismo Roma · Vatican News"),
    "hero_05_griteria": ("NICARAGUA · LA GRITERÍA", "La Prensa"),
    "v4_griteria_altar": ("¿QUIÉN CAUSA TANTA ALEGRÍA?", "La Prensa"),
    "v4_leon_iglesia": ("LEÓN · 1857", "La Prensa · Tico Times"),
    "hero_06_quema_diablo": ("GUATEMALA · 6 P. M.", "Prensa Libre"),
    "v4_diablo_figura": ("PATRIMONIO DE GUATEMALA", "La Hora · AGN"),
    "v4_panama_madres": ("PANAMÁ · DÍA DE LAS MADRES (1930)", "Telemetro"),
    "v4_caacupe": ("CAACUPÉ · ~1 MILLÓN DE PERSONAS", "La Nación (PY)"),
    "hero_07_lyon": ("LYON · FÊTE DES LUMIÈRES", "Visiter Lyon"),
    "v4_lyon_ventanas": ("8 DE DICIEMBRE DE 1852", "Hérodote"),
    "v5_colores_velas": ("COLORES: CREENCIA POPULAR", "—"),
    "hero_09_quimbaya": ("QUIMBAYA · DESDE 1982", "Radio Nacional"),
    "v5_quimbaya_taller": ("+280 CUADRAS CON FAROLES", "Radio Nacional"),
    "v5_quimbaya_calle": ("PATRIMONIO DEL QUINDÍO (2009)", "Gobernación del Quindío"),
    "v5_villa_de_leyva": ("VILLA DE LEYVA · FESTIVAL DE LUCES", "Colombia.travel"),
    "hero_10_alumbrados": ("MEDELLÍN · 8 MILLONES DE LED", "Alcaldía de Medellín"),
    "v6_natilla_bunuelos": ("RESTAURANTES: 4–6% DE DICIEMBRE", "La República"),
    "v7_alborada_cielo": ("ALBORADA · 1 DE DICIEMBRE", "Las2orillas · Semana"),
    "v7_ciudad_noche": ("NACIÓ EN 2003", "Colombia Reports · Semana"),
    "v7_ley_polvora": ("LEY 670 DE 2001", "Función Pública"),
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
    if fuente and fuente != "—":
        f = texto_pixel("Fuente: " + fuente, 24 * S, (225, 215, 195), NEGRO, cual="bold", grosor=1)
        fy = by + tt.height + 30 * S + 6 * S
        d.rectangle([W / 2 - f.width / 2 - 10 * S, fy, W / 2 + f.width / 2 + 10 * S, fy + f.height + 8 * S], fill=(10, 8, 6, int(170 * p)))
        f.putalpha(f.getchannel("A").point(lambda a: int(a * p)))
        im.alpha_composite(f, (int(W / 2 - f.width / 2), int(fy + 4 * S)))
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


def escena_duelo(seg, t, dur, ctx):
    bg = fondo("arena_duelo_serio" if seg["visual"].get("serio") or seg["ronda"].startswith("R7") else "arena_duelo", 1.10)
    p = t / max(dur, 0.01)
    fr = ken_burns(bg, 0.5 + 0.5 * p if ctx["n"] % 2 else 0.5 - 0.5 * p, "zoom_in")
    personajes(fr, t, seg["quien"], ctx["pose_g"], ctx["pose_b"], impacto=seg.get("sfx") == "punch",
               serio=seg["ronda"].startswith("R7"))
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
        if seg["quien"] == "gato":
            x = -sp.width + (sp.width + 30 * S) * pin
        else:
            x = W - (sp.width + 30 * S) * pin
        fr.alpha_composite(sp, (int(x), int(H - sp.height + 18 * S + dy)))
    ov = dato_overlay(nombre, t)
    if ov:
        fr.alpha_composite(ov)
    return fr


def escena_grafica(seg, t, dur, ctx):
    bg = ken_burns(fondo("set_bastet", 1.10), 0.5, "zoom_in")
    bg = bg.filter(ImageFilter.GaussianBlur(10 * S))
    fr = grafica_frame(seg["visual"]["spec"], t, dur, bg)
    if seg["quien"] in ("gato", "bastet"):
        sp = sprite(seg["quien"], seg["pose"], 300 * S)
        pin = ease_out(t / 0.3)
        x = (-sp.width + (sp.width + 10 * S) * pin) if seg["quien"] == "gato" else (W - (sp.width + 10 * S) * pin)
        fr.alpha_composite(sp, (int(x), int(H - sp.height + 10 * S - abs(math.sin(2 * math.pi * 2 * t)) * 6 * S)))
    return fr


def escena_round(seg, t, dur, ctx):
    v = seg["visual"]
    fr = Image.new("RGBA", (W, H), (14, 10, 8, 255))
    d = ImageDraw.Draw(fr)
    # líneas de velocidad diagonales en café/verde
    off = (t * 900 * S) % (120 * S)
    serio = v["n"] == 7
    for i in range(-4, 30):
        x = i * 120 * S - off
        col = ((90, 56, 30) if i % 2 else (40, 86, 36)) if not serio else ((50, 46, 44) if i % 2 else (36, 40, 38))
        d.polygon([(x, 0), (x + 60 * S, 0), (x + 60 * S - 400 * S, H), (x - 400 * S, H)], fill=col)
    d.rectangle([0, H * 0.30, W, H * 0.70], fill=(8, 6, 5, 235))
    k = back_out(t / 0.35) if t < 0.35 else 1.0
    z = 2.6 - 1.6 * k if t < 0.35 else 1.0
    big = texto_pixel(f"ROUND {v['n']}", 190 * S * z, ORO if not serio else (200, 190, 175), NEGRO, grosor=3)
    sx = math.sin(t * 80) * 14 * S * max(0, 1 - (t - 0.3) / 0.25) if t > 0.3 else 0
    pegar_centrado(fr, big, W / 2 + sx, H * 0.45)
    if t > 0.45:
        sub = texto_pixel(v["nombre"], 70 * S, BLANCO, NEGRO)
        a = ease_out((t - 0.45) / 0.3)
        sub.putalpha(sub.getchannel("A").point(lambda x: int(x * a)))
        pegar_centrado(fr, sub, W / 2, H * 0.62)
    # personajes asomados en las esquinas
    g = ImageEnhance.Brightness(sprite("gato", "senala", 520 * S)).enhance(0.8)
    b = ImageEnhance.Brightness(sprite("bastet", "senala", 500 * S)).enhance(0.8)
    fr.alpha_composite(g, (int(-60 * S), int(H - g.height + 40 * S)))
    fr.alpha_composite(b, (int(W - b.width + 60 * S), int(H - b.height + 40 * S)))
    if 0.30 < t < 0.40:   # flash del golpe
        fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(200 * (1 - (t - 0.3) / 0.1)))))
    return fr


def escena_marcador(seg, t, dur, ctx):
    v = seg["visual"]
    fr = ken_burns(fondo("arena_duelo_serio" if "SIN PUNTOS" in v["msg"] else "arena_duelo", 1.10), 0.5, "zoom_in").filter(ImageFilter.GaussianBlur(8 * S))
    capa(fr, (0, 0, 0, 120)); d = ImageDraw.Draw(fr)
    prev = ctx["score_prev"]
    for lado, cx, col, n in (("cafe", W * 0.27, CAFE, v["cafe"]), ("mate", W * 0.73, MATE, v["mate"])):
        sube = n > prev[0 if lado == "cafe" else 1]
        d.rectangle([cx - 330 * S, H * 0.22, cx + 330 * S, H * 0.70], fill=col + (235,), outline=NEGRO + (255,), width=int(8 * S))
        lab = texto_pixel("CAFÉ" if lado == "cafe" else "MATE", 80 * S, BLANCO, NEGRO)
        pegar_centrado(fr, lab, cx, H * 0.30)
        mostrado = n if (not sube or t > 0.45) else n - 1
        zz = 1.0 + (0.5 * (1 - ease_out((t - 0.45) / 0.3)) if sube and t > 0.45 else 0)
        num = texto_pixel(str(mostrado), 230 * S * zz, ORO if sube and t > 0.45 else BLANCO, NEGRO, grosor=3)
        pegar_centrado(fr, num, cx, H * 0.50)
        sp = sprite("gato" if lado == "cafe" else "bastet",
                    ("revela" if sube else "piensa") if lado == "cafe" else ("eureka" if sube else "triste"), 330 * S)
        fr.alpha_composite(sp, (int(cx - sp.width / 2), int(H - sp.height + 10 * S)))
    msg = texto_pixel(v["msg"], 66 * S, ORO, NEGRO)
    if msg.width > W * 0.9:
        msg = escalar(msg, msg.height * W * 0.9 / msg.width)
    a = ease_out(t / 0.25)
    pegar_centrado(fr, msg, W / 2, H * 0.11 + (1 - a) * -80 * S)
    vs = texto_pixel("VS", 110 * S, BLANCO, NEGRO, grosor=3)
    pegar_centrado(fr, vs, W / 2, H * 0.46)
    return fr


def escena_ficha(seg, t, dur, ctx):
    lado = seg["visual"]["lado"]
    fr = ken_burns(fondo("arena_duelo", 1.10), t / max(dur, .01), "pan_left" if lado == "cafe" else "pan_right").filter(ImageFilter.GaussianBlur(6 * S))
    col = CAFE if lado == "cafe" else MATE
    capa(fr, col + (110,)); d = ImageDraw.Draw(fr)
    sp = sprite("gato" if lado == "cafe" else "bastet", "dinero" if lado == "cafe" else "REPORTE", 900 * S)
    pin = ease_out(t / 0.4)
    sx = (-sp.width + (sp.width + 80 * S) * pin) if lado == "cafe" else (W - (sp.width + 80 * S) * pin)
    fr.alpha_composite(sp, (int(sx), int(H - sp.height)))
    x0 = 860 * S if lado == "cafe" else 120 * S
    d.rectangle([x0, 140 * S, x0 + 940 * S, 940 * S], fill=(10, 8, 6, 225), outline=col + (255,), width=int(8 * S))
    nombre = texto_pixel("CAFÉ" if lado == "cafe" else "MATE", 120 * S, ORO, NEGRO, grosor=3)
    fr.alpha_composite(nombre, (int(x0 + 40 * S), int(170 * S)))
    filas = ([("ORIGEN", "Etiopía → Yemen"), ("CAFEÍNA", "~95 mg por taza"), ("FANS", "175 M sacos al año"), ("PODER", "El madrugón")]
             if lado == "cafe" else
             [("ORIGEN", "Pueblo guaraní"), ("CAFEÍNA", "hasta ~270 mg / sesión"), ("FANS", "Uruguay ≈ 10 kg / persona"), ("PODER", "La ronda")])
    for i, (k, vtxt) in enumerate(filas):
        a = ease_out((t - 0.5 - 0.25 * i) / 0.25)
        if a <= 0:
            continue
        y = 330 * S + i * 150 * S
        kk = texto_pixel(k, 34 * S, MATE_L if lado == "mate" else CAFE_L, NEGRO, grosor=1)
        vv = texto_pixel(vtxt, 44 * S, BLANCO, NEGRO, grosor=1)
        if vv.width > 860 * S:
            vv = escalar(vv, vv.height * 860 * S / vv.width)
        for im_ in (kk, vv):
            im_.putalpha(im_.getchannel("A").point(lambda x: int(x * a)))
        fr.alpha_composite(kk, (int(x0 + 44 * S), int(y)))
        fr.alpha_composite(vv, (int(x0 + 44 * S), int(y + kk.height + 2 * S)))
    fuente_abajo(fr, "Fuentes: " + ("ICO 2026 · USDA · Wikipedia" if lado == "cafe" else "MDPI 2026 · Montevideo Portal"), 24)
    return fr


def escena_titulo(seg, t, dur, ctx):
    fr = ken_burns(fondo("arena_duelo", 1.10), t / max(dur, .01), "zoom_in")
    capa(fr, (0, 0, 0, 110))
    k = back_out(t / 0.4)
    for txt, cx, col in (("MATE", W * 0.22, MATE_L), ("CAFÉ", W * 0.78, CAFE_L)):
        im = texto_pixel(txt, 190 * S, col, NEGRO, grosor=3)
        dx = (1 - min(1, k)) * (W * 0.6) * (-1 if txt == "MATE" else 1)
        pegar_centrado(fr, im, cx + dx, H * 0.40)
    if t > 0.35:
        vs = texto_pixel("VS", 200 * S * (1 + 0.6 * max(0, 1 - (t - 0.35) / 0.2)), ORO, NEGRO, grosor=4)
        pegar_centrado(fr, vs, W / 2, H * 0.41)
    sub = texto_pixel("LA PELEA DEFINITIVA", 70 * S, BLANCO, NEGRO)
    if t > 0.6:
        pegar_centrado(fr, sub, W / 2, H * 0.62)
    g = sprite("gato", "indignado", 470 * S); b = sprite("bastet", "indignada", 460 * S)
    fr.alpha_composite(b, (int(40 * S), int(H - b.height)))
    fr.alpha_composite(g, (int(W - g.width - 40 * S), int(H - g.height)))
    if 0.35 < t < 0.45:
        fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(180 * (1 - (t - 0.35) / 0.1)))))
    return fr


def escena_endscreen(seg, t, dur, ctx):
    t_abs = ctx["t_end"] + t
    fr = ken_burns(fondo("arena_duelo", 1.10), 0.5 + 0.02 * t_abs, "zoom_in").filter(ImageFilter.GaussianBlur(5 * S))
    capa(fr, (0, 0, 0, 120))
    titulo = texto_pixel("¿TEAM CAFÉ O TEAM MATE?", 84 * S, ORO, NEGRO, grosor=3)
    pegar_centrado(fr, titulo, W / 2, 150 * S)
    c = texto_pixel("TE LEO EN LOS COMENTARIOS", 44 * S, BLANCO, NEGRO, grosor=1)
    pegar_centrado(fr, c, W / 2, 245 * S)
    # zona libre para elementos finales (video sugerido izq-centro, suscribirse der) — sin dibujar nada encima
    g = sprite("gato", "cierre" if seg["quien"] != "gato" else "senala", 380 * S)
    b = sprite("bastet", "senala" if seg["quien"] == "bastet" else "eureka", 370 * S)
    bob = lambda q: -abs(math.sin(2 * math.pi * 2 * t)) * 10 * S if seg["quien"] == q else 0
    fr.alpha_composite(g, (int(10 * S), int(H - g.height + bob("gato"))))
    fr.alpha_composite(b, (int(W - b.width - 10 * S), int(H - b.height + bob("bastet"))))
    return fr


AZUL = (14, 20, 44)


def escena_cap(seg, t, dur, ctx):
    v = seg["visual"]
    fr = Image.new("RGBA", (W, H), AZUL + (255,))
    d = ImageDraw.Draw(fr)
    rnd = random.Random(v["n"])
    for _ in range(140):
        x, y = rnd.random() * W, rnd.random() * H
        a = int(120 + 120 * math.sin(t * 3 + x))
        r_ = rnd.choice([1, 1, 2, 3]) * S
        d.ellipse([x - r_, y - r_, x + r_, y + r_], fill=(255, 230, 170, max(0, a)))
    sol = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sol)
    cy = H * (0.95 - 0.12 * ease_out(t / 1.2))
    for i in range(10, 0, -1):
        rr = 210 * S * i / 10
        ds.ellipse([W / 2 - rr, cy - rr, W / 2 + rr, cy + rr], fill=(242, 170, 70, int(26 * (11 - i))))
    fr.alpha_composite(sol.filter(ImageFilter.GaussianBlur(18 * S)))
    k = ease_out(t / 0.45)
    cap = texto_pixel(f"CAPÍTULO {v['n']}", 54 * S, (235, 225, 200), NEGRO, grosor=1)
    cap.putalpha(cap.getchannel("A").point(lambda a: int(a * k)))
    pegar_centrado(fr, cap, W / 2, H * 0.34)
    nom = texto_pixel(v["nombre"], 104 * S, ORO, NEGRO, grosor=3)
    if nom.width > W * 0.9:
        nom = escalar(nom, nom.height * W * 0.9 / nom.width)
    z = 1.25 - 0.25 * back_out(t / 0.5) if t < 0.5 else 1.0
    nom2 = escalar(nom, nom.height * z) if abs(z - 1) > 0.01 else nom
    pegar_centrado(fr, nom2, W / 2, H * 0.48)
    if seg.get("era") and t > 0.5:
        e = texto_pixel(seg["era"], 40 * S, (200, 210, 240), NEGRO, grosor=1)
        a2 = ease_out((t - 0.5) / 0.3)
        e.putalpha(e.getchannel("A").point(lambda a: int(a * a2)))
        pegar_centrado(fr, e, W / 2, H * 0.62)
    return fr


def escena_titulo2(seg, t, dur, ctx):
    fr = ken_burns(fondo("v8_collage", 1.12), t / max(dur, .01), "zoom_in")
    capa(fr, (8, 10, 24, 150))
    l1 = texto_pixel("LA NOCHE DE", 150 * S, BLANCO, NEGRO, grosor=3)
    l2 = texto_pixel("LAS VELITAS", 170 * S, ORO, NEGRO, grosor=3)
    k = back_out(t / 0.45)
    pegar_centrado(fr, l1, W / 2 - (1 - min(1, k)) * W, H * 0.40)
    pegar_centrado(fr, l2, W / 2 + (1 - min(1, k)) * W, H * 0.58)
    if 0.40 < t < 0.52:
        fr.alpha_composite(Image.new("RGBA", (W, H), (255, 240, 200, int(170 * (1 - (t - 0.4) / 0.12)))))
    return fr


def escena_bastet_sprite(seg, t, dur, ctx):
    fr = ken_burns(fondo(seg["visual"].get("fondo", "set_bastet"), 1.10), t / max(dur, .01), "zoom_in")
    sp = sprite("bastet", seg["pose"], 840 * S)
    pin = ease_out(t / 0.35)
    dy = -abs(math.sin(2 * math.pi * 2.0 * t)) * 14 * S
    x = W * 0.62 - sp.width / 2 + (1 - pin) * 300 * S
    sh = Image.new("RGBA", (int(sp.width * 0.8), int(44 * S)), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([0, 0, sh.width - 1, sh.height - 1], fill=(0, 0, 0, 120))
    fr.alpha_composite(sh, (int(x + sp.width * 0.1), int(H - 40 * S)))
    fr.alpha_composite(sp, (int(x), int(H - sp.height - 18 * S + dy)))
    return fr


def escena_endscreen2(seg, t, dur, ctx):
    t_abs = ctx["t_end"] + t
    fr = ken_burns(fondo("set_bastet", 1.10), 0.5 + 0.02 * t_abs, "zoom_in").filter(ImageFilter.GaussianBlur(4 * S))
    capa(fr, (0, 0, 0, 110))
    titulo = texto_pixel("¿CÓMO CELEBRAS TÚ LAS VELITAS?", 80 * S, ORO, NEGRO, grosor=3)
    pegar_centrado(fr, titulo, W / 2, 150 * S)
    c = texto_pixel("TE LEO EN LOS COMENTARIOS", 40 * S, BLANCO, NEGRO, grosor=1)
    pegar_centrado(fr, c, W / 2, 245 * S)
    g = sprite("gato", "cierre" if seg["quien"] != "gato" else "senala", 380 * S)
    b = sprite("bastet", "senala" if seg["quien"] == "bastet" else "eureka", 370 * S)
    bob = lambda q: -abs(math.sin(2 * math.pi * 2 * t)) * 10 * S if seg["quien"] == q else 0
    fr.alpha_composite(g, (int(10 * S), int(H - g.height + bob("gato"))))
    fr.alpha_composite(b, (int(W - b.width - 10 * S), int(H - b.height + bob("bastet"))))
    return fr


ESCENAS = {"duelo": escena_duelo, "img": escena_img, "grafica": escena_grafica, "round": escena_round,
           "marcador": escena_marcador, "ficha": escena_ficha, "titulo": escena_titulo2, "endscreen": escena_endscreen2,
           "cap": escena_cap, "bastet_sprite": escena_bastet_sprite}

# ─────────────────────────── render por segmento ───────────────────────────

def ronda_txt(ronda):
    m = re.match(r"R(\d)", ronda)
    return f"ROUND {m.group(1)}" if m else {"HOOK": "MATE VS CAFÉ", "PRESENTACION": "PRESENTACIÓN", "FINAL": "RESULTADO"}.get(ronda, "")


def recorte_negro(clip):
    """Filtro crop si el clip trae franjas negras (letterbox de la IA)."""
    r = subprocess.run([FF, "-v", "error", "-ss", "2", "-i", str(clip), "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    w, h = [int(x) for x in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(clip)], capture_output=True, text=True).stdout.strip().split(",")[:2]]
    try:
        a = np.frombuffer(r.stdout, np.uint8).reshape(h, w, 3).astype(int).mean(2)
    except ValueError:
        return ""
    fil = np.where(a.mean(1) > 12)[0]; col = np.where(a.mean(0) > 12)[0]
    y0, y1, x0, x1 = int(fil[0]), int(fil[-1]) + 1, int(col[0]), int(col[-1]) + 1
    if y0 < 4 and h - y1 < 4 and x0 < 4 and w - x1 < 4:
        return ""
    return f"crop={x1 - x0 - (x1 - x0) % 2}:{y1 - y0 - (y1 - y0) % 2}:{x0}:{y0},"


def asegurar_pp(clip):
    """Versión ping-pong (va y vuelve) del clip, 1080p, sin franjas negras. Se crea UNA vez (en el proceso principal)."""
    clip = Path(clip)
    pp = WORK / f"pp_{clip.stem.replace(' ', '_')}.mp4"
    if not (pp.exists() and pp.stat().st_size > 10000):
        crop = recorte_negro(clip)
        tmp = pp.with_suffix(".tmp.mp4")
        run([FF, "-y", "-loglevel", "error", "-i", str(clip), "-filter_complex", f"[0:v]{crop}fps=30,scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1[a];[a]split[x][y];[y]reverse[r];[x][r]concat=n=2:v=1:a=0[v]", "-map", "[v]", "-an", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(tmp)])
        tmp.replace(pp)
    return pp


def render_segmento(job):
    seg, dur, ctx = job["seg"], job["dur"], job["ctx"]
    out = WORK / f"v{seg['n']:03d}.mp4"
    if out.exists() and out.stat().st_size > 5000 and job.get("cache_key") == (out.with_suffix(".key").read_text() if out.with_suffix(".key").exists() else None):
        return str(out)
    v = seg["visual"]
    sin_hud = v["t"] in ("round", "marcador", "titulo", "ficha", "endscreen", "cap") or job.get("sin_hud")
    hud_im = None if sin_hud else badge(seg.get("era", ""))
    if v["t"] == "bastet" and v.get("clip") == "sprite":
        v = dict(v, t="bastet_sprite"); seg = dict(seg, visual=v)
    if v["t"] in ("estudio", "bastet") and ctx.get("clip_path"):
        v = dict(v, t="hero", clip=Path(ctx["clip_path"]).stem, offset=ctx.get("offset", 0.0), _path=ctx["clip_path"]); seg = dict(seg, visual=v)
    disclaimer = None
    if seg["ronda"].startswith("R4") and v["t"] in ("duelo", "img", "hero"):
        disclaimer = texto_pixel("Informativo · no reemplaza consejo médico", 24 * S, (230, 220, 200), NEGRO, cual="bold", grosor=1)
    nfr = max(1, int(round(dur * FPS)))
    if v["t"] == "hero":
        clip = Path(v["_path"]) if v.get("_path") else HERO / f"{v['clip']}.mp4"
        if clip.exists():
            off = v.get("offset", 0.0)
            # ping-pong (va y vuelve) para que nunca "reinicie" si el segmento es más largo que el clip
            pp = asegurar_pp(clip)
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
    "intro": "warm gentle Colombian acoustic guitar and tiple, intimate candlelit night, soft percussion, instrumental",
    "roma": "solemn sacred choir-like pads and strings, Rome at night, reverent and luminous, no vocals, instrumental",
    "pelea": "dramatic baroque Spanish guitar and strings, tension and debate, 17th century flavor, instrumental",
    "vela": "delicate music box and celesta with warm strings, curiosity and wonder, instrumental",
    "otros": "festive Latin American folk instrumental with marimba, guitars and light percussion, joyful procession, instrumental",
    "colombia": "joyful Colombian bambuco-style instrumental with tiple, bandola and guitar, warm December night, instrumental",
    "plata": "light quirky pizzicato strings and marimba, playful money theme, instrumental",
    "polvora": "serious low ambient drones and soft piano, somber reflection, instrumental",
    "final": "warm emotional Colombian acoustic finale, tiple and soft strings swelling with hope, gentle, instrumental",
}
MUSICA_POR_RONDA = {"HOOK": "intro", "C1": "roma", "C2": "pelea", "C3": "vela", "C4": "otros", "C5": "colombia",
                    "C6": "plata", "C7": "polvora", "FINAL": "final"}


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

PAD = {"round": 0.9, "marcador": 1.1, "titulo": 0.8, "ficha": 0.6, "hero": 0.35, "cap": 1.0}
RH = REPO / "assets" / "hero"
REACCION = {"rie": "gato_react_rie", "sorprendido": "gato_react_sorprendido", "pensativo": "gato_react_pensativo",
            "asiente": "gato_react_asiente", "ojo": "gato_react_ojo", "enfasis": "gato_react_enfasis", "triste": "gato_react_triste",
            "enojado": "gato_react_enojado", "revela": "gato_react_sorprendido", "senala": "Gato_señalando",
            "serio": "gato_hablando_serio", "dinero": "gato_react_enfasis"}
HABLANDO = ["gato hablando set", "gato_hablando_2", "gato_hablando_3"]


def clip_para(v, idx):
    """Ruta del clip para segmentos del set (estudio GATO-CAST / Bastet)."""
    if v["t"] == "estudio":
        navidad = HERO / "hero_15_estudio_navidad.mp4"
        c = v.get("clip", "hablando")
        if c == "navidad" and navidad.exists():
            return navidad
        if c in REACCION and (RH / f"{REACCION[c]}.mp4").exists():
            return RH / f"{REACCION[c]}.mp4"
        pool = [RH / f"{n}.mp4" for n in HABLANDO] + ([navidad] if navidad.exists() else [])
        return pool[idx % len(pool)]
    if v["t"] == "bastet" and v.get("clip") != "sprite":
        return RH / f"bastet_{v.get('clip', 'envivo')}.mp4"
    return None


def main():
    t_ini = time.time()
    OUT.mkdir(parents=True, exist_ok=True); WORK.mkdir(parents=True, exist_ok=True)
    from voz import ruta as ruta_voz, texto_tts
    data = json.loads((BASE / "guion.json").read_text(encoding="utf-8"))
    segs = data["segmentos"]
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
    score = (0, 0)
    t_end = None
    corrido = {}
    for s, d, t0 in zip(segs, durs, inicios):
        if s["quien"] in pose and s["pose"]:
            pose[s["quien"]] = s["pose"]
        prev = score
        if s["visual"]["t"] == "marcador":
            score = (s["visual"]["cafe"], s["visual"]["mate"])
        if s["visual"]["t"] == "endscreen" and t_end is None:
            t_end = 0.0
        cp = clip_para(s["visual"], len(jobs) // 3)
        off = 0.0
        if cp is not None:
            off = corrido.get(str(cp), 0.0); corrido[str(cp)] = off + d
        ctx = {"clip_path": str(cp) if cp else None, "offset": off, "pose_g": pose["gato"], "pose_b": pose["bastet"], "score": score if s["visual"]["t"] != "marcador" else prev,
               "score_prev": prev, "n": s["n"], "t_end": (t0 - [x for x, y in zip(inicios, segs) if y["visual"]["t"] == "endscreen"][0]) if s["visual"]["t"] == "endscreen" else 0}
        key = json.dumps([s["visual"], s["quien"], s["pose"], round(d, 3), ctx["pose_g"], ctx["pose_b"], W, s.get("sfx"), s.get("era"), ctx["clip_path"], round(off, 2)], ensure_ascii=False)
        jobs.append({"seg": s, "dur": d, "ctx": ctx, "cache_key": key})

    # clips en bucle: se preparan antes, en serie (evita que dos procesos escriban el mismo archivo)
    for j in jobs:
        v = j["seg"]["visual"]
        c = j["ctx"].get("clip_path") or (str(HERO / f"{v['clip']}.mp4") if v["t"] == "hero" else None)
        if c and Path(c).exists():
            asegurar_pp(c)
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
        i0 = int((t0 + (0.12 if s["visual"]["t"] in ("round", "marcador") else 0.04)) * SR)
        voz[i0:i0 + len(x)] += x[: len(voz) - i0]
        if s.get("sfx"):
            e = sfx({"bell": "bell_suave"}.get(s["sfx"], s["sfx"])) * (0.55 if s["sfx"] in ("bell", "bell_suave", "crowd") else 0.45)
            j0 = int(t0 * SR)
            efx[j0:j0 + len(e)] += e[: len(efx) - j0]
    voz = voz[: int(total * SR)]; efx = efx[: int(total * SR)]
    guardar_wav(voz, WORK / "voz.wav"); guardar_wav(efx, WORK / "sfx.wav")

    # música por bloques de ronda
    bloques = []
    for s, t0, d in zip(segs, inicios, durs):
        clave = s["ronda"].split()[0]
        nom = MUSICA_POR_RONDA.get(clave, "intro")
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
    srt = OUT / "velitas.es.srt"; ass = WORK / "subs.ass"
    escribir_srt(pal, srt); escribir_ass(pal, ass)

    final = OUT / ("velitas_DRAFT.mp4" if DRAFT else "velitas_FINAL.mp4")
    ass_ff = str(ass).replace("\\", "/").replace(":", "\\:")
    run([FF, "-y", "-loglevel", "error", "-i", str(video), "-i", str(audio_final), "-vf", f"ass='{ass_ff}'",
         "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast" if DRAFT else "slow", "-crf", "23" if DRAFT else "18",
         "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", str(final)])

    # capítulos reales + timeline para shorts
    caps, vistos = [], set()
    nombres = {"HOOK": "7 de diciembre, 7 de la noche", "C1": "La noche que Roma no durmió (1854)", "C2": "Una pelea de 600 años",
               "C3": "¿Por qué una vela? (y el primer bombillo de Bogotá)", "C4": "La misma noche en otros países", "C5": "La noche de las velitas en Colombia",
               "C6": "Lo que mueve una velita", "C7": "La parte oscura: la pólvora", "FINAL": "Entonces, ¿qué celebramos?"}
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

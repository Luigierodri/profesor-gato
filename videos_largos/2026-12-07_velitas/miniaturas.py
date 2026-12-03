# -*- coding: utf-8 -*-
"""3 miniaturas 1280x720 (<2 MB): fondo Nano Banana con Gato y Bastet + texto limpio en PIL (nunca texto generado por IA)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from gen_img import gen, BASE
from gen_imagenes import GATO, BASTET, RG, RB
from build_video import texto_pixel, NEGRO, ORO, BLANCO, CAFE_L, MATE_L

MIN = BASE / "miniaturas"
BG = {
 "A": f"YouTube thumbnail, night. {GATO} crouching on a Colombian sidewalk holding a lit small candle close to his face with a SHOCKED amazed expression, a long row of glowing colorful candles and paper lanterns around him, warm golden light vs deep blue night. Big face filling the lower 70%, TOP 25% simple dark sky (empty for a title). High contrast, saturated.",
 "B": f"YouTube thumbnail split in two: LEFT a 19th-century Roman crowd with torches by St Peter's dome at night; RIGHT a Colombian street at night full of colorful candles on the sidewalk; in the middle {GATO} pointing at Rome with a surprised face. TOP 25% empty dark band for a title. High contrast.",
 "C": f"YouTube thumbnail: {GATO} holding a lit candle in one paw and an old glowing 19th-century electric bulb in the other, comparing them with a mischievous face, dark night background with old Bogotá colonial street lights. TOP 25% empty dark for a title. High contrast, saturated.",
}
TXT = {"A": [("¿POR QUÉ", BLANCO), ("", BLANCO), ("VELITAS?", ORO)],
       "B": [("NACIÓ", BLANCO), ("EN", BLANCO), ("ROMA", ORO)],
       "C": [("VELA vs", ORO), ("BOMBILLO", BLANCO)],
       "D": [("¿POR QUÉ", BLANCO), ("", BLANCO), ("VELITAS?", ORO)],
       "E": [("¿POR QUÉ", BLANCO), ("", BLANCO), ("VELITAS?", ORO)]}


AMA, AZU, ROJ = (252, 209, 22), (0, 56, 147), (206, 17, 38)


def bandera_colombia(w=300, h=200, px=5):
    """Bandera ondeando con asta, en pixel-art (dibujada pequeña y escalada NEAREST). Proporción 2:1:1."""
    import math
    sw, sh = w // px, h // px
    pad = 8
    im = Image.new("RGBA", (sw + 6, sh + pad * 2), (0, 0, 0, 0))
    p = im.load()
    for x in range(sw):
        dy = 2.6 * math.sin(x / sw * 2 * math.pi * 1.2) * (x / sw)
        luz = 1 + 0.18 * math.cos(x / sw * 2 * math.pi * 1.2)
        for y in range(sh):
            c = AMA if y < sh / 2 else (AZU if y < sh * 3 / 4 else ROJ)
            c = tuple(min(255, int(v * luz)) for v in c) + (255,)
            yy = int(round(y + pad + dy))
            if 0 <= yy < im.height:
                p[x + 3, yy] = c
    asta = Image.new("RGBA", (3, im.height + 60 // px * 6), (90, 70, 50, 255))
    out = Image.new("RGBA", (im.width, asta.height), (0, 0, 0, 0))
    out.alpha_composite(asta, (0, 0)); out.alpha_composite(im, (0, 0))
    ImageDraw.Draw(out).rectangle([0, 0, 2, 1], fill=(230, 190, 60, 255))
    out = out.resize((out.width * px, out.height * px), Image.NEAREST)
    sombra = Image.new("RGBA", out.size, (0, 0, 0, 0))
    sombra.putalpha(out.getchannel("A").point(lambda a: 150 if a else 0))
    sombra = sombra.filter(ImageFilter.GaussianBlur(6))
    lienzo = Image.new("RGBA", (out.width + 16, out.height + 16), (0, 0, 0, 0))
    lienzo.alpha_composite(sombra, (10, 10)); lienzo.alpha_composite(out, (0, 0))
    return lienzo


def componer(k):
    bg = MIN / f"bg_{k}.png"
    if not bg.exists():
        bg = gen(BG[k], bg, refs=[RG])
    im = Image.open(bg).convert("RGB")
    import numpy as np
    def plano(v): return v.std() < 12 and (v.mean() < 40 or v.mean() > 215)
    for _ in range(4):
        A = np.asarray(im).astype(int)
        t, bo, l, r_ = 0, A.shape[0] - 1, 0, A.shape[1] - 1
        while plano(A[t]): t += 1
        while plano(A[bo]): bo -= 1
        while plano(A[:, l]): l += 1
        while plano(A[:, r_]): r_ -= 1
        if (t, l, bo, r_) == (0, 0, A.shape[0] - 1, A.shape[1] - 1): break
        im = im.crop((l + 2, t + 2, r_ - 1, bo - 1))
    r = max(1280 / im.width, 720 / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    im = im.crop(((im.width - 1280) // 2, (im.height - 720) // 2, (im.width - 1280) // 2 + 1280, (im.height - 720) // 2 + 720))
    if k == "C":  # el gato llena el cuadro: bajarlo para que el título no le tape la cara
        lienzo = Image.new("RGB", (1280, 720), (10, 14, 32))
        sub = im.resize((int(1280 * 0.82), int(720 * 0.82)), Image.LANCZOS)
        lienzo.paste(sub, ((1280 - sub.width) // 2, 720 - sub.height))
        im = lienzo
    if k in "DE":  # bajar la imagen bajo el título; los bordes, con el mismo fondo desenfocado (no barras planas)
        f = 0.80 if k == "D" else 0.76
        lienzo = ImageEnhance.Brightness(im.filter(ImageFilter.GaussianBlur(28))).enhance(0.55)
        sub = im.resize((int(1280 * f), int(720 * f)), Image.LANCZOS)
        m = Image.new("L", sub.size, 255)
        dm = ImageDraw.Draw(m)
        for i in range(24):   # borde suave
            dm.rectangle([i, i, sub.width - 1 - i, sub.height + 50], outline=int(255 * i / 24))
        lienzo.paste(sub, ((1280 - sub.width) // 2, 720 - sub.height), m)
        im = lienzo
    im = ImageEnhance.Contrast(im).enhance(1.12)
    im = ImageEnhance.Color(im).enhance(1.15).convert("RGBA")
    capa = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    if False:
        partes = TXT[k]
        a = texto_pixel(partes[0][0], 150, partes[0][1], NEGRO, grosor=3)
        b = texto_pixel(partes[2][0], 150, partes[2][1], NEGRO, grosor=3)
        vs = texto_pixel("VS", 230, ORO, NEGRO, grosor=4)
        im.alpha_composite(a, (int(320 - a.width / 2), 20))
        im.alpha_composite(b, (int(960 - b.width / 2), 20))
        im.alpha_composite(vs, (int(640 - vs.width / 2), int(380 - vs.height / 2)))
    else:
        d.rectangle([0, 0, 1280, 200], fill=(0, 0, 0, 120))
        if k == "A":  # franja tricolor bajo el título + bandera ondeando en el cielo vacío
            d.rectangle([0, 200, 1280, 214], fill=AMA + (255,))
            d.rectangle([0, 214, 1280, 221], fill=AZU + (255,))
            d.rectangle([0, 221, 1280, 228], fill=ROJ + (255,))
        im.alpha_composite(capa)
        if k == "A":
            im.alpha_composite(bandera_colombia(), (70, 238))
        if k in ("A", "B", "D", "E"):
            piezas = [texto_pixel(t, 150, c, NEGRO, grosor=3) for t, c in TXT[k] if t]
            ancho = sum(p.width for p in piezas) + 30 * (len(piezas) - 1)
            if ancho > 1220:
                f = 1220 / ancho
                piezas = [p.resize((int(p.width * f), int(p.height * f)), Image.NEAREST) for p in piezas]
                ancho = sum(p.width for p in piezas) + 30 * (len(piezas) - 1)
            x = (1280 - ancho) / 2
            for p in piezas:
                im.alpha_composite(p, (int(x), 18)); x += p.width + 30
        else:
            l1 = texto_pixel(TXT[k][0][0], 120, TXT[k][0][1], NEGRO, grosor=3)
            l2 = texto_pixel(TXT[k][1][0], 120, TXT[k][1][1], NEGRO, grosor=3)
            im.alpha_composite(l1, (int(640 - l1.width / 2), 8))
            im.alpha_composite(l2, (int(640 - l2.width / 2), 8 + l1.height - 10))
    out = MIN / f"miniatura_{k}.jpg"
    im.convert("RGB").save(out, quality=90)
    print(out, round(out.stat().st_size / 1e6, 2), "MB")


if __name__ == "__main__":
    for k in "ABC":
        componer(k)

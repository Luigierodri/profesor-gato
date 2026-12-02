# -*- coding: utf-8 -*-
"""3 miniaturas 1280x720 (<2 MB): fondo Nano Banana con Gato y Bastet + texto limpio en PIL (nunca texto generado por IA)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from gen_img import gen, BASE
from gen_imagenes import GATO, BASTET, RG, RB
from build_video import texto_pixel, NEGRO, ORO, BLANCO, CAFE_L, MATE_L

MIN = BASE / "miniaturas"
BG = {
 "A": f"YouTube thumbnail, dramatic. {GATO} wearing a Santa hat, with a suspicious detective look, holding a magnifying glass up to a golden Roman sun-god statue with a crown of rays that is ALSO wearing a Santa hat. Night sky, snow, warm golden light vs cold blue. Big expressive face filling the lower 70%, the TOP 25% simple dark sky (empty for a title). High contrast, saturated.",
 "B": f"YouTube thumbnail split in two halves: LEFT a radiant golden Roman sun god with a crown of rays in a temple; RIGHT a jolly Santa Claus by a Christmas tree; in the middle {GATO} in a Santa hat pointing at both with a shocked face. TOP 25% empty dark band for a title. High contrast, saturated.",
 "C": f"YouTube thumbnail: stern 17th-century Puritan constables in black hats confiscating a Christmas tree and a plum pudding in the snow, while {GATO} in a Santa hat reacts outraged in the foreground. TOP 25% empty dark sky for a title. Saturated, high contrast.",
}
TXT = {"A": [("¿NAVIDAD", ORO), ("", BLANCO), ("ROBADA?", BLANCO)],
       "B": [("DEL SOL", ORO), ("A", BLANCO), ("SANTA", BLANCO)],
       "C": [("PROHIBIERON", ORO), ("LA NAVIDAD", BLANCO)]}


def componer(k):
    bg = gen(BG[k], MIN / f"bg_{k}.png", refs=[RG])
    im = Image.open(bg).convert("RGB")
    import numpy as np
    arr = np.asarray(im).astype(int).mean(2)
    fil = np.where(arr.mean(1) > 14)[0]; col = np.where(arr.mean(0) > 14)[0]
    im = im.crop((int(col[0]), int(fil[0]), int(col[-1]) + 1, int(fil[-1]) + 1))
    r = max(1280 / im.width, 720 / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    im = im.crop(((im.width - 1280) // 2, (im.height - 720) // 2, (im.width - 1280) // 2 + 1280, (im.height - 720) // 2 + 720))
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
        im.alpha_composite(capa)
        if k in ("A", "B"):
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

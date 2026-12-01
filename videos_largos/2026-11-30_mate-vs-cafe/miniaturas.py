# -*- coding: utf-8 -*-
"""3 miniaturas 1280x720 (<2 MB): fondo Nano Banana con Gato y Bastet + texto limpio en PIL (nunca texto generado por IA)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from gen_img import gen, BASE
from gen_imagenes import GATO, BASTET, RG, RB
from build_video import texto_pixel, NEGRO, ORO, BLANCO, CAFE_L, MATE_L

MIN = BASE / "miniaturas"
BG = {
 "A": f"YouTube thumbnail, fighting game poster. Extreme close-up face-off: LEFT {GATO} angry and determined holding up a steaming coffee cup; RIGHT {BASTET} smug and sarcastic holding up a mate gourd with bombilla; cup and gourd clash in the CENTER with a huge burst of sparks. Left half warm brown/orange, right half vivid green. Big expressive faces filling the lower 70% of the frame, the TOP 25% is simple dark sky (empty for title). High contrast, saturated.",
 "B": f"YouTube thumbnail, retro arcade VERSUS screen. LEFT half: {GATO} close-up portrait shouting, fiery brown-orange background with coffee beans. RIGHT half: {BASTET} close-up portrait with a confident smirk, glowing green background with yerba leaves. A jagged lightning split down the middle. Faces large, high contrast, saturated, the CENTER column is darker (empty for a VS logo).",
 "C": f"YouTube thumbnail. {BASTET} in the RIGHT half with a SHOCKED face, mouth open, dropping her mate gourd; {GATO} in the LEFT half smug, pushing up his glasses and pointing at her. Between them a glowing ball-and-stick molecule. Dramatic warm vs green lighting, large faces, saturated, top 25% empty dark background for a title.",
}
TXT = {"A": [("¿CAFÉ", CAFE_L), ("O", BLANCO), ("MATE?", MATE_L)],
       "B": [("CAFÉ", CAFE_L), ("VS", ORO), ("MATE", MATE_L)],
       "C": [("LA MATEÍNA", ORO), ("NO EXISTE", BLANCO)]}


def componer(k):
    bg = gen(BG[k], MIN / f"bg_{k}.png", refs=[RG, RB])
    im = Image.open(bg).convert("RGB")
    r = max(1280 / im.width, 720 / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    im = im.crop(((im.width - 1280) // 2, (im.height - 720) // 2, (im.width - 1280) // 2 + 1280, (im.height - 720) // 2 + 720))
    im = ImageEnhance.Contrast(im).enhance(1.12)
    im = ImageEnhance.Color(im).enhance(1.15).convert("RGBA")
    capa = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    if k == "B":                    # VS al centro, palabras arriba a cada lado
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
        if k == "A":
            piezas = [texto_pixel(t, 150, c, NEGRO, grosor=3) for t, c in TXT[k]]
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

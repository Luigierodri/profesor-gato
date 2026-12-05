# -*- coding: utf-8 -*-
"""3 miniaturas 1280x720 (<2 MB): fondo Nano Banana con Gato y Bastet + texto limpio en PIL (nunca texto generado por IA)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from gen_img import gen, BASE
from gen_imagenes import GATO, BASTET, RG, RB
from build_video import texto_pixel, NEGRO, ORO, BLANCO, bandera

MIN = BASE / "miniaturas"
BG = {
 "A": f"YouTube thumbnail, retro racing video game poster. {GATO} wearing a racing helmet with the visor up and racing goggles, driving a small go-kart painted yellow, blue and red, speeding toward the camera with a SHOCKED, wide-eyed expression, an accordion strapped on the back of the kart, motion speed lines, a race track and a cheering crowd blurred behind. His big face fills the lower 70% of the frame; the TOP 28% is simple dark sky (empty for a title). High contrast, saturated, warm.",
 "B": f"YouTube thumbnail, retro racing video game. A low angle shot of five small colorful go-karts racing neck and neck on a track toward the camera, in the front kart {GATO} with a racing helmet grinning confidently, the other karts driven by generic cartoon animal racers, sparks and dust, cheering crowd. TOP 28% simple dark sky (empty for a title). High contrast, saturated.",
 "C": f"YouTube thumbnail. At a race finish line with a checkered flag, {GATO} (wearing a racing helmet) and {BASTET} (holding a microphone like a pit reporter) both stare SHOCKED at a big shiny golden trophy between them, confetti falling, crowd behind. Large faces, saturated, TOP 28% empty dark sky for a title.",
}
TXT = {"A": [("LA CUMBIA", ORO), ("NO ES MEXICANA", BLANCO)],
       "B": [("¿DE QUIÉN ES", BLANCO), ("LA CUMBIA?", ORO)],
       "C": [("¿QUIÉN GANÓ", BLANCO), ("LA CUMBIA?", ORO)]}


def componer(k):
    bg = gen(BG[k], MIN / f"bg_{k}.png", refs=[RG, RB])
    im = Image.open(bg).convert("RGB")
    r = max(1280 / im.width, 720 / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    im = im.crop(((im.width - 1280) // 2, (im.height - 720) // 2, (im.width - 1280) // 2 + 1280, (im.height - 720) // 2 + 720))
    im = ImageEnhance.Contrast(im).enhance(1.12)
    im = ImageEnhance.Color(im).enhance(1.15).convert("RGBA")
    capa = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(capa).rectangle([0, 0, 1280, 215], fill=(0, 0, 0, 130))
    im.alpha_composite(capa)
    l1 = texto_pixel(TXT[k][0][0], 110, TXT[k][0][1], NEGRO, grosor=3)
    l2 = texto_pixel(TXT[k][1][0], 110, TXT[k][1][1], NEGRO, grosor=3)
    l1 = l1 if l1.width <= 1240 else l1.resize((1240, int(l1.height * 1240 / l1.width)), Image.NEAREST)
    l2 = l2 if l2.width <= 1240 else l2.resize((1240, int(l2.height * 1240 / l2.width)), Image.NEAREST)
    im.alpha_composite(l1, (int(640 - l1.width / 2), 4))
    im.alpha_composite(l2, (int(640 - l2.width / 2), 4 + l1.height - 22))
    # fila de banderas pixel (PIL, nunca IA) en la esquina inferior derecha
    x = 1280 - 5 * 78 - 14
    for cod in ("CO", "MX", "AR", "PE", "CL"):
        f = bandera(cod, 70, 47)
        im.alpha_composite(f, (x, 720 - 47 - 14)); x += 78
    out = MIN / f"miniatura_{k}.jpg"
    im.convert("RGB").save(out, quality=90)
    print(out, round(out.stat().st_size / 1e6, 2), "MB")


if __name__ == "__main__":
    for k in "ABC":
        componer(k)

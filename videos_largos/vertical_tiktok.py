# -*- coding: utf-8 -*-
"""Convierte los largos 16:9 a VERTICAL 9:16 para TikTok, livianos para pasar al cel.

Layout 1080x1920: fondo = el mismo video desenfocado y oscuro; arriba título grande;
al centro el video completo (sin la franja de subtítulos de abajo); debajo subtítulos GRANDES (desde el .srt).
Uso:  python vertical_tiktok.py [clave ...]   (sin args = todos)   --test = solo 12 s del minuto 2
"""
import re
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).parent
OUT = Path.home() / "Desktop" / "TikTok_largos"
TMP = OUT / "_tmp"
FONT = "C:/Windows/Fonts/ariblk.ttf"
ORO, BLANCO = (255, 200, 40), (255, 255, 255)

VIDEOS = {
    "velitas": ("2026-12-07_velitas/render/velitas_FINAL.mp4", "2026-12-07_velitas/render/velitas.es.srt",
                [("¿QUIÉN INVENTÓ", BLANCO), ("LAS VELITAS?", ORO)], "1_Velitas_VERTICAL.mp4"),
    "mate": ("2026-11-30_mate-vs-cafe/render/mate_vs_cafe_FINAL.mp4", "2026-11-30_mate-vs-cafe/render/mate_vs_cafe.es.srt",
             [("LA MATEÍNA", BLANCO), ("NO EXISTE", ORO)], "2_Mate_vs_Cafe_VERTICAL.mp4"),
    "navidad": ("2026-12-01_navidad-sol-invicto/render/navidad_FINAL.mp4", "2026-12-01_navidad-sol-invicto/render/navidad_sol_invicto.es.srt",
                [("¿LA NAVIDAD", BLANCO), ("ES ROBADA?", ORO)], "3_Navidad_VERTICAL.mp4"),
    "cumbia": ("2026-12-09_cumbia/render/cumbia_FINAL.mp4", "2026-12-09_cumbia/render/cumbia.es.srt",
               [("¿DE QUIÉN ES", BLANCO), ("LA CUMBIA?", ORO)], "4_Cumbia_VERTICAL_despues_del_9.mp4"),
}

VID_Y, VID_H = 690, 523          # 1920x930 escalado a 1080 de ancho
SUB_Y = VID_Y + VID_H + 60       # subtítulos justo debajo del video


def titulo_png(lineas, dest):
    im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y = 330
    for txt, col in lineas:
        size = 120
        while True:
            f = ImageFont.truetype(FONT, size)
            w = d.textlength(txt, font=f)
            if w <= 1000 or size <= 60:
                break
            size -= 4
        d.text(((1080 - w) / 2, y), txt, font=f, fill=col, stroke_width=9, stroke_fill=(0, 0, 0))
        y += int(size * 1.15)
    im.save(dest)


def ts(t):
    h, m, s = t.replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def ass_t(x):
    h, x = divmod(x, 3600); m, s = divmod(x, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def srt_a_ass(srt, dest):
    bloques = re.split(r"\n\s*\n", Path(srt).read_text(encoding="utf-8-sig").strip())
    ev = []
    for b in bloques:
        ls = b.strip().splitlines()
        if len(ls) < 3:
            continue
        a, z = [ts(p.strip()) for p in ls[1].split("-->")]
        ev.append([a, z, " ".join(ls[2:])])
    for i in range(len(ev) - 1):        # sin solapes (si no, libass los apila)
        ev[i][1] = min(ev[i][1], ev[i + 1][0] - 0.01)
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: S,Arial Black,68,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,6,2,8,70,70,{SUB_Y},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    filas = [f"Dialogue: 0,{ass_t(a)},{ass_t(z)},S,,0,0,0,,{t}" for a, z, t in ev if z > a]
    Path(dest).write_text(head + "\n".join(filas) + "\n", encoding="utf-8")


def render(clave, test=False):
    src, srt, lineas, nombre = VIDEOS[clave]
    TMP.mkdir(parents=True, exist_ok=True)
    titulo_png(lineas, TMP / f"{clave}_titulo.png")
    srt_a_ass(BASE / srt, TMP / f"{clave}.ass")
    out = OUT / (f"TEST_{clave}.mp4" if test else nombre)
    fc = ("[0:v]split[a][b];"
          "[a]scale=-2:480,crop=270:480,boxblur=12:2,eq=brightness=-0.28:saturation=1.2,scale=1080:1920,setsar=1[bg];"
          f"[b]crop=1920:930:0:0,scale=1080:{VID_H},setsar=1[fg];"
          f"[bg][fg]overlay=0:{VID_Y}[v1];[v1][1:v]overlay=0:0[v2];"
          f"[v2]ass={clave}.ass[v]")
    cmd = ["ffmpeg", "-v", "error", "-stats", "-y"]
    if test:
        cmd += ["-t", "8"]
    cmd += ["-i", str((BASE / src).resolve()), "-i", f"{clave}_titulo.png", "-filter_complex", fc,
            "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-preset", "medium", "-crf", "27",
            "-maxrate", "2500k", "-bufsize", "5000k", "-pix_fmt", "yuv420p", "-r", "30",
            "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(out)]
    if test:  # los subtítulos del .ass van con tiempo absoluto: desplazar con setpts no aplica; usar -copyts
        pass
    subprocess.run(cmd, cwd=TMP, check=True)
    print(clave, "->", out.name, round(out.stat().st_size / 1e6), "MB", flush=True)


if __name__ == "__main__":
    test = "--test" in sys.argv
    claves = [a for a in sys.argv[1:] if not a.startswith("--")] or list(VIDEOS)
    for c in claves:
        render(c, test)

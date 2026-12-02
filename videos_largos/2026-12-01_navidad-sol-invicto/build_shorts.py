# -*- coding: utf-8 -*-
"""Shorts derivados (1080x1920, <60 s): segmentos del largo SIN HUD, reencuadre 4:3 al centro + fondo
desenfocado + título-gancho arriba + subtítulos grandes karaoke + cierre que invita al video completo.
Uso: python build_shorts.py [S1 S2 ...]"""
import json, os, subprocess, sys
from pathlib import Path

BASE = Path(__file__).parent
os.environ["MVC_WORK"] = str(BASE / "shorts" / "work")
os.environ["MVC_SHORT"] = "1"
sys.argv = [a for a in sys.argv if a != "--draft"]
import numpy as np
from PIL import Image
import build_video as B
from voz import ruta as ruta_voz, tts

SHORTS = {
 "S1": {"segs": [2, 3, 4, 41, 42, 43], "titulo": ["¿LA NAVIDAD", "ES ROBADA?"], "cta_quien": "gato",
        "cta": "La historia completa, de Roma a tu aguinaldo, está en el canal."},
 "S2": {"segs": [64, 65, 66, 67], "titulo": ["PROHIBIERON", "LA NAVIDAD"], "cta_quien": "gato",
        "cta": "Y eso es solo una parte. El viaje completo está en el canal."},
 "S3": {"segs": [72, 73, 74, 75, 76, 77], "titulo": ["¿COCA-COLA", "INVENTÓ A SANTA?"], "cta_quien": "bastet",
        "cta": "[laughs] Te lo dije, gatito. La historia completa está en el canal."},
 "S4": {"segs": [84, 85, 88, 90], "titulo": ["NAVIDAD", "EN VERANO"], "cta_quien": "gato",
        "cta": "Mira el viaje completo en el canal. Son cinco mil años de fiestas."},
 "S5": {"segs": [109, 110, 112, 113, 114], "titulo": ["¿Y TU", "AGUINALDO?"], "cta_quien": "gato",
        "cta": "La historia de por qué gastamos tanto en diciembre está completa en el canal."},
}
OUTD = BASE / "shorts"
SW, SH = 1080, 1920


def run(c):
    return B.run(c)


def main():
    keys = [a for a in sys.argv[1:] if a in SHORTS] or list(SHORTS)
    segs_all = {s["n"]: s for s in json.loads((BASE / "guion.json").read_text(encoding="utf-8"))["segmentos"]}
    (OUTD / "work").mkdir(parents=True, exist_ok=True)
    for k in keys:
        cfg = SHORTS[k]
        cta = {"n": 900 + int(k[1]), "ronda": "FINAL", "quien": cfg["cta_quien"], "pose": "senala", "texto": cfg["cta"],
               "visual": {"t": "endscreen"}, "fuentes": [], "sfx": None}
        print(k, tts(cta))
        segs = [segs_all[n] for n in cfg["segs"]] + [cta]
        audios = [ruta_voz(s) for s in segs]
        durs, inicios, t = [], [], 0.0
        for s, a in zip(segs, audios):
            d = B.dur_de(a) + (0.5 if s["visual"]["t"] == "marcador" else 0.18) + (0.8 if s is cta else 0)
            inicios.append(t); durs.append(d); t += d
        total = t
        assert total < 59.5, f"{k} dura {total:.1f}s"
        # clips 16:9 SIN HUD (el score del largo no tiene sentido suelto)
        pose = {"gato": "explica", "bastet": "pregunta"}
        clips = []
        for s, d in zip(segs, durs):
            if s["quien"] in pose and s["pose"]:
                pose[s["quien"]] = s["pose"]
            vis = s["visual"]
            if s is cta:   # cierre en el set
                s = dict(s, visual=({"t": "estudio", "clip": "navidad"} if s["quien"] == "gato" else {"t": "bastet", "clip": "microphone"}))
            cp = B.clip_para(s["visual"], len(clips))
            ctx = {"clip_path": str(cp) if cp else None, "offset": 0.0, "pose_g": pose["gato"], "pose_b": pose["bastet"], "score": (0, 0), "score_prev": (0, 0) if vis["t"] != "marcador" else (vis["cafe"] - (1 if "CAFÉ" in vis["msg"] else 0), vis["mate"] - (1 if "MATE" in vis["msg"] else 0)), "n": s["n"], "t_end": 0}
            job = {"seg": dict(s, n=1000 * int(k[1]) + s["n"]), "dur": d, "ctx": ctx, "sin_hud": True, "cache_key": json.dumps([vis, d, ctx["pose_g"], ctx["pose_b"]], ensure_ascii=False)}
            clips.append(B.render_segmento(job))
        lst = OUTD / "work" / f"{k}_concat.txt"
        lst.write_text("".join(f"file '{Path(c).as_posix()}'\n" for c in clips), encoding="utf-8")
        v169 = OUTD / "work" / f"{k}_169.mp4"
        run([B.FF, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(v169)])
        # audio: voz + sfx + música (pelea) con ducking → −14 LUFS
        voz = np.zeros((int(total * B.SR) + B.SR, 2), np.float32); efx = np.zeros_like(voz)
        for s, a, t0 in zip(segs, audios, inicios):
            x = B.cargar_audio(a); i0 = int((t0 + 0.04) * B.SR); voz[i0:i0 + len(x)] += x[: len(voz) - i0]
            if s.get("sfx"):
                e = B.sfx(s["sfx"]) * 0.45; j0 = int(t0 * B.SR); efx[j0:j0 + len(e)] += e[: len(efx) - j0]
        n = int(total * B.SR)
        B.guardar_wav(voz[:n], OUTD / "work" / f"{k}_voz.wav"); B.guardar_wav(efx[:n], OUTD / "work" / f"{k}_sfx.wav")
        tema = {"S1": "roma", "S2": "norte", "S3": "victoriana", "S4": "andes", "S5": "economia"}[k]
        B.guardar_wav(B.cama_musical([(0, total, tema)], total), OUTD / "work" / f"{k}_mus.wav")
        mez = OUTD / "work" / f"{k}_mez.wav"
        run([B.FF, "-y", "-loglevel", "error", "-i", str(OUTD / "work" / f"{k}_voz.wav"), "-i", str(OUTD / "work" / f"{k}_sfx.wav"), "-i", str(OUTD / "work" / f"{k}_mus.wav"),
             "-filter_complex", "[0:a]asplit=2[vx][sc];[2:a]volume=0.30[mu];[mu][sc]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=350[duck];[vx][1:a][duck]amix=inputs=3:normalize=0:duration=first[m]",
             "-map", "[m]", str(mez)])
        aud = OUTD / "work" / f"{k}_aud.wav"
        run([B.FF, "-y", "-loglevel", "error", "-i", str(mez), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", str(aud)])
        # subtítulos grandes estilo short
        pal = []
        from faster_whisper import WhisperModel
        global _M
        try:
            _M
        except NameError:
            _M = WhisperModel("small", device="cpu", compute_type="int8")
        for s, a, t0 in zip(segs, audios, inicios):
            ws = B.limpiar(s["texto"]).split()
            res, _ = _M.transcribe(str(a), language="es", word_timestamps=True)
            wt = [w for r in res for w in (r.words or [])]
            if len(wt) == len(ws):
                tiempos = [(w.start, w.end) for w in wt]
            else:
                a0, a1 = (wt[0].start, wt[-1].end) if wt else (0.05, B.dur_de(a) - 0.05)
                L = [len(w) + 2 for w in ws]; tot = sum(L); acc = a0; tiempos = []
                for l in L:
                    dd = (a1 - a0) * l / tot; tiempos.append((acc, acc + dd)); acc += dd
            for w, (st, en) in zip(ws, tiempos):
                pal.append({"w": w, "i": t0 + st + 0.04, "f": t0 + en + 0.04, "n": s["n"], "q": s["quien"]})
        ass = OUTD / "work" / f"{k}.ass"
        escribir_ass_short(pal, ass)
        # título-gancho (PNG) + cierre
        tit = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
        y = 150
        for i, linea in enumerate(cfg["titulo"]):
            im = B.texto_pixel(linea, 112, B.ORO if i == 0 else B.BLANCO, B.NEGRO, grosor=3)
            if im.width > SW - 60:
                im = B.escalar(im, im.height * (SW - 60) / im.width)
            tit.alpha_composite(im, (int(SW / 2 - im.width / 2), y)); y += im.height + 10
        if False:
            av = B.texto_pixel("Informativo · no reemplaza consejo médico", 30, (225, 215, 195), B.NEGRO, cual="bold", grosor=1)
            tit.alpha_composite(av, (int(SW / 2 - av.width / 2), 1290))
        tit.save(OUTD / "work" / f"{k}_tit.png")
        fin = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
        im = B.texto_pixel("VIDEO COMPLETO", 100, B.ORO, B.NEGRO, grosor=3); fin.alpha_composite(im, (int(SW / 2 - im.width / 2), 1640))
        im = B.texto_pixel("EN EL CANAL", 100, B.BLANCO, B.NEGRO, grosor=3); fin.alpha_composite(im, (int(SW / 2 - im.width / 2), 1760))
        fin.save(OUTD / "work" / f"{k}_fin.png")
        t_fin = inicios[-1]
        out = OUTD / f"short_{k}.mp4"
        ass_ff = str(ass).replace("\\", "/").replace(":", "\\:")
        fc = (f"[0:v]split[a][b];[a]scale=-2:{SH},crop={SW}:{SH},boxblur=24:2,eq=brightness=-0.18[bg];"
              f"[b]crop=1440:1080:240:0,scale={SW}:810[fg];[bg][fg]overlay=0:470[v1];"
              f"[v1][2:v]overlay=0:0[v2];[v2][3:v]overlay=0:0:enable='gte(t,{t_fin:.2f})'[v3];"
              f"[v3]ass='{ass_ff}'[v]")
        run([B.FF, "-y", "-loglevel", "error", "-i", str(v169), "-i", str(aud), "-loop", "1", "-i", str(OUTD / "work" / f"{k}_tit.png"),
             "-loop", "1", "-i", str(OUTD / "work" / f"{k}_fin.png"), "-filter_complex", fc, "-map", "[v]", "-map", "1:a",
             "-t", f"{total:.2f}", "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-pix_fmt", "yuv420p", "-r", "30",
             "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(out)])
        print(f"{k}: {out.name} {B.dur_de(out):.1f}s")


def escribir_ass_short(pal, p):
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {SW}
PlayResY: {SH}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: gato,Arial Black,84,&H00F0F5FA,&H00F0F5FA,&H00203C5C,&H64000000,1,0,0,0,100,100,0,0,1,7,3,2,70,70,420,1
Style: bastet,Arial Black,84,&H00F0F5FA,&H00F0F5FA,&H00244A2A,&H64000000,1,0,0,0,100,100,0,0,1,7,3,2,70,70,420,1
Style: locutor,Arial Black,90,&H006AC5F2,&H006AC5F2,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,7,3,2,70,70,420,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev, i = [], 0
    while i < len(pal):
        blk = [pal[i]]
        while i + len(blk) < len(pal) and len(blk) < 3 and pal[i + len(blk)]["n"] == blk[0]["n"] and blk[-1]["w"][-1] not in ".?!,":
            blk.append(pal[i + len(blk)])
        for j, w in enumerate(blk):
            st = w["i"]
            en = blk[j + 1]["i"] if j + 1 < len(blk) else w["f"] + 0.1
            if i + len(blk) < len(pal):
                en = min(en, pal[i + len(blk)]["i"] - 0.01)   # nunca pisar el siguiente bloque
            partes = [("{\\c&H006AC5F2&}" + x["w"].upper() + "{\\c&H00F0F5FA&}") if k2 == j else x["w"].upper() for k2, x in enumerate(blk)]
            ev.append(f"Dialogue: 0,{B._ts(st, False)},{B._ts(en, False)},{blk[0]['q']},,0,0,0,,{{\\fscx108\\fscy108\\t(0,90,\\fscx100\\fscy100)}}{' '.join(partes)}")
        i += len(blk)
    p.write_text(head + "\n".join(ev) + "\n", encoding="utf-8-sig")


if __name__ == "__main__":
    main()

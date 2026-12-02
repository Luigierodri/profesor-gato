# -*- coding: utf-8 -*-
"""Voz por BLOQUE (un mp3 por segmento del guion), cacheada por hash del texto+voz.
Si se cambia un texto, solo se regenera ese bloque. Uso: python voz.py [--qa]
  --qa : transcribe cada bloque con faster-whisper y marca palabras que no están en el guion (glitches v2).
"""
import hashlib, json, re, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from gen_img import BASE, _log  # carga .env / cwd=repo
import requests
from config import ELEVENLABS_API_KEY, VOCES
from modules.num_es import normalizar_numeros_es
from modules.pronunciacion import corregir_pronunciacion

AUD = BASE / "assets" / "audio"
AUD.mkdir(parents=True, exist_ok=True)
# Locutor de arcade = clon "personaje" (HYuP, v3), muy expresivo. Gato = luigi (v2). Bastet = Aline (v3).
VOZ = {
    "gato": VOCES["luigi"],
    "bastet": VOCES["bastet"],
    "locutor": {"voice_id": "HYuP2xaFnR5s4JxYFYme", "model": "eleven_v3",
                "settings": {"stability": 0.30, "similarity_boost": 0.80, "style": 0.75, "use_speaker_boost": True}},
}
RESPELL = {"Santa Claus": "Santa Clós"}   # solo lo que OYE la voz; el subtítulo usa el texto original
USD_CHAR = 469 / 100_000 / 17.5   # plan Creator MX$469 ≈ 100k chars → USD/char (aprox, ya pagado: costo marginal 0)


def texto_tts(seg) -> str:
    t = seg["texto"]
    if seg["quien"] == "gato":                       # v2 NO interpreta [tags]
        t = re.sub(r"\[[^\]]+\]\s*", "", t)
    if seg["quien"] == "locutor":
        t = "[shouting] " + t if seg["visual"]["t"] in ("round", "titulo", "marcador", "hero") and "Sin puntos" not in t and "Round siete" not in t else t
    for x, y in RESPELL.items():
        t = t.replace(x, y)
    return corregir_pronunciacion(normalizar_numeros_es(t))


def ruta(seg) -> Path:
    h = hashlib.md5((seg["quien"] + "|" + texto_tts(seg) + json.dumps(VOZ[seg["quien"]], sort_keys=True)).encode()).hexdigest()[:8]
    return AUD / f"seg_{seg['n']:03d}_{seg['quien']}_{h}.mp3"


def tts(seg) -> str:
    out = ruta(seg)
    if out.exists() and out.stat().st_size > 2000:
        return f"cache {out.name}"
    for old in AUD.glob(f"seg_{seg['n']:03d}_*.mp3"):
        old.unlink()
    v = VOZ[seg["quien"]]
    txt = texto_tts(seg)
    for i in range(4):
        r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{v['voice_id']}",
                          json={"text": txt, "model_id": v["model"], "voice_settings": v["settings"]},
                          headers={"xi-api-key": ELEVENLABS_API_KEY, "Accept": "audio/mpeg"}, timeout=180)
        if r.status_code == 429:
            time.sleep(5 * (i + 1)); continue
        if r.status_code >= 400:
            return f"ERR {seg['n']}: {r.status_code} {r.text[:200]}"
        out.write_bytes(r.content)
        _log("costos.jsonl", {"t": time.strftime("%H:%M:%S"), "api": "elevenlabs", "chars": len(txt), "usd": round(len(txt) * USD_CHAR, 4), "ctx": out.name})
        return f"ok    {out.name}"
    return f"ERR {seg['n']}: 429"


def _norm(s):
    import unicodedata
    s = unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode()
    return re.findall(r"[a-z]+", s)


def qa(segs):
    from faster_whisper import WhisperModel
    m = WhisperModel("small", device="cpu", compute_type="int8")
    malos = []
    for s in segs:
        p = ruta(s)
        txt, _ = m.transcribe(str(p), language="es")
        oido = " ".join(x.text for x in txt)
        ref = set(_norm(normalizar_numeros_es(re.sub(r"\[[^\]]+\]", "", s["texto"]))))
        raras = [w for w in _norm(oido) if w not in ref and len(w) > 3]
        flag = len(raras) >= 3
        print(f"{'!!' if flag else 'ok'} {s['n']:03d} {s['quien']:7s} | {oido.strip()[:110]}" + (f"  <-- {raras}" if raras else ""))
        if flag:
            malos.append(s["n"])
    print("SOSPECHOSOS:", malos)


if __name__ == "__main__":
    segs = json.loads((BASE / "guion.json").read_text(encoding="utf-8"))["segmentos"]
    if "--qa" in sys.argv:
        qa(segs); sys.exit()
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(tts, segs):
            if not r.startswith("cache"):
                print(r, flush=True)
    print("total chars:", sum(len(texto_tts(s)) for s in segs))

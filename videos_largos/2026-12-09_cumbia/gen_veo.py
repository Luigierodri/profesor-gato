# -*- coding: utf-8 -*-
"""Hero clips por API (Vertex Veo 3.1 fast, imagen→video, sin audio). Uso: python gen_veo.py [prefijo]
Lee el keyframe assets/hero/kf_XX_*.png y escribe assets/hero/hero_XX_*.mp4 (no pisa si ya existe,
p. ej. si Luigi dejó el suyo)."""
import base64, json, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from gen_img import BASE, _log  # noqa (carga .env, truststore, cwd=repo)
import requests
from modules.gcp_client import vertex_headers, vertex_url, vertex_operation_url
from modules.video_animator import _extraer_video_bytes

MODEL = "veo-3.1-fast-generate-001"
USD_SEG = 0.10
HERO = BASE / "assets" / "hero"

PROMPTS = {
 "01_salida": "Retro 16-bit pixel art racing game animation. The go-karts rev their engines at the starting grid, exhaust smoke puffs, then they launch forward and speed down the track; the crowd in the grandstand cheers and waves. Fast energetic camera follow. Keep pixel art style. No text.",
 "02_rio_magdalena": "Warm pixel art animation at sunset on the Magdalena river. The bonfire flickers, the musicians play their gaita flutes and drums, the women in red skirts dance in a slow circle swirling their skirts, the river shimmers, palm leaves sway. Slow camera push-in. No text.",
 "03_bigband": "Pixel art animation of a 1940s ballroom. The big band plays: trumpets and saxophones sway, the clarinetist in front leans into his solo, couples twirl on the dance floor, chandeliers sparkle. Slow camera dolly forward. No text.",
 "04_boda_laplata": "Pixel art animation of a 1955 wedding party. The young students play accordion, guitar and drum with big smiles; the bride and groom dance and spin; guests clap along; string lights twinkle. Gentle camera pan. No text.",
 "05_chicha_selva": "Psychedelic pixel art animation. The electric guitarist plays a wild solo, colorful lights pulse and change color, the band sways, fireflies rise over the jungle river at dusk. Camera slowly pushes in. No text.",
 "06_sonidero": "Pixel art animation of a Mexico City street party at night. The giant speaker wall pulses with neon lights to the beat, the DJ raises a hand, the crowd dances cumbia in couples, paper banners flutter. Slow camera pan across the crowd. No text.",
 "07_santuario": "Quiet respectful pixel art animation at golden hour. Candle flames flicker at the roadside shrine, ribbons and flowers move gently in the wind, clouds drift over the long empty road. Very slow camera push-in. No people. No text.",
 "08_fotofinish": "Retro 16-bit pixel art racing game animation. The karts zoom across the checkered finish line in a photo finish, the checkered flag waves wildly, confetti explodes, the crowd jumps and cheers. Brief slow-motion then normal speed. No text, no numbers.",
 "09_rueda_velas": "Warm pixel art animation of a traditional cumbia circle dance at night. The women raise their bundles of lit candles and turn slowly in a circle with swirling skirts, the men dance around them tipping their hats, drummers play, candle flames flicker. Slow orbiting camera. No text.",
}


def veo(key: str, dur: int = 8) -> str:
    kf = HERO / f"kf_{key}.png"
    out = HERO / f"hero_{key}.mp4"
    if out.exists():
        return f"skip {out.name}"
    body = {"instances": [{"prompt": PROMPTS[key], "image": {"bytesBase64Encoded": base64.b64encode(kf.read_bytes()).decode(), "mimeType": "image/png"}}],
            "parameters": {"aspectRatio": "16:9", "sampleCount": 1, "durationSeconds": dur, "generateAudio": False, "resolution": "1080p"}}
    r = requests.post(vertex_url(MODEL, "predictLongRunning"), json=body, headers=vertex_headers(), timeout=60)
    if r.status_code >= 400:
        return f"ERR {key}: {r.status_code} {r.text[:300]}"
    op = r.json()["name"]
    for _ in range(80):
        time.sleep(10)
        st = requests.post(vertex_url(MODEL, "fetchPredictOperation"), json={"operationName": op}, headers=vertex_headers(), timeout=60)
        if st.status_code >= 400:
            st = requests.get(vertex_operation_url(op), headers=vertex_headers(), timeout=60)
        st = st.json()
        if st.get("done"):
            if "error" in st:
                return f"ERR {key}: {json.dumps(st['error'])[:300]}"
            resp = st.get("response", {})
            vids = resp.get("videos") or []
            if vids and vids[0].get("bytesBase64Encoded"):
                data = base64.b64decode(vids[0]["bytesBase64Encoded"])
            else:
                data = _extraer_video_bytes(st)
            out.write_bytes(data)
            _log("costos.jsonl", {"t": time.strftime("%H:%M:%S"), "api": "vertex_veo", "modelo": MODEL, "usd": round(USD_SEG * dur, 2), "ctx": out.name})
            _log("prompts/hero_clips_api.jsonl", {"archivo": out.name, "keyframe": kf.name, "prompt": PROMPTS[key]})
            return f"ok   {out.name}"
    return f"ERR {key}: timeout"


if __name__ == "__main__":
    pref = sys.argv[1] if len(sys.argv) > 1 else ""
    keys = [k for k in PROMPTS if k.startswith(pref) and (HERO / f"kf_{k}.png").exists()]
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(veo, keys):
            print(r, flush=True)

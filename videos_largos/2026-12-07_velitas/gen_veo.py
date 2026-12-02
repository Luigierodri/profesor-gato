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
 "01_roma_1854": "Slow cinematic pixel art animation. The crowd of pilgrims raises candles and torches, flames flicker, more candles get lit along the square, faint singing mood, slow camera push-in toward the dome. No text.",
 "02_papa_bula": "Solemn pixel art animation. The elderly pope slowly raises the sealed scroll, cardinals bow, candle flames flicker, golden light rays move through the basilica; slow camera push-in. No text.",
 "03_sevilla_1613": "Lively pixel art animation. The crowd in the Seville street sings and waves banners, the friars gesture as they argue, pigeons fly off the Giralda; gentle camera pan. No text.",
 "04_velas_sebo": "Pixel art animation. The candle maker slowly dips the row of wicks into the melted tallow and lifts them, wax drips, smoke curls in the dim light; slow push-in. No text.",
 "05_griteria": "No confetti, no streamers, no particles flying across the screen. Festive pixel art animation. The crowd at the door raises their arms shouting happily, the family hands out sweets and oranges, altar lights twinkle; slight camera shake of excitement. No text.",
 "06_quema_diablo": "Pixel art animation. Flames grow around the papier-mache devil figure, sparks rise into the dusk sky, families step back and cheer; slow camera push-in. No text.",
 "07_lyon": "Pixel art animation. Candle flames twinkle in hundreds of windows, the golden statue on the hill glows, crowds stroll on the bridges, reflections ripple on the river; slow camera pan. No text.",
 "08_velitas_barrio": "Warm pixel art animation. Families keep lighting the row of small colorful candles on the sidewalk one by one, kids laugh, paper lanterns sway gently, flames flicker; slow camera dolly along the street. No text.",
 "09_quimbaya": "Magical pixel art animation. The tunnel of colorful paper lanterns glows and sways softly overhead, people walk underneath looking up amazed; slow camera dolly forward. No text.",
 "10_alumbrados": "Pixel art animation. The millions of colorful lights along the river twinkle and change colors in waves, giant light figures glow, crowds walk on the bridges; slow camera pan. No text.",
 "11_polvora": "Serious slow pixel art animation. Smoke drifts across the dark street, distant fireworks flash in the sky, the ambulance light pulses blue far away; slow camera push-in. No text.",
 "12_final": "Warm pixel art animation. The orange cat in glasses and the tabby cat with the golden diadem light one more candle together, the flames flicker, they smile at each other, lanterns sway above, candles glow down the street. Keep exact characters and style. No text.",
 "13_faraday": "Pixel art animation. The Victorian scientist holds up the candle and gestures as he explains, the flame flickers, the children lean forward fascinated, gas lamps glow; slow camera push-in. No text.",
 "14_bomberos_roma": "Pixel art animation. The firefighter at the top of the long ladder places the white flower wreath on the statue's arm, the crowd below applauds, pigeons fly; slow upward camera tilt. No text.",
 "15_estudio_navidad": "Pixel art animation, static camera. The orange cat in glasses talks into the podcast microphone, gesturing naturally with his paws, blinking and nodding; the many small candles flicker softly. Keep the exact character, room and style. No text.",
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

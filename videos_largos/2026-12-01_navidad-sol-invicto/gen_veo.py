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
 "01_roma_354": "Slow cinematic pixel art animation. The Roman scribe dips his pen and keeps copying the illuminated calendar page by flickering oil-lamp light; the flame wavers, dust floats, slow camera push-in. No text.",
 "02_newgrange": "Slow cinematic pixel art animation. The golden beam of the solstice sunrise slowly grows and travels deep into the stone passage of the ancient tomb; mist drifts over the frosty grass; slow camera dolly toward the entrance. No text.",
 "03_saturnalia": "Lively pixel art animation. Romans feast and laugh at the long tables, raise cups, exchange small clay figurines; candles flicker, musicians play, gentle camera pan along the street. No text.",
 "04_sol_invicto": "Epic pixel art animation. Sunlight bursts and pulses behind the golden sun statue with its crown of rays, the procession advances slowly between the columns, banners wave; slow upward camera tilt. No text.",
 "05_januca": "Warm quiet pixel art animation. A hand lights the next candle of the hanukkiah with the helper candle; the flames flicker softly against the night; slow push-in. No text.",
 "06_yule": "Pixel art animation. The great fire in the Norse longhall roars and crackles, people raise drinking horns and laugh, snow falls outside the open door; slow camera push-in. No text.",
 "07_puritanos": "Slightly comic pixel art animation. The stern Puritan constables confiscate the plum pudding while the family protests with dramatic gestures; neighbors peek from windows; snow falls. No text.",
 "08_dickens": "Pixel art animation. Snow falls on the Victorian London street, people step into the glowing bookshop and come out holding the little red book, carolers sing, a carriage passes. No text.",
 "10_navidad_playa": "Funny pixel art animation. The sweating Santa fans himself under the beach umbrella and wipes his forehead, kids run with Santa hats into the waves, smoke rises from the barbecue, palm trees sway. No text.",
 "11_inti_raymi": "Pixel art animation. The Inca-costumed celebrants raise their arms as the sun rises over the Andes, golden light sweeps across the great stone walls, ponchos and feathers move in the wind; slow camera pan. No text.",
 "12_posada": "Warm pixel art animation. The posada procession walks slowly with candles and lanterns, kids swing at the star piñata which bursts with candy, steam rises from the ponche pot. No text.",
 "13_final": "Warm pixel art animation. The orange cat in glasses and the tabby cat with the golden diadem light the big candle together, the flame grows, they smile at each other, string lights twinkle and snow falls outside. Keep exact characters and style. No text.",
 "14_yalda": "Warm pixel art animation. The Persian family laughs softly around the low table, the grandmother reads from the poetry book, someone passes pomegranate seeds, candles flicker; slow push-in. No text.",
 "15_estudio_navidad": "Pixel art animation, static camera. The orange cat in glasses talks into the podcast microphone, gesturing naturally with his paws, blinking and nodding; the holiday string lights twinkle softly. Keep the exact character, room and style. No text.",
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

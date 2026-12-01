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
 "01_hook_choque": "Retro 16-bit pixel art fighting game animation. The orange cat in glasses and the tabby cat with the golden diadem lunge at each other and clash the coffee mug against the mate gourd; a big burst of sparks and a shockwave; both slide back into fighting stance, hair and leaves fluttering. Camera shakes slightly on impact. Keep the exact characters and pixel art style. No text.",
 "02_presentacion_gato": "Retro 16-bit pixel art fighting game character intro. The orange cat with round glasses and green suit raises his espresso cup, adjusts his glasses with a smug grin, the brown-orange aura pulses and coffee beans swirl around him; slow camera push-in. Keep the exact character and pixel art style. No text.",
 "03_presentacion_bastet": "Retro 16-bit pixel art fighting game character intro. The tabby cat with the golden diadem takes a sip from her mate gourd, winks with a sly smirk, the green aura pulses and yerba leaves swirl around her; slow camera push-in. Keep the exact character and pixel art style. No text.",
 "04_molecula": "Retro 16-bit pixel art animation. The giant holographic caffeine molecule rotates slowly and glows; glowing energy beams flow from the coffee cup and from the mate gourd into the same molecule; the orange cat in glasses and lab coat points at it triumphantly and nods. Keep exact character and pixel art style. No text.",
 "05_cosecha_cafe": "Slow, quiet, cinematic pixel art animation. Weathered hands pick ripe red coffee cherries one by one and drop them into the woven basket; morning fog drifts across the mountain; very slow camera dolly. Melancholic. No text.",
 "06_cosecha_yerba": "Slow, quiet, cinematic pixel art animation. The tired worker walks slowly between rows of yerba mate shrubs carrying the huge sack of green branches on his back; red dust floats in the sunset light; slow camera pan following him. Melancholic. No text.",
 "07_ronda_mate": "Warm cozy pixel art animation. The friends sit in a circle on the riverbank; the tabby cat with the golden diadem passes the mate gourd to the capybara, who sips and smiles; the river shimmers and grass sways in the golden sunset light. No text.",
 "08_final_empate": "Retro 16-bit pixel art fighting game ending. The small referee cat raises both fighters' arms; the orange cat in glasses and the tabby cat with the golden diadem laugh, then bump the coffee mug and the mate gourd together; brown and green confetti keeps falling; slow camera push-in. Keep exact characters and pixel art style. No text.",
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

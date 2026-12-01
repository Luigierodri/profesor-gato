# -*- coding: utf-8 -*-
"""Generador de imágenes del proyecto (Vertex AI / Nano Banana) con referencias de personaje.
Uso como módulo: gen(prompt, out, refs=[...], aspect="16:9").  Cachea: si `out` existe, no regenera.
Registra cada imagen en costos.jsonl (estimado USD) y el prompt en prompts/imagenes.jsonl.
"""
import base64, json, os, sys, time
from pathlib import Path

BASE = Path(__file__).parent
REPO = BASE.parent.parent
sys.path.insert(0, str(REPO))
os.chdir(REPO)
from dotenv import load_dotenv
load_dotenv(REPO / ".env")
try:
    import truststore; truststore.inject_into_ssl()
except Exception:
    pass
import requests
from modules.gcp_client import vertex_headers, vertex_url

MODELOS = [os.getenv("MVC_IMG_MODEL", "gemini-3-pro-image-preview"), "gemini-2.5-flash-image"]
COSTO = {"gemini-3-pro-image-preview": 0.134, "gemini-2.5-flash-image": 0.039}

ESTILO = ("Detailed 16-bit pixel art in the style of a retro arcade fighting game (90s SNES/arcade era), "
          "crisp pixels, rich warm cinematic lighting, vibrant palette. Absolutely NO text, NO letters, "
          "NO numbers, NO logos, NO watermarks, NO signs with writing anywhere in the image.")


def _log(fname, obj):
    with open(BASE / fname, "a", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")


def gen(prompt: str, out, refs=(), aspect="16:9", estilo=True, force=False) -> Path:
    out = Path(out)
    if out.exists() and not force:
        return out
    out.parent.mkdir(parents=True, exist_ok=True)
    texto = (prompt + "\n\n" + ESTILO) if estilo else prompt
    parts = []
    for r in refs:
        mime = "image/png" if str(r).lower().endswith(".png") else "image/jpeg"
        parts.append({"inlineData": {"mimeType": mime, "data": base64.b64encode(Path(r).read_bytes()).decode()}})
    parts.append({"text": texto})
    body = {"contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": aspect}}}
    last = None
    for model in MODELOS:
        for intento in range(3):
            try:
                r = requests.post(vertex_url(model, "generateContent"), headers=vertex_headers(), json=body, timeout=240)
                if r.status_code == 404:
                    last = f"404 {model}"; break
                if r.status_code == 429:
                    time.sleep(30 * (intento + 1)); last = "429"; continue
                r.raise_for_status()
                for p in r.json()["candidates"][0]["content"]["parts"]:
                    if "inlineData" in p:
                        out.write_bytes(base64.b64decode(p["inlineData"]["data"]))
                        _log("costos.jsonl", {"t": time.strftime("%H:%M:%S"), "api": "vertex_imagen", "modelo": model, "usd": COSTO.get(model, 0.13), "ctx": out.name})
                        _log("prompts/imagenes.jsonl", {"archivo": out.name, "modelo": model, "refs": [Path(x).name for x in refs], "prompt": prompt})
                        return out
                last = "sin imagen"
            except Exception as e:
                last = str(e)[:200]
                time.sleep(5)
    raise RuntimeError(f"no se pudo generar {out.name}: {last}")


if __name__ == "__main__":
    print(gen(sys.argv[1], sys.argv[2]))

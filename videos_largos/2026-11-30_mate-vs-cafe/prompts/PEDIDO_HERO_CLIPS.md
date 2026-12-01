# Pedido de hero clips — Mate vs Café (30 nov 2026)

Total: **8 hero clips** (16:9, 8 s, 1080p, pixel art). Flujo: keyframe pixel-art (Nano Banana con las referencias de Gato y Bastet) → imagen→video con Veo 3.1.
Como Veo por API (Vertex) da la MISMA calidad que el Gemini de Luigi, los 8 se generan por API (`gen_veo.py`, ~USD 0,80 c/u).
Luigi puede REEMPLAZAR cualquiera dejando su versión con el MISMO nombre en `assets/hero/` de esta carpeta: el render usa la que esté.

| # | Archivo | Dónde va | Keyframe (adjuntar en Gemini) |
|---|---|---|---|
| 1 | hero_01_hook_choque.mp4 | Hook 0:00 + hook del short 1 | assets/hero/kf_01_hook_choque.png |
| 2 | hero_02_presentacion_gato.mp4 | Presentación del Gato | assets/hero/kf_02_presentacion_gato.png |
| 3 | hero_03_presentacion_bastet.mp4 | Presentación de Bastet | assets/hero/kf_03_presentacion_bastet.png |
| 4 | hero_04_molecula.mp4 | Round 4 "mateína = cafeína" + short 1 | assets/hero/kf_04_molecula.png |
| 5 | hero_05_cosecha_cafe.mp4 | Round 7 (serio) + short 5 | assets/hero/kf_05_cosecha_cafe.png |
| 6 | hero_06_cosecha_yerba.mp4 | Round 7 (serio) + short 5 | assets/hero/kf_06_cosecha_yerba.png |
| 7 | hero_07_ronda_mate.mp4 | Round 5 y Round 8 (ritual) + short 4 | assets/hero/kf_07_ronda_mate.png |
| 8 | hero_08_final_empate.mp4 | Resultado final | assets/hero/kf_08_final_empate.png |

Prompts exactos (inglés, para Gemini/Veo con el keyframe adjunto): ver `gen_veo.py` → dict `PROMPTS`. Copia: `prompts/hero_clips_api.jsonl` (los que efectivamente se usaron).

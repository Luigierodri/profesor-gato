# Plantilla: LARGO TIPO DEBATE (Gato vs Bastet, pelea por rounds)

Estrenada con "MATE vs CAFÉ" (30 nov 2026). Todo vive en esta carpeta y NO toca el motor de shorts
(`modules/ensamblador_narrador.py`, `daily_run.yml`). Para el próximo debate: copia la carpeta, cambia
`guion_data.py`, `gen_imagenes.py` (JOBS) y `gen_veo.py` (PROMPTS), y corre los pasos.

## Pasos (en orden)
| # | Comando (desde esta carpeta, con `../../.venv/Scripts/python.exe`) | Qué hace | Costo aprox |
|---|---|---|---|
| 1 | `guion_data.py` | guion → `guion.json` + `GUION.md` (cuenta palabras/minutos) | 0 |
| 2 | `gen_imagenes.py` | keyframes de hero clips, arenas e ilustraciones (Nano Banana con refs de Gato/Bastet). Idempotente | ~0,04 USD/img |
| 3 | `gen_veo.py` | hero clips imagen→video (Veo 3.1 fast, 8 s, 1080p). No pisa los que deje Luigi con el mismo nombre | ~0,80 USD/clip |
| 4 | `voz.py` y `voz.py --qa` | voz POR BLOQUE con caché (Gato=`luigi` v2, Bastet=`bastet` v3, locutor=HYuP v3) + QA whisper de glitches | cuota ElevenLabs |
| 5 | `build_video.py --draft` | borrador 960×540 para revisar ritmo | 0 |
| 6 | `build_video.py` | final 1920×1080 30 fps, −14 LUFS, subs quemados + `.srt`, `timeline.json` con capítulos | Lyria ~0,06/pista |
| 7 | `build_shorts.py` | shorts 9:16 desde segmentos del largo (dict `SHORTS`) | 0 |
| 8 | `miniaturas.py` | 3 miniaturas 1280×720 (fondo IA + texto PIL) | ~0,12 |
| 9 | `publicar.py` | sube largo + srt + miniatura + playlist + comentario fijado; programa shorts | — |

## Esquema de un segmento (`guion_data.py`)
`seg(ronda, quien, pose, texto, visual, fuentes, sfx)`
- `quien`: `gato` | `bastet` | `locutor`. Tags `[sarcastic]`… solo en Bastet/locutor (v3); al Gato se le quitan solos.
- `visual`: `D()` duelo (arena + ambos personajes, habla el que toca) · `H("hero_xx")` hero clip · `IMG("archivo")` ilustración con Ken Burns + personaje + dato (`DATO_IMG` en build_video.py) · `G(forma="barras"|"numero", titulo, unidad, datos, fuente)` gráfica pixel animada · `R(n, nombre)` pantalla de ROUND · `M(cafe, mate, msg)` marcador · `{"t":"ficha","lado":...}` · `{"t":"titulo"}` · `{"t":"endscreen","cola":14}`.
- `sfx`: `bell`, `bell_suave`, `punch` (sacude la pantalla), `ko`, `coins`, `crowd` (sintetizados, licencia propia).

## Reglas aprendidas
- Nunca texto generado por IA en imágenes: todo letrero va en PIL. Revisar hojas de contacto antes de renderizar.
- Veo deforma letreros ("VS"→"V6"): pedir keyframes SIN letras.
- Vertex imágenes da 429 con 4 hilos: usar 1–2.
- Voz v2 del Gato: frases cortas, sin "ni… ni…"; correr `voz.py --qa` y reescribir lo que marque.
- La API de YouTube no hace pantallas finales ni Test & Compare de miniaturas: eso va en Studio (2 min).

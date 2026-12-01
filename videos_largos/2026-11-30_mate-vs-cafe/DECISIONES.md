# DECISIONES — Mate vs Café (30 nov 2026)

Una línea por decisión, con el porqué.

## Fase 0 — Repo
- Carpeta del proyecto en `videos_largos/2026-11-30_mate-vs-cafe/` (convención de largos del repo; los .mp4/.wav quedan fuera de git por `.gitignore`, como siempre: el repo no usa LFS ni bucket).
- NO se tocó el motor compartido (`modules/ensamblador_narrador.py`) ni `daily_run.yml`: el formato debate vive en scripts propios de la carpeta (plantilla reutilizable, ver README_DEBATE.md). Cero riesgo para el flujo de shorts.
- El cron de shorts (`daily_run.yml`, lun/mié/vie 7:00 MX) no corre desde el 7 oct → no hay choque de calendario con los shorts derivados.
- Bastet = gata ATIGRADA (tabby) con diadema dorada, como en los assets existentes (el brief dice "calicó"; manda la consistencia visual del canal).
- El Gato y Bastet se animan con sus PNG de pose (estilo ilustrado elegido por Luigi) + rebote al hablar, atenuado al escuchar; los fondos e ilustraciones son pixel art.

## Investigación
- 44 datos con fuente en FUENTES.md. Se descartaron (no verificables con 2 fuentes sólidas): Inquisición de Lima contra el mate, experimento de Gustav III con gemelos, tamaño de mercado en USD (solo consultoras privadas), "540 mil familias cafeteras", precio robusta 2026.
- "Mateína = cafeína" como gancho principal: es el dato más sorprendente y 100 % verificable (Heck & De Mejia 2007).
- Teofilina en el mate: se omite en el guion porque su presencia es discutida (tesis Leiden); se menciona teobromina, que sí está bien documentada.
- Precios de taza en bar: dato de feb 2025 (único comparativo en USD de 3 ciudades); se dice "a principios del año pasado" para no venderlo como precio de hoy.
- Costo por mate (≈0,20 USD; 5 centavos c/u en ronda de 4) = cálculo propio declarado en FUENTES (F26).

## Guion
- Puntaje final 4–4: café gana producción, adicción ("no se esconde con otro nombre") y economía buena; mate gana origen, precio y sabor; round 4 empate (1 c/u); round 7 sin puntos ("pierde el productor").
- Gato habla español neutro (un solo "parce"); Bastet puede usar modismos ("che" de chiste, "okay", "ajá"): su voz es la de "Aline" (mexicana), aprobada por Luigi.
- Sin muletillas de IA ("ojo con esto", "la parte incómoda"…) y sin "ni… ni…" (disparan glitches de la voz v2).
- Locutor de arcade = clon "personaje" HYuP en v3 (voz masculina expresiva, distinta del Gato), para "ROUND X" y marcadores.

## Voz
- Gato = voz `luigi` (eleven_multilingual_v2, stability 0.55/style 0.38, la que Luigi aprobó el 3 nov). Bastet = `bastet` (Aline, v3). Generación POR BLOQUE con caché por hash (110 mp3).
- QA de glitches con faster-whisper por bloque: 1 sospechoso (seg 20 "faltaban monedas" → reescrito "casi no había monedas" y regenerado).

## Hero clips
- 8 clips por API (Vertex Veo 3.1 fast, imagen→video, 8 s, 1080p, sin audio) desde keyframes Nano Banana con las referencias de Gato y Bastet. Misma calidad que el Gemini de Luigi → regla de fallback del brief ("si puedes generarlos tú por API con la misma calidad, hazlo tú").
- Descartados y rehechos: hero_01 (el letrero "VS" se deformaba a "V6/V8") y hero_06 (la yerba salía como pinos). Copias en `assets/hero/_descartados/`.

## Visuales
- Keyframes y ilustraciones: `gemini-2.5-flash-image` (Vertex). `gemini-3-pro-image-preview` dio 404 en Vertex.
- Texto en pantalla SIEMPRE dibujado en código (look pixel: fuente sin antialias escalada NEAREST); nunca texto generado por IA. Pizarrones con letras deformes en r5_cafeteria_solo tapados a mano; kf_02 y kf_04 regenerados por texto deforme ("Cafeine", sacos con letras).
- Gráficas pixel propias (barras que crecen + número que sube) en vez de `graficas_animadas`: así cada barra toma el color de su bando (café marrón / mate verde).
- Mapas propios (Natural Earth 110m) renderizados a 480×270 y escalados NEAREST → pixel art coherente.
- HUD de pelea con 5 "pips" por lado y el puntaje; se apaga en pantallas de round, marcador, fichas, título y pantalla final.

## Audio
- Música: Lyria-002 (Vertex), 5 pistas originales chiptune (pelea, pelea2, menú, serio, final) → sin Content ID. Epidemic Sound: no hay cuenta en el repo.
- SFX (campana, golpe, K.O., monedas) sintetizados en código (8-bit) → licencia propia. Público = `crowd_cheering.mp3` de la despensa ElevenLabs del canal.
- Ducking con sidechaincompress (voz manda) y loudnorm de 2 pasadas a −14 LUFS / −1,5 dBTP.

## Miniatura
- 3 variantes (A "¿CAFÉ O MATE?", B "CAFÉ VS MATE", C "LA MATEÍNA NO EXISTE"). Elegida: **A** (pregunta = invita a comentar; el choque taza-mate se lee en celular). La API de YouTube no expone Test & Compare → B y C quedan guardadas para que Luigi las suba en Studio si quiere.

## Título (5 opciones, ≤60 caracteres)
1. **MATE vs CAFÉ: la MATEÍNA no existe (y otros 7 golpes)** ← ELEGIDO: abre con el dato más sorprendente (verificable), MAYÚSCULAS en las palabras clave (regla del canal), promete ritmo de pelea.
2. MATE vs CAFÉ: la pelea DEFINITIVA con datos reales — correcto pero genérico.
3. ¿CAFÉ o MATE? Los pusimos a PELEAR 8 rounds ☕🧉 — bueno; queda para un short.
4. MATE vs CAFÉ: ¿cuál es MEJOR? (la respuesta te va a molestar) — 61 caracteres, se pasa.
5. Pusimos a PELEAR al CAFÉ contra el MATE… y nadie ganó — revela el final.

## QA y render
- 3 renders finales: (1) fondos translúcidos salían negros, fichas encimadas, textos cortados → corregido; (2) Gato tapaba la "Fuente" → la fuente va en la esquina contraria al que habla; mapa con etiquetas cortadas → reubicadas; (3) los PNG de pose traían el NOMBRE DEL ARCHIVO escrito bajo los pies y la arena tenía una franja negra abajo → `limpiar_sprite()` y recorte de bordes negros; aviso médico se montaba sobre el dato → movido.
- Verificado: 1920×1080 30 fps H.264, AAC 48 kHz, −14,0 LUFS integrados; detector de franjas negras = 0; frames cada 4 s revisados de punta a punta.
- Shorts: 5 de 33–43 s, 1080×1920, −14 LUFS, gancho-título en el primer frame, subtítulos grandes sin solaparse, cierre "PELEA COMPLETA EN EL CANAL". S4 sin el marcador 4–4 (no spoilear el final).
- Pantallas finales y comentario FIJADO: la API de YouTube no lo permite → quedan 2 clics en Studio para Luigi.

## Calendario de shorts (YouTube publishAt; cron diario apagado desde oct → sin choques)
S1 hoy ~3 h después del largo · S2 mié 2 dic · S3 vie 4 dic · S4 lun 7 dic · S5 mié 9 dic (13:00 hora CDMX). TikTok: la API sigue sin auditoría → archivos listos en `shorts/` para subir manual.

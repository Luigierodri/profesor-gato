# -*- coding: utf-8 -*-
"""Arma metadata.json (título, descripción con CAPÍTULOS REALES de render/timeline.json, tags, shorts y su calendario)."""
import json
from pathlib import Path

BASE = Path(__file__).parent
tl = json.loads((BASE / "render" / "timeline.json").read_text(encoding="utf-8"))
caps = "\n".join(f"{c['ts']} {c['titulo']}" for c in tl["capitulos"])

TITULOS = [
    "MATE vs CAFÉ: la MATEÍNA no existe (y otros 7 golpes)",   # ELEGIDO
    "MATE vs CAFÉ: la pelea DEFINITIVA con datos reales",
    "¿CAFÉ o MATE? Los pusimos a PELEAR 8 rounds ☕🧉",
    "MATE vs CAFÉ: ¿cuál es MEJOR? (la respuesta te va a molestar)",
    "Pusimos a PELEAR al CAFÉ contra el MATE… y nadie ganó",
]

DESC = f"""¿Mate o café? La "mateína" no existe: es cafeína. Y una sesión larga de mate puede sumar casi lo mismo que tres tazas de café. ☕🧉
El Profesor Gato (team café) y Bastet (team yerba mate) pelean 8 rounds con datos reales: historia, producción, precio, cafeína, adicción y economía.

En este video:
• Los dos fueron PROHIBIDOS: La Meca 1511, Suecia 5 veces… y Hernandarias contra la yerba en 1616
• Quién produce más: Brasil, Vietnam, Colombia vs Argentina, Brasil y Paraguay (y por qué Siria compra la yerba argentina)
• Cuánto cuesta una taza en Bogotá, Ciudad de México y Buenos Aires vs una ronda de mate
• Cafeína real por taza y por sesión de mate, límites de la EFSA y lo que dice la OMS de las bebidas muy calientes
• La abstinencia de cafeína y el ritual del mate
• Economía: lo que deja el café y la yerba… y lo poco que le llega al que cosecha
• ¿Cuál es más rico? Votos en kilos: Finlandia vs Uruguay

Capítulos:
{caps}

Fuentes principales (todas en la lista completa del proyecto):
• USDA FAS, Coffee: World Markets and Trade (jul 2026): https://apps.fas.usda.gov/psdonline/circulars/2026/07/coffee.pdf
• ICO / Fairtrade / UNCTAD (productores de café): https://fairtrade.net/coffee.html
• INYM vía Diario de Cuyo (yerba 2025): https://www.diariodecuyo.com.ar/argentina/record-historico-la-yerba-mate-alcanzo-su-mayor-nivel-de-exportacion-en-2025-1828546.html
• Cafeína café vs mate (MDPI Beverages): https://mdpi-res.com/d_attachment/beverages/beverages-12-00112/article_deploy/beverages-12-00112.pdf
• Heck & De Mejia 2007, J Food Sci (mateína = cafeína): https://pubmed.ncbi.nlm.nih.gov/18034743/
• EFSA, seguridad de la cafeína (2015): https://efsa.europa.eu/en/efsajournal/pub/4102
• IARC/OMS, bebidas muy calientes (2016): https://www.paho.org/en/news/15-6-2016-iarc-monographs-evaluate-drinking-coffee-mate-and-very-hot-beverages
• Poole et al., BMJ 2017 (café y salud, observacional): https://pubmed.ncbi.nlm.nih.gov/29167102/
• Juliano & Griffiths 2004 (abstinencia de cafeína): https://pubmed.ncbi.nlm.nih.gov/15448977/
• CEPA vía BAE Negocios (lo que recibe el productor de yerba): https://www.baenegocios.com/amp/crisis-yerbatera-los-productores-reciben-solo-el-11-del-precio-final/
• Precio de la taza en LatAm (iProfesional): https://www.iprofesional.com/economia/422572-argentina-tiene-cafe-mas-caro-de-america-latina
• Bunn et al. 2015, Climatic Change (clima y café): https://econpapers.repec.org/RePEc:spr:climat:v:129:y:2015:i:1:p:89-101

Este video es informativo y no reemplaza consejo médico.

¿Team café o team mate? Te leo en los comentarios 👇

#MateVsCafe #YerbaMate #Cafe #Cafeina #ProfesorGato"""

TAGS = ["mate vs cafe", "cafe vs mate", "yerba mate", "mate", "café", "cafeína", "mateína", "mateina es cafeina",
        "cuánta cafeína tiene el mate", "precio del café", "economía del café", "yerba mate argentina", "café colombiano",
        "Uruguay mate", "abstinencia de cafeína", "historia del café", "historia del mate", "Profesor Gato", "Bastet",
        "coffee vs yerba mate", "yerba mate caffeine", "coffee economics", "economía", "datos curiosos"]

COMENTARIO = ("☕🧉 ¿TEAM CAFÉ o TEAM MATE? Vota aquí abajo.\n\n"
              "Dato extra que no entró en el video: Uruguay casi no cultiva yerba y aun así en 2016 fue el PRIMER "
              "importador del mundo: unos 31 millones de kilos, casi todo de Brasil (Museo Nacional de Antropología de Uruguay).")

# Calendario: largo hoy (lun 30 nov) al aprobar; S1 hoy +3 h aprox; resto lun/mié/vie 13:00 MX (19:00 UTC).
SH = [
 ("S1", "La MATEÍNA no existe 🧉☕ #Shorts", "2026-12-01T01:00:00Z",
  "La \"mateína\" es cafeína, la misma molécula. Y una sesión larga de mate puede sumar casi lo mismo que tres cafés."),
 ("S2", "¿Cuánto cuesta un MATE vs un CAFÉ? 💸 #Shorts", "2026-12-02T19:00:00Z",
  "Una taza en un bar de Buenos Aires: ~3,5 USD. Una ronda de mate: ~5 centavos por persona. Hicimos las cuentas."),
 ("S3", "¿Qué pasa si DEJAS el café? 😵 #Shorts", "2026-12-04T19:00:00Z",
  "La abstinencia de cafeína es real: empieza a las 12–24 h y puede durar hasta 9 días. Y con el mate pasa igual."),
 ("S4", "¿CAFÉ o MATE? Los votos en kilos 🗳️ #Shorts", "2026-12-07T19:00:00Z",
  "Finlandia toma ~12 kg de café por persona al año. Uruguay, ~10 kg de yerba. ¿Quién gana?"),
 ("S5", "¿Cuánto gana el que COSECHA tu café? #Shorts", "2026-12-09T19:00:00Z",
  "Al caficultor le llega entre el 5 y el 15 % de lo que pagas. Al productor de yerba, cerca del 11 %."),
]

meta = {
    "proyecto": "Mate vs Café (largo debate Gato vs Bastet)",
    "fecha": "2026-11-30",
    "titulos_opciones": TITULOS,
    "largo": {
        "archivo": "render/mate_vs_cafe_FINAL.mp4", "srt": "render/mate_vs_cafe.es.srt", "miniatura": "miniaturas/miniatura_A.jpg",
        "miniaturas_alternativas": ["miniaturas/miniatura_B.jpg", "miniaturas/miniatura_C.jpg"],
        "titulo": TITULOS[0], "descripcion": DESC, "tags": TAGS, "categoria": "27 (Educación)", "idioma": "es",
        "capitulos": tl["capitulos"], "duracion_seg": round(tl["total"], 1),
        "playlist": "Economía de todos los días · Profesor Gato",
        "playlist_desc": "Lo que pagas todos los días, explicado con datos: café, mate, comida, remesas y más.",
        "comentario_fijado": COMENTARIO,
    },
    "shorts": [{"id": k, "archivo": f"shorts/short_{k}.mp4", "titulo": t, "publish_at_utc": when,
                "descripcion": f"{d}\n\n🎬 La pelea COMPLETA (8 rounds, con datos y fuentes): {{URL_LARGO}}\n\n#Shorts #MateVsCafe #YerbaMate #Cafe #ProfesorGato",
                "comentario": "🎬 Pelea completa aquí 👉 {URL_LARGO}\n¿Team café o team mate? 👇",
                "tags": ["Shorts", "mate", "café", "yerba mate", "cafeína", "Profesor Gato", "mate vs cafe"]}
               for k, t, when, d in SH],
}
(BASE / "metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
print(caps)
print(len(meta["largo"]["descripcion"]), "chars desc")

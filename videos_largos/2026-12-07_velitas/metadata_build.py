# -*- coding: utf-8 -*-
"""metadata.json del largo Velitas con CAPÍTULOS REALES (render/timeline.json)."""
import json
from pathlib import Path

BASE = Path(__file__).parent
tl = json.loads((BASE / "render" / "timeline.json").read_text(encoding="utf-8"))
caps = "\n".join(f"{c['ts']} {c['titulo']}" for c in tl["capitulos"])

TITULOS = [
    "¿Por qué COLOMBIA prende VELITAS? La noche que ROMA no durmió",   # ELEGIDO
    "El 7 de diciembre NO es colombiano (y casi nadie lo sabe)",
    "¿Por qué prendemos VELITAS el 7 de diciembre? La historia REAL",
    "Una PELEA de 600 AÑOS terminó en tus VELITAS",
    "La noche de las VELITAS: de Roma 1854 a tu andén",
]

DESC = f"""¿Por qué el 7 de diciembre medio país se sienta en el andén a prender velitas? La respuesta empieza en Roma, la noche del 7 de diciembre de 1854… y en una pelea de casi 600 años. 🕯️🇨🇴
El Profesor Gato y Bastet te cuentan todo: el dogma de la Inmaculada, franciscanos contra dominicos, Sevilla 1613, por qué una VELA (y la química de Faraday), el primer bombillo eléctrico de Bogotá —que se probó justo un 7 de diciembre—, la Gritería de Nicaragua, la Quema del Diablo en Guatemala, Panamá, Caacupé, Lyon, Quimbaya, Villa de Leyva, los alumbrados de Medellín, cuánta plata mueve la noche… y la parte oscura: la pólvora.

Capítulos:
{caps}

Lo que vas a aprender:
• Qué se celebra de verdad el 7 de diciembre (no es Navidad)
• La pelea de siglos detrás del dogma de 1854
• Por qué una vela y no otra cosa (y por qué en el ecuador diciembre NO es la noche más larga)
• Cómo se vive la misma noche en Nicaragua, Guatemala, Panamá, Paraguay, Roma y Francia
• Cuántas velas se venden en Colombia y cuánto se mueve ese puente
• Los quemados con pólvora: los números del INS

Fuentes principales:
• Wikipedia — Day of the Little Candles: https://en.wikipedia.org/wiki/Day_of_the_Little_Candles
• Semana — por qué se celebra el Día de Velitas: https://www.semana.com/cultura/articulo/por-que-se-celebra-el-dia-de-velitas/549786
• El Colombiano — origen de las velitas: https://www.elcolombiano.com/tendencias/por-que-se-celebra-el-dia-de-las-velitas-AI19556363
• Dialnet — la controversia inmaculista: https://dialnet.unirioja.es/descarga/articulo/3040084.pdf
• Royal Society of Chemistry — Faraday y la vela: https://edu.rsc.org/feature/the-chemistry-of-candles/3007566.article
• Turismo Roma — Columna de la Inmaculada: https://www.turismoroma.it/it/luoghi/colonna-dellimmacolata
• La Prensa (Nicaragua) — La Gritería: https://www.laprensani.com/2021/12/07/opinion/2920079-164-anos-de-la-griteria
• Prensa Libre — Quema del Diablo: https://www.prensalibre.com/guatemala/comunitario/cuando-es-la-quema-del-diablo-en-guatemala/
• Hérodote — Lyon, 8 de diciembre de 1852: https://www.herodote.net/almanach-ID-3212.php
• Radio Nacional — Quimbaya: https://radionacional.co/cultura/tradiciones/dia-de-velitas-el-festival-de-velas-y-faroles-de-quimbaya-quindio
• Alcaldía de Medellín — alumbrados: https://www.medellin.gov.co/es/sala-de-prensa/noticias/con-ocho-millones-de-bombillas-led-epm-encendio-los-alumbrados-en-navidad-medellin-te-quiere/
• La República — velas en diciembre: https://www.larepublica.co/empresas/durante-la-temporada-decembrina-en-el-pais-se-venden-mas-de-240-millones-de-velas-4013940
• Museo de Bogotá — alumbrado de la capital: https://bogota.gov.co/mi-ciudad/bogota-en-historias/historia-de-la-capital-vista-desde-un-recorrido-por-el-museo-de-bogota
• Ley 670 de 2001: https://www.funcionpublica.gov.co/eva/gestornormativo/norma.php?i=4160

Si vas a usar pólvora: no se la des a niños. Ninguna tradición vale una mano.

¿Cómo celebras tú las velitas? ¿De qué color las prendes? Te leo 👇

#DiaDeVelitas #Velitas #Colombia #7DeDiciembre #ProfesorGato"""

TAGS = ["día de las velitas", "velitas", "7 de diciembre", "noche de velitas", "por qué se prenden velitas", "inmaculada concepción",
        "colombia", "navidad en colombia", "la gritería", "quema del diablo", "fête des lumières", "lyon", "quimbaya festival de velas",
        "alumbrados medellín", "villa de leyva festival de luces", "pólvora", "quemados por pólvora", "Profesor Gato",
        "historia de colombia", "tradiciones colombianas", "day of the little candles"]

COMENTARIO = ("🕯️ ¿Cómo celebras tú las velitas? ¿En el andén, en la ventana, con natilla? ¿De qué color las prendes?\n\n"
              "Dato extra: el primer ensayo de luz eléctrica en Bogotá fue la noche del 7 de diciembre de 1889. "
              "La ciudad estrenó bombillo la misma noche de las velas. Fuente: Museo de Bogotá.")

# Calendario PROPUESTO (se publica SOLO tras la revisión de Luigi). Evita las horas de los shorts de Mate y Navidad.
SH = [
 ("S2", "El 1er BOMBILLO de Bogotá se prendió… ¿un 7 de diciembre? 💡 #Shorts", "2026-12-05T23:00:00Z",
  "La noche del 7 de diciembre de 1889 se probó la luz eléctrica en Bogotá. La misma noche de las velitas."),
 ("S4", "LYON también prende VELITAS 🇫🇷🕯️ #Shorts", "2026-12-06T17:00:00Z",
  "En 1852 Lyon llenó sus ventanas de velas por la Virgen. Hoy son 4 noches y más de 2 millones de visitantes."),
 ("S1", "¿Por qué prendemos VELITAS? 🕯️ #Shorts", "2026-12-07T15:00:00Z",
  "Todo empezó en Roma, la noche del 7 de diciembre de 1854."),
 ("S3", "¿QUIÉN CAUSA TANTA ALEGRÍA? 🇳🇮 #Shorts", "2026-12-07T23:00:00Z",
  "La Gritería de Nicaragua: la misma noche, otro país, otra forma de celebrarla."),
 ("S5", "El lado OSCURO de VELITAS 💥 #Shorts", "2026-12-08T23:00:00Z",
  "Los quemados por pólvora se disparan en una sola noche. Los números del INS."),
]

meta = {
    "proyecto": "La noche de las velitas (largo Velitas)", "fecha": "2026-12-07", "titulos_opciones": TITULOS,
    "largo": {
        "archivo": "render/velitas_FINAL.mp4", "srt": "render/velitas.es.srt", "publish_at_utc": "2026-12-04T18:00:00Z", "miniatura": "miniaturas/miniatura_D.jpg",
        "miniaturas_alternativas": ["miniaturas/miniatura_A.jpg", "miniaturas/miniatura_E.jpg", "miniaturas/miniatura_B.jpg", "miniaturas/miniatura_C.jpg"],
        "titulo": TITULOS[0], "descripcion": DESC, "tags": TAGS, "categoria": "27 (Educación)", "idioma": "es",
        "capitulos": tl["capitulos"], "duracion_seg": round(tl["total"], 1),
        "playlist": "Historias del mundo · Profesor Gato",
        "playlist_desc": "Viajes por la historia con datos: de dónde vienen las fiestas, las costumbres y lo que hoy damos por normal.",
        "comentario_fijado": COMENTARIO,
    },
    "shorts": [{"id": k, "archivo": f"shorts/short_{k}.mp4", "titulo": t, "publish_at_utc": when,
                "descripcion": f"{d}\n\n🎬 La historia COMPLETA de las velitas (con fuentes): {{URL_LARGO}}\n\n#Shorts #Velitas #Colombia #ProfesorGato",
                "comentario": "🎬 Video completo aquí 👉 {URL_LARGO}\n¿Cómo se celebra en tu país? 👇",
                "tags": ["Shorts", "velitas", "día de las velitas", "7 de diciembre", "colombia", "Profesor Gato"]}
               for k, t, when, d in SH],
}
(BASE / "metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
print(caps)
print(len(DESC), "chars desc", len(TITULOS[0]), "chars título")

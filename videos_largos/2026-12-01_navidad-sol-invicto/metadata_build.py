# -*- coding: utf-8 -*-
"""metadata.json del largo Navidad / Sol Invicto con CAPÍTULOS REALES (render/timeline.json)."""
import json
from pathlib import Path

BASE = Path(__file__).parent
tl = json.loads((BASE / "render" / "timeline.json").read_text(encoding="utf-8"))
caps = "\n".join(f"{c['ts']} {c['titulo']}" for c in tl["capitulos"])

TITULOS = [
    "¿La NAVIDAD es ROBADA? Del SOL INVICTO a tu AGUINALDO",   # ELEGIDO
    "¿Por qué TODO el mundo hace FIESTA en diciembre?",
    "La NAVIDAD no empezó con Santa: 5.000 años de fiestas",
    "Sol Invicto, Janucá y Navidad: la historia que NO te contaron",
    "PROHIBIERON la Navidad (y otras cosas de diciembre que no sabías)",
]

DESC = f"""¿La Navidad es robada? En Roma, en el año 354, el MISMO calendario marcaba el 25 de diciembre como "nacimiento del Invicto"… y como el día en que nació Cristo. 🎄☀️🕎
El Profesor Gato te lleva en un viaje de 5.000 años: Newgrange, Saturnalia, el Sol Invicto, Janucá, el Yule vikingo, los puritanos que PROHIBIERON la Navidad, Dickens, el verdadero origen de Santa Claus, el Inti Raymi del sur, las posadas, la novena, el panetón… y tu aguinaldo.

Capítulos:
{caps}

Lo que vas a aprender:
• Por qué casi todas las culturas hacen fiesta en la noche más larga (y por qué en el sur es en junio)
• Las dos teorías reales sobre el 25 de diciembre (sin mitos de redes)
• Janucá: qué celebra de verdad y por qué cambia de fecha
• Coca-Cola NO inventó a Santa ni su traje rojo
• Cómo se celebra en México, Colombia, Venezuela, Perú, Argentina y más
• El negocio de diciembre: el billón de dólares de EE.UU., el aguinaldo y las remesas

Fuentes principales:
• Chronograph of 354: https://en.wikipedia.org/wiki/Chronograph_of_354
• Nothaft (Oxford) — teoría del cálculo: https://www.history.ox.ac.uk/node/251041
• National Geographic — Saturnalia y Sol Invicto: https://www.nationalgeographic.com/history/article/christmas-jesus-birthday-ancient-rome-saturnalia-sol-invictus
• Encyclopaedia Romana (U. Chicago) — Saturnalia: https://penelope.uchicago.edu/encyclopaedia_romana/calendar/saturnalia.html
• Britannica — Janucá: https://www.britannica.com/topic/Hanukkah
• Newgrange (Nature 1989): https://ui.adsabs.harvard.edu/abs/1989Natur.337..343R/abstract
• UNESCO — Yalda: https://ich.unesco.org/en/RL/yalda-chella-01877
• History.com — la Navidad prohibida en Massachusetts: https://www.history.com/news/when-massachusetts-banned-christmas
• Library of Congress — Dickens 1843: https://blogs.loc.gov/loc/2015/12/highlighting-the-holidays-a-tale-of-two-publishings/
• Coca-Cola FAQ — ¿inventó a Santa?: https://www.coca-cola.com/gb/en/about-us/faq/did-coca-cola-create-santa-claus-0
• Inti Raymi: https://en.wikipedia.org/wiki/Inti_Raymi
• NRF — ventas de fin de año 2025: https://nrf.com/media-center/press-releases/nrf-expects-holiday-sales-to-surpass-1-trillion-for-the-first-time-in-2025
• Bloomberg Línea — aguinaldos en LatAm: https://www.bloomberglinea.com/latinoamerica/cuanto-y-cuando-pagan-los-aguinaldos-o-primas-en-los-paises-de-latam/

¿Cómo se celebra diciembre en tu país? Te leo en los comentarios 👇

#Navidad #SolInvicto #Januca #HistoriaDeLaNavidad #ProfesorGato"""

TAGS = ["historia de la navidad", "navidad robada", "sol invicto", "sol invictus", "saturnalia", "janucá", "hanukkah", "25 de diciembre",
        "origen de la navidad", "santa claus origen", "coca cola santa claus", "inti raymi", "solsticio de invierno", "yule",
        "posadas", "novena de aguinaldos", "aguinaldo", "navidad en latinoamérica", "Profesor Gato", "history of christmas",
        "why december 25", "economía de la navidad"]

COMENTARIO = ("🎄🕎☀️ ¿Cómo se celebra diciembre en tu país? ¿Y cuál tradición te parece la más rara?\n\n"
              "Dato extra que no entró: en Etiopía y en Egipto, la Navidad es feriado el 7 de ENERO (calendario juliano). "
              "Así que en el mundo hay Navidad dos veces. Fuente: timeanddate.")

# Calendario de shorts: sin chocar con los de Mate vs Café (2, 4, 7 y 9 dic) → 2 dic 17:00 CDMX (4 h después del short del mate) y 3, 5, 8, 10 dic 13:00 CDMX
SH = [
 ("S1", "¿La NAVIDAD es ROBADA? 🎄☀️ #Shorts", "2026-12-02T23:00:00Z",
  "En Roma, el mismo calendario del año 354 marca el 25 de diciembre como nacimiento del Invicto… y de Cristo. ¿Copia o cálculo? Hay dos teorías."),
 ("S2", "PROHIBIERON la Navidad 🚫🎄 #Shorts", "2026-12-03T19:00:00Z",
  "En 1647 Inglaterra prohibió la Navidad, y en Massachusetts celebrarla costaba una multa de 5 chelines."),
 ("S3", "¿COCA-COLA inventó a SANTA? 🎅 #Shorts", "2026-12-05T19:00:00Z",
  "San Nicolás, Sinterklaas, Thomas Nast… y el mito del traje rojo de Coca-Cola."),
 ("S4", "Navidad en VERANO ☀️🎄 #Shorts", "2026-12-08T19:00:00Z",
  "En el sur, diciembre es verano. Y los incas celebraban el regreso del sol en junio: el Inti Raymi."),
 ("S5", "¿Y tu AGUINALDO? 💸 #Shorts", "2026-12-10T19:00:00Z",
  "México, Colombia, Argentina y Brasil pagan salario extra en diciembre… y luego llega la cuesta de enero."),
]

meta = {
    "proyecto": "Del Sol Invicto a tu aguinaldo (largo Navidad)", "fecha": "2026-12-01", "titulos_opciones": TITULOS,
    "largo": {
        "archivo": "render/navidad_FINAL.mp4", "srt": "render/navidad_sol_invicto.es.srt", "miniatura": "miniaturas/miniatura_A.jpg",
        "miniaturas_alternativas": ["miniaturas/miniatura_B.jpg", "miniaturas/miniatura_C.jpg"],
        "titulo": TITULOS[0], "descripcion": DESC, "tags": TAGS, "categoria": "27 (Educación)", "idioma": "es",
        "capitulos": tl["capitulos"], "duracion_seg": round(tl["total"], 1),
        "playlist": "Historias del mundo · Profesor Gato",
        "playlist_desc": "Viajes por la historia con datos: de dónde vienen las fiestas, las costumbres y lo que hoy damos por normal.",
        "comentario_fijado": COMENTARIO,
    },
    "shorts": [{"id": k, "archivo": f"shorts/short_{k}.mp4", "titulo": t, "publish_at_utc": when,
                "descripcion": f"{d}\n\n🎬 El viaje COMPLETO (5.000 años de fiestas, con fuentes): {{URL_LARGO}}\n\n#Shorts #Navidad #Historia #ProfesorGato",
                "comentario": "🎬 Video completo aquí 👉 {URL_LARGO}\n¿Cómo se celebra en tu país? 👇",
                "tags": ["Shorts", "navidad", "historia", "sol invicto", "janucá", "Profesor Gato"]}
               for k, t, when, d in SH],
}
(BASE / "metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
print(caps)
print(len(DESC), "chars desc", len(TITULOS[0]), "chars título")

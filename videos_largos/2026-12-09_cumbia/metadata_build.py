# -*- coding: utf-8 -*-
"""metadata.json del largo LA CUMBIA con CAPÍTULOS REALES (render/timeline.json)."""
import json
from pathlib import Path

BASE = Path(__file__).parent
tl = json.loads((BASE / "render" / "timeline.json").read_text(encoding="utf-8"))
caps = "\n".join(f"{c['ts']} {c['titulo']}" for c in tl["capitulos"])

TITULOS = [
    "La CUMBIA no es MEXICANA (ni ARGENTINA)… ¿quién ganó la carrera?",   # ELEGIDO
    "¿De QUIÉN es la CUMBIA? La carrera que COLOMBIA empezó y TODOS quieren ganar",
    "La cumbia COLOMBIANA más famosa de Europa… la escribió un PERUANO",
    "COLOMBIA vs MÉXICO vs ARGENTINA vs PERÚ: ¿de quién es la CUMBIA?",
]

DESC = f"""La cumbia no es mexicana. Tampoco es argentina. Y "La Colegiala", la cumbia "colombiana" que pegó en Francia con un comercial de café… la escribió un peruano. 🏁🎶
El Profesor Gato narra la carrera de relevos de la cumbia y Bastet reporta desde los pits: nace en el río Magdalena, Lucho Bermúdez la mete a los salones, Argentina la aprende en una boda de 1955, Perú le pone guitarra eléctrica, Chile arma su sonora, México la vuelve récord en YouTube y Argentina la convierte en santa. ¿Quién ganó?

Capítulos:
{caps}

Lo que vas a aprender:
• De dónde viene la cumbia de verdad (indígena + africana + española)
• Por qué en la cumbia tradicional la mujer baila con velas en la mano
• Cómo llegó a Argentina, Perú, Chile y México
• La historia real de La Colegiala, La pollera colorá y No se va
• Los sonideros, Los Ángeles Azules, Gilda y la cumbia villera

Fuentes principales:
• Wikipedia — Cumbia (Colombia): https://en.wikipedia.org/wiki/Cumbia_(Colombia)
• El Heraldo — la cumbia, patrimonio de la Nación: https://www.elheraldo.co/cultura/la-cumbia-es-declarada-patrimonio-cultural-de-la-nacion-947227
• La República — declaratoria de patrimonio: https://www.larepublica.co/ocio/declaran-a-la-cumbia-del-caribe-colombiano-como-patrimonio-cultural-de-la-nacion-3470967
• Canal Trece — La pollera colorá: https://canaltrece.com.co/noticias/la-historia-de-la-pollera-colora-el-himno-no-oficial-del-sabor-colombiano/
• Radio Nacional — La Sonora Dinamita: https://www.radionacional.co/cultura/quince-anos-sin-lucho-argain
• El Litoral — Los Wawancó y el Día de la Cumbia: https://www.ellitoral.com/politica/impulsan-establecer-dia-nacional-cumbia-65-anos-primer-show-wawanco_0_SVi8CSrpGI.amp.html
• El Peruano — hitos de la cumbia peruana: https://elperuano.pe/noticia/130879-hitos-y-paradojas-de-la-historia-de-la-cumbia-peruana
• Wikipedia — La Colegiala: https://en.wikipedia.org/wiki/La_Colegiala
• La Tercera — cumbia a la chilena: https://www.latercera.com/noticia/cumbia-a-la-chilena/
• Chilango — historia de los sonideros: https://www.chilango.com/que-hacer/musica/historia-de-los-sonideros-cultura-cdmx/
• UnoTV — Los Ángeles Azules, 2.000 millones: https://www.unotv.com/entretenimiento/angeles-azules-rompen-record-de-vistas-con-el-video-nunca-es-suficiente-en-youtube/
• Billboard — Grupo Frontera: https://www.billboard.com/espanol/musica/en-ascenso-grupo-frontera-1235190889
• La Capital — Santa Gilda: https://www.lacapital.com.ar/zoom/santa-gilda-la-historia-la-cantante-popular-la-que-hoy-le-adjudican-milagros-n10029848.html
• Wikipedia — Cumbia villera: https://en.wikipedia.org/wiki/Cumbia_villera

La música de este video es original (no usamos grabaciones de los artistas mencionados).

¿Desde qué país nos ves y cuál es LA cumbia de tu país? Te leo 👇

#Cumbia #Colombia #Mexico #Argentina #Peru #ProfesorGato"""

TAGS = ["cumbia", "historia de la cumbia", "origen de la cumbia", "de dónde es la cumbia", "cumbia colombiana", "cumbia mexicana",
        "cumbia argentina", "cumbia peruana", "cumbia chilena", "chicha", "cumbia villera", "la colegiala", "la pollera colorá",
        "los ángeles azules", "sonideros", "gilda", "sonora dinamita", "lucho bermúdez", "Profesor Gato", "música latina",
        "historia de la música latina"]

COMENTARIO = ("🏁 ¿Desde qué país nos ves y cuál es LA cumbia de tu país? Tienen que defender a su corredor 👇\n\n"
              "Dato extra: en la cumbia tradicional del Caribe colombiano la mujer baila con un manojo de velas encendidas en la mano. "
              "Fuente: Wikipedia · El Heraldo.")

# Calendario: largo mié 9 dic 18:00 CDMX; shorts uno por día después (no pisa el último short de Velitas, 8 dic).
SH = [
 ("S1", "La CUMBIA no es MEXICANA 🏁 #Shorts", "2026-12-10T23:00:00Z",
  "Y la cumbia 'colombiana' que pegó en Francia… la escribió un peruano."),
 ("S2", "ARGENTINA aprendió CUMBIA en una BODA 💍 #Shorts", "2026-12-11T23:00:00Z",
  "La Plata, 1955: unos estudiantes de medicina extranjeros tocan cumbia en una boda."),
 ("S3", "¿Cómo llegó la CUMBIA a MÉXICO? 🔊 #Shorts", "2026-12-12T17:00:00Z",
  "Los sonideros, Tepito y una orquesta de Cartagena que se quedó a vivir en México."),
 ("S4", "La SANTA de la CUMBIA 🕯️ #Shorts", "2026-12-13T17:00:00Z",
  "Gilda: de maestra jardinera a santa popular."),
 ("S5", "Los RÉCORDS de la CUMBIA MEXICANA 📈 #Shorts", "2026-12-14T23:00:00Z",
  "2.000 millones de vistas y una canción colombiana que México volvió cumbia norteña."),
]

meta = {
    "proyecto": "La cumbia: la carrera de relevos", "fecha": "2026-12-09", "titulos_opciones": TITULOS,
    "largo": {
        "archivo": "render/cumbia_FINAL.mp4", "srt": "render/cumbia.es.srt", "publish_at_utc": "2026-12-10T00:00:00Z", "miniatura": "miniaturas/miniatura_A.jpg",
        "miniaturas_alternativas": ["miniaturas/miniatura_B.jpg", "miniaturas/miniatura_C.jpg"],
        "titulo": TITULOS[0], "descripcion": DESC, "tags": TAGS, "categoria": "27 (Educación)", "idioma": "es",
        "capitulos": tl["capitulos"], "duracion_seg": round(tl["total"], 1),
        "playlist": "Historias del mundo · Profesor Gato",
        "playlist_desc": "Viajes por la historia con datos: de dónde vienen las fiestas, las costumbres y lo que hoy damos por normal.",
        "comentario_fijado": COMENTARIO,
    },
    "shorts": [{"id": k, "archivo": f"shorts/short_{k}.mp4", "titulo": t, "publish_at_utc": when,
                "descripcion": f"{d}\n\n🎬 La carrera COMPLETA de la cumbia (con fuentes): {{URL_LARGO}}\n\n#Shorts #Cumbia #ProfesorGato",
                "comentario": "🎬 Video completo aquí 👉 {URL_LARGO}\n¿Cuál es LA cumbia de tu país? 👇",
                "tags": ["Shorts", "cumbia", "historia de la cumbia", "Profesor Gato"]}
               for k, t, when, d in SH],
}
(BASE / "metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
print(caps)
print(len(DESC), "chars desc", len(TITULOS[0]), "chars título")

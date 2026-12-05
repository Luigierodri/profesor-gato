# -*- coding: utf-8 -*-
"""GUION v1 — "LA CUMBIA: la carrera de relevos" (formato CARRERA estilo videojuego).
Gato = comentarista de la carrera · Bastet = reportera de pits · locutor = voz del circuito.
Visuales: D() cabina de transmisión · P(orden, msg) pista con los carritos por posición · R(n, nombre) pantalla de VUELTA
· IMG/H/G como en el debate · {"t":"titulo"} semáforo + título · {"t":"podio"} foto-finish · {"t":"endscreen"}.
python guion_data.py → guion.json + GUION.md"""
import json, re
from pathlib import Path

H = lambda clip, **k: {"t": "hero", "clip": clip, **k}
D = lambda **k: {"t": "duelo", **k}
IMG = lambda img, mov="zoom_in", **k: {"t": "img", "img": img, "mov": mov, **k}
G = lambda **spec: {"t": "grafica", "spec": spec}
R = lambda n, nombre: {"t": "round", "n": n, "nombre": nombre}
P = lambda orden, msg, foco=None: {"t": "carrera", "orden": orden, "msg": msg, "foco": foco}

S = []
def seg(ronda, quien, pose, texto, visual, fuentes=(), sfx=None):
    S.append({"ronda": ronda, "quien": quien, "pose": pose, "texto": texto,
              "visual": visual, "fuentes": list(fuentes), "sfx": sfx})

# ── HOOK ──────────────────────────────────────────────────────────────────
seg("HOOK", "gato", "revela", "La cumbia no es mexicana. Tampoco es argentina.", H("hero_01_salida"), ["C01"], sfx="punch")
seg("HOOK", "gato", "senala", "Y esa cumbia colombiana que se volvió un éxito en Francia gracias a un comercial de café… la escribió un peruano.", IMG("h_colegiala_francia", "zoom_in"), ["C08"])
seg("HOOK", "bastet", "indignada", "[shocked] ¿Cómo así? ¿Entonces de quién es la cumbia?", D())
seg("HOOK", "gato", "explica", "De todos. Pero alguien tuvo que arrancar la carrera. Y hoy vamos a ver quién la ganó.", D())
seg("HOOK", "locutor", None, "¡Gran Premio de la Cumbia! ¡Pilotos, a sus puestos!", {"t": "titulo"}, sfx="motor")
seg("HOOK", "gato", "explica", "Esto es una carrera de relevos. La estafeta es la cumbia, y cada país que la recibe la hace correr a su manera.", P(["CO"], "LA ESTAFETA: LA CUMBIA", foco="CO"))
seg("HOOK", "bastet", "eureka", "[excited] Y yo voy a estar en los pits, preguntando lo que nadie pregunta.", D())
seg("HOOK", "gato", "senala", "Soy el Profesor Gato. Agárrense, que arrancamos.", D())

# ── VUELTA 1: LA SALIDA ───────────────────────────────────────────────────
seg("V1 Salida", "locutor", None, "¡Vuelta uno! ¡La salida!", R(1, "LA SALIDA"), sfx="bell")
seg("V1 Salida", "gato", "explica", "Primera vuelta, y en la pista hay un solo corredor: el Caribe colombiano, a orillas del río Magdalena.", H("hero_02_rio_magdalena"), ["C01"])
seg("V1 Salida", "gato", "explica", "La cumbia nace de una mezcla de tres mundos. Los indígenas ponen la gaita y la caña de millo, que son flautas.", IMG("v1_gaitas", "zoom_in"), ["C01", "C02"])
seg("V1 Salida", "gato", "explica", "Los africanos que llegaron esclavizados ponen los tambores. Y los españoles ponen el vestido y las coplas.", IMG("v1_tambores", "pan_right"), ["C01", "C02"])
seg("V1 Salida", "bastet", "pregunta", "¿Y en qué pueblo exacto nació? Porque en Barranquilla me dijeron que allá.", D())
seg("V1 Salida", "gato", "piensa", "Ahí empieza la pelea. Mompox, El Banco, Cartagena y otros pueblos del río dicen que son la cuna. No hay un solo ganador.", IMG("mapa_magdalena", "zoom_in"), ["C01"])
seg("V1 Salida", "gato", "explica", "Hasta la palabra es un misterio. Muchos la conectan con cumbé, un baile de origen africano. Pero no hay acuerdo.", IMG("v1_ronda_velas", "zoom_in"), ["C01"])
seg("V1 Salida", "bastet", "senala", "[laughs] O sea que la carrera arranca y ya hay discusión en la línea de salida.", D())
seg("V1 Salida", "gato", "revela", "Y un detalle que les va a gustar a los que vieron el video de las velitas. En la cumbia tradicional se baila en rueda, y la mujer lleva en la mano un manojo de velas encendidas.", IMG("v1_ronda_velas", "pan_left"), ["C17"])
seg("V1 Salida", "gato", "explica", "El hombre la persigue, la corteja, y ella lo mantiene a raya con las velas. Es un juego de conquista que se baila en círculo.", H("hero_09_rueda_velas"), ["C17"])
seg("V1 Salida", "locutor", None, "¡Colombia toma la salida sola!", P(["CO"], "COLOMBIA, SOLA EN LA PISTA", foco="CO"), sfx="motor")

# ── VUELTA 2: COLOMBIA ACELERA ────────────────────────────────────────────
seg("V2 Colombia", "locutor", None, "¡Vuelta dos! ¡Del río al salón!", R(2, "DEL RÍO AL SALÓN"), sfx="bell")
seg("V2 Colombia", "gato", "explica", "Durante mucho tiempo, en las ciudades la cumbia se veía como música de pueblo. Hasta que llegó un clarinetista de la costa: Lucho Bermúdez.", IMG("v2_lucho_bigband", "zoom_in"), ["C03"])
seg("V2 Colombia", "gato", "revela", "Lucho le puso trajes de gala. La tocó con orquesta grande, de saxofones y trompetas, y la metió en los salones elegantes de Bogotá.", H("hero_03_bigband"), ["C03"])
seg("V2 Colombia", "gato", "explica", "Y en Cartagena, en mil novecientos treinta y cuatro, nace Discos Fuentes, que después se muda a Medellín. Esa disquera graba cumbia por montones y la manda al extranjero.", IMG("v2_discos_fuentes", "pan_left"), ["C03"])
seg("V2 Colombia", "bastet", "pregunta", "¿Y la canción? Dame una canción que todo el mundo conozca.", D())
seg("V2 Colombia", "gato", "senala", "La pollera colorá. La música la compuso el clarinetista Juan Madera en Barrancabermeja, en mil novecientos sesenta. La letra es de Wilson Choperena.", IMG("v2_pollera_colora", "zoom_in"), ["C04"])
seg("V2 Colombia", "gato", "piensa", "Y como toda buena cumbia, terminó en un pleito. Los dos reclamaron la canción, y en el año dos mil un tribunal dejó la música para uno y la letra para el otro.", IMG("v2_tribunal", "zoom_in"), ["C04"])
seg("V2 Colombia", "bastet", "asombrada", "[laughs] ¿Cuarenta años peleando por una pollera?", D())
seg("V2 Colombia", "gato", "explica", "Y del río sale otra joya. José Barros, de El Banco, escribe La piragua, sobre una canoa que recorría el Magdalena. Hoy en su pueblo se hace cada año el Festival Nacional de la Cumbia.", IMG("v2_piragua", "pan_right"), ["C18"])
seg("V2 Colombia", "gato", "explica", "Y en mil novecientos sesenta, en Cartagena, nace también la Sonora Dinamita. Guarda ese nombre, porque esa orquesta termina viviendo en otro país.", IMG("v2_sonora_dinamita", "pan_right"), ["C05"])
seg("V2 Colombia", "locutor", None, "¡Colombia acelera y saca ventaja!", P(["CO"], "COLOMBIA SACA VENTAJA", foco="CO"), sfx="motor")

# ── VUELTA 3: ARGENTINA ENTRA POR UNA BODA ────────────────────────────────
seg("V3 Boda", "locutor", None, "¡Vuelta tres! ¡Un corredor entra por la puerta de atrás!", R(3, "ENTRADA POR UNA BODA"), sfx="bell")
seg("V3 Boda", "gato", "revela", "Año mil novecientos cincuenta y cinco. Ciudad de La Plata, Argentina. Un grupo de estudiantes de medicina extranjeros toca en una boda.", H("hero_04_boda_laplata"), ["C06"])
seg("V3 Boda", "gato", "explica", "Eran de Colombia, de Perú, de Chile y de Costa Rica. Y lo que tocaron esa noche fue cumbia.", IMG("v3_estudiantes", "zoom_in"), ["C06"])
seg("V3 Boda", "gato", "senala", "De ahí sale Los Wawancó, que muchos señalan como la primera banda de cumbia de Argentina.", IMG("v3_wawanco", "pan_left"), ["C06"])
seg("V3 Boda", "bastet", "eureka", "[laughs] O sea que Argentina no aprendió cumbia en la radio. Se la enseñaron unos médicos en una boda.", D())
seg("V3 Boda", "gato", "explica", "Y los argentinos no lo olvidan: esa fecha de la boda hasta la proponen como Día Nacional de la Cumbia.", D(), ["C06"])
seg("V3 Boda", "locutor", None, "¡Argentina entra a la pista!", P(["CO", "AR"], "¡ENTRA ARGENTINA!", foco="AR"), sfx="motor")

# ── VUELTA 4: PERÚ Y LA GUITARRA ELÉCTRICA ────────────────────────────────
seg("V4 Peru", "locutor", None, "¡Vuelta cuatro! ¡Cambio de motor!", R(4, "CAMBIO DE MOTOR"), sfx="bell")
seg("V4 Peru", "gato", "explica", "A finales de los años sesenta, Perú hace algo que nadie había hecho. Le quita el acordeón y le pone guitarra eléctrica.", H("hero_05_chicha_selva"), ["C07"])
seg("V4 Peru", "gato", "explica", "Desde la selva salen Juaneco y su Combo, en Pucallpa, y Los Mirlos, en Moyobamba. En Lima arrancan Los Destellos.", IMG("v4_selva_banda", "pan_right"), ["C07"])
seg("V4 Peru", "gato", "revela", "Le meten pedales, distorsión y efectos de rock psicodélico. Así nace la cumbia amazónica, y después la chicha.", IMG("v4_pedales", "zoom_in"), ["C07"])
seg("V4 Peru", "gato", "explica", "Y en los ochenta llega la gran ola. Miles de personas de los Andes se mudan a Lima, y su música se mezcla con la cumbia. Así se arma la chicha.", IMG("v4_lima_migrantes", "pan_left"), ["C19"])
seg("V4 Peru", "gato", "senala", "Los Shapis, de Huancayo, agarran un huayno tradicional y lo vuelven cumbia: El aguajal. Llegaron a llenar un estadio en Lima.", IMG("v4_shapis_estadio", "zoom_in"), ["C19"])
seg("V4 Peru", "bastet", "pregunta", "Espera, espera. ¿Y lo del peruano que escribió la cumbia colombiana de Francia?", D())
seg("V4 Peru", "gato", "senala", "Ahí va. En mil novecientos setenta y cinco, Walter León, de la banda peruana Los Ilusionistas, compone La Colegiala.", IMG("v4_colegiala", "zoom_in"), ["C08"])
seg("V4 Peru", "gato", "explica", "Años después la graba un cantante colombiano, Rodolfo Aicardi, con su Típica. Una marca de café la usa en un comercial en la televisión de Francia…", IMG("h_colegiala_francia", "pan_left"), ["C08"])
seg("V4 Peru", "gato", "revela", "Y la canción sale como disco en Francia. Medio mundo se aprendió esa cumbia pensando que era colombiana.", D(), ["C08"])
seg("V4 Peru", "bastet", "eureka", "[laughs] Una canción peruana, con voz colombiana, vendida con café en Francia. Esto ya es un relevo de verdad.", D())
seg("V4 Peru", "locutor", None, "¡Perú adelanta a Argentina!", P(["CO", "PE", "AR"], "¡ADELANTAMIENTO DE PERÚ!", foco="PE"), sfx="motor")

# ── VUELTA 5: CHILE ───────────────────────────────────────────────────────
seg("V5 Chile", "locutor", None, "¡Vuelta cinco! ¡Fiesta en la tribuna!", R(5, "FIESTA EN LA TRIBUNA"), sfx="bell")
seg("V5 Chile", "gato", "explica", "Chile se mete por otra puerta. A principios de los sesenta llega una cantante colombiana, Amparito Jiménez, cantando La pollera colorá.", IMG("v5_amparito", "zoom_in"), ["C09"])
seg("V5 Chile", "gato", "explica", "Pega tan fuerte que las orquestas chilenas empiezan a meter cumbia en su repertorio.", IMG("v5_orquesta_chile", "pan_right"), ["C09"])
seg("V5 Chile", "gato", "senala", "En Santiago, el trompetista Marty Palacios arma la Sonora Palacios. Con la voz de Tommy Rey, inventan su propio sonido: la cumbia chilena.", IMG("v5_sonora_palacios", "zoom_in"), ["C09"])
seg("V5 Chile", "bastet", "envivo", "[excited] Te reporto desde los pits: en Chile no hay matrimonio ni Año Nuevo que termine sin una cumbia de esas.", D(), ["C09"])
seg("V5 Chile", "locutor", None, "¡Chile entra con fiesta!", P(["CO", "PE", "AR", "CL"], "¡ENTRA CHILE!", foco="CL"), sfx="motor")

# ── VUELTA 6: MÉXICO TOMA LA PUNTA ────────────────────────────────────────
seg("V6 Mexico", "locutor", None, "¡Vuelta seis! ¡Llega el corredor más rápido!", R(6, "LLEGA MÉXICO"), sfx="bell")
seg("V6 Mexico", "gato", "explica", "En los barrios de Ciudad de México pasa algo único. Como contratar una orquesta era caro, aparecen los sonideros.", H("hero_06_sonidero"), ["C10"])
seg("V6 Mexico", "gato", "explica", "Gente con discos y bocinas gigantes que arma el baile en la calle. Y lo que más ponen es cumbia colombiana.", IMG("v6_sonidero_calle", "pan_right"), ["C10"])
seg("V6 Mexico", "gato", "senala", "En mil novecientos sesenta y ocho, en Tepito, arranca uno de los más famosos: Sonido La Changa. Hoy la cultura sonidera es patrimonio de la Ciudad de México.", IMG("v6_tepito", "zoom_in"), ["C10"])
seg("V6 Mexico", "gato", "revela", "¿Y te acuerdas de la Sonora Dinamita, la de Cartagena? A finales de los setenta se va a México, y allá se queda a vivir.", IMG("v2_sonora_dinamita", "zoom_in"), ["C05"])
seg("V6 Mexico", "bastet", "asombrada", "[shocked] ¡Le robaron un corredor a Colombia en plena carrera!", D())
seg("V6 Mexico", "gato", "explica", "Después llegan los hermanos Mejía Avante, de Iztapalapa: Los Ángeles Azules.", IMG("v6_iztapalapa", "zoom_in"), ["C11"])
seg("V6 Mexico", "gato", "revela", "Su video de Nunca es suficiente, con Natalia Lafourcade, pasó los dos mil millones de vistas en YouTube. Fueron el primer artista mexicano en lograrlo.", G(forma="numero", titulo="Nunca es suficiente · vistas en YouTube", unidad="millones de vistas", datos=[["Los Ángeles Azules (2018)", 2000]], fuente="UnoTV · Socialcounts"), ["C11"])
seg("V6 Mexico", "gato", "explica", "En Monterrey, Celso Piña agarra el acordeón y mezcla la cumbia con rap y reggae. Cumbia sobre el río, en el dos mil uno.", IMG("v6_monterrey_acordeon", "pan_left"), ["C12"])
seg("V6 Mexico", "gato", "senala", "Y en el dos mil veintidós, Grupo Frontera agarra No se va, una canción de la banda colombiana Morat, y la vuelve cumbia norteña.", IMG("v6_frontera", "zoom_in"), ["C13"])
seg("V6 Mexico", "gato", "revela", "Se vuelve viral y entra al Hot cien de Billboard, en Estados Unidos.", G(forma="numero", titulo="No se va · Billboard Hot 100", unidad="mejor puesto", datos=[["Grupo Frontera", 57]], fuente="Billboard · Wikipedia"), ["C13"])
seg("V6 Mexico", "bastet", "eureka", "Espera. Una canción colombiana, que México vuelve cumbia, y que triunfa en Estados Unidos. La estafeta va y vuelve.", D())
seg("V6 Mexico", "locutor", None, "¡México pasa a todos y toma la punta!", P(["MX", "CO", "PE", "AR", "CL"], "¡MÉXICO TOMA LA PUNTA!", foco="MX"), sfx="motor")

# ── VUELTA 7: ARGENTINA, EL CORAZÓN ───────────────────────────────────────
seg("V7 Argentina", "locutor", None, "¡Vuelta siete! ¡La última vuelta!", R(7, "LA ÚLTIMA VUELTA"), sfx="bell")
seg("V7 Argentina", "gato", "explica", "Argentina no se queda atrás. En los noventa aparece una maestra de jardín de niños que deja todo para cantar cumbia: Gilda.", IMG("v7_gilda_escenario", "zoom_in"), ["C14"])
seg("V7 Argentina", "gato", "explica", "Su canción No me arrepiento de este amor se vuelve himno. Y cuando muere en un accidente en la carretera, en mil novecientos noventa y seis, pasa algo que no pasa con casi ningún cantante.", IMG("v7_ruta", "pan_right"), ["C14"])
seg("V7 Argentina", "gato", "revela", "La gente le hace un santuario en el lugar del accidente. Le llevan flores, rosarios y le piden milagros. Para muchos es una santa popular.", H("hero_07_santuario"), ["C14"])
seg("V7 Argentina", "bastet", "asombrada", "Una santa de la cumbia. Eso no lo tiene nadie más en la carrera.", D())
seg("V7 Argentina", "gato", "explica", "Y a finales de los noventa, en los barrios pobres que allá llaman villas, nace la cumbia villera. Con la crisis del dos mil uno explota en todo el país.", IMG("v7_villa", "zoom_in"), ["C15"])
seg("V7 Argentina", "gato", "senala", "Su cara más conocida es Pablo Lescano, de Damas Gratis. Letras crudas, teclado y la vida del barrio sin filtro.", IMG("v7_teclado", "pan_left"), ["C15"])
seg("V7 Argentina", "locutor", None, "¡Argentina recupera terreno en la recta final!", P(["MX", "AR", "CO", "PE", "CL"], "¡ARGENTINA REMONTA!", foco="AR"), sfx="motor")

# ── FOTO-FINISH ───────────────────────────────────────────────────────────
seg("FINAL", "locutor", None, "¡Bandera a cuadros! ¡Foto-finish!", H("hero_08_fotofinish"), sfx="ko")
seg("FINAL", "bastet", "pregunta", "Bueno, profe. Sin rodeos. ¿Quién ganó?", D())
seg("FINAL", "gato", "explica", "Depende del trofeo. El trofeo al origen es para Colombia. Sin el río Magdalena no hay carrera.", {"t": "podio", "premio": "AL ORIGEN", "pais": "CO"}, ["C01"], sfx="coins")
seg("FINAL", "gato", "explica", "El trofeo a las vistas es para México: dos mil millones en un solo video.", {"t": "podio", "premio": "A LAS VISTAS", "pais": "MX"}, ["C11"], sfx="coins")
seg("FINAL", "gato", "explica", "El de la reinvención es para Perú, que le puso guitarra eléctrica y escribió La Colegiala.", {"t": "podio", "premio": "A LA REINVENCIÓN", "pais": "PE"}, ["C07", "C08"], sfx="coins")
seg("FINAL", "gato", "explica", "El del corazón es para Argentina, que tiene hasta una santa de la cumbia.", {"t": "podio", "premio": "AL CORAZÓN", "pais": "AR"}, ["C14"], sfx="coins")
seg("FINAL", "bastet", "senala", "¿Y Chile qué? No lo dejes por fuera.", D())
seg("FINAL", "gato", "senala", "Chile se lleva el trofeo a la fiesta. Ninguna boda chilena termina sin cumbia.", {"t": "podio", "premio": "A LA FIESTA", "pais": "CL"}, ["C09"], sfx="coins")
seg("FINAL", "gato", "explica", "Y Colombia, en el dos mil veintidós, anunció que la cumbia tradicional del Caribe es Patrimonio Cultural de la Nación. La cuna la reconoció oficialmente.", IMG("v1_ronda_velas", "zoom_out"), ["C16"])
seg("FINAL", "gato", "cierre", "Pero en una carrera de relevos nadie gana solo. Si Colombia se hubiera quedado con la estafeta, la cumbia seguiría en la orilla del río. Gana porque la soltó.", H("hero_02_rio_magdalena"))
seg("FINAL", "bastet", "eureka", "Ahora te toca a ti. Cuéntanos desde qué país nos ves, y cuál es LA cumbia de tu país.", {"t": "endscreen", "cola": 14})
seg("FINAL", "gato", "senala", "Y si te gustó la carrera, suscríbete. Que la próxima pelea ya está calentando motores.", {"t": "endscreen", "cola": 0})

for i, s in enumerate(S, 1):
    s["n"] = i

if __name__ == "__main__":
    base = Path(__file__).parent
    (base / "guion.json").write_text(json.dumps({"titulo": "La cumbia: la carrera de relevos", "segmentos": S}, ensure_ascii=False, indent=1), encoding="utf-8")
    palabras = sum(len(re.sub(r"\[[^\]]+\]", "", s["texto"]).split()) for s in S)
    md = ["# GUION — La cumbia (carrera de relevos)", f"{len(S)} segmentos · {palabras} palabras · ~{palabras/150:.1f} min de voz", ""]
    ronda = None
    for s in S:
        if s["ronda"] != ronda:
            ronda = s["ronda"]; md += ["", f"## {ronda}"]
        md.append(f"{s['n']:03d} **{s['quien'].upper()}** ({s['visual']['t']}{':' + (s['visual'].get('img') or s['visual'].get('clip') or '') if s['visual']['t'] in ('img','hero') else ''}) — {s['texto']}  `{' '.join(s['fuentes'])}`")
    (base / "GUION.md").write_text("\n".join(md), encoding="utf-8")
    print(f"{len(S)} segmentos, {palabras} palabras (~{palabras/150:.1f} min)")

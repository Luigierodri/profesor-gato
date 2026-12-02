# -*- coding: utf-8 -*-
"""GUION v2 — "Día de las Velitas": la noche que Roma no durmió, la pelea de 600 años, las velas, la misma noche en
otros países, Colombia, la plata y la pólvora. Mismo formato que el de Navidad (set GATO-CAST + Bastet + hero clips).
python guion_data.py → guion.json + GUION.md"""
import json, re
from pathlib import Path

E = lambda clip="hablando", **k: {"t": "estudio", "clip": clip, **k}
BA = lambda clip="microphone", **k: {"t": "bastet", "clip": clip, **k}
H = lambda clip, **k: {"t": "hero", "clip": clip, **k}
IMG = lambda img, mov="zoom_in", **k: {"t": "img", "img": img, "mov": mov, **k}
G = lambda **spec: {"t": "grafica", "spec": spec}
C = lambda n, nombre: {"t": "cap", "n": n, "nombre": nombre}

S = []
ERA = {"v": ""}
def era(t): ERA["v"] = t
def seg(ronda, quien, pose, texto, visual, fuentes=(), sfx=None):
    S.append({"ronda": ronda, "quien": quien, "pose": pose, "texto": texto, "visual": visual,
              "fuentes": list(fuentes), "sfx": sfx, "era": ERA["v"]})

# ── HOOK ──────────────────────────────────────────────────────────────────
era("COLOMBIA · 7 DE DICIEMBRE")
seg("HOOK", "gato", None, "Siete de diciembre, siete de la noche. En Colombia, millones de familias salen a la puerta de la casa, se agachan en el andén y prenden velitas. Una por una.", H("hero_08_velitas_barrio"), ["V01"])
seg("HOOK", "gato", None, "Hay faroles de papel, niños quemando cera con los dedos, abuelas rezando y vecinos que no se hablan en todo el año compartiendo fósforos.", IMG("v0_anden_familia", "pan_right"), ["V01"])
seg("HOOK", "bastet", "pregunta", "[curious] Perdón, ¿y por qué no prenden la luz y ya? ¿Se les fue la electricidad a todos al mismo tiempo?", BA("microphone"))
seg("HOOK", "gato", None, "No. Y la respuesta empieza muy lejos de Colombia: en Roma, en una noche de mil ochocientos cincuenta y cuatro en la que nadie quiso dormir.", E("ojo"), ["V03"])
seg("HOOK", "gato", None, "La noche de las velitas", {"t": "titulo"}, sfx="bell")
seg("HOOK", "gato", None, "Hoy vamos a ver de dónde viene, por qué es con velas y no con bombillos, quién más en el mundo celebra esa misma noche, cuánta plata mueve… y su lado oscuro.", E("navidad"))
seg("HOOK", "gato", None, "Soy el Profesor Gato. Busca tu vela, que arrancamos.", E("navidad"))

# ── C1 ROMA 1854 ──────────────────────────────────────────────────────────
era("ROMA · DICIEMBRE DE 1854")
seg("C1 Roma", "gato", None, "Capítulo uno. La noche que Roma no durmió.", C(1, "LA NOCHE QUE ROMA NO DURMIÓ"), sfx="bell")
seg("C1 Roma", "gato", None, "Roma, siete de diciembre de mil ochocientos cincuenta y cuatro. La ciudad está llena de obispos y de fieles que llegaron de todas partes, porque al día siguiente el papa va a anunciar algo grande.", H("hero_01_roma_1854"), ["V02", "V03"])
seg("C1 Roma", "gato", None, "Ese anuncio es el dogma de la Inmaculada Concepción: la idea de que María, la madre de Jesús, fue concebida sin pecado original.", IMG("v1_inmaculada_pintura", "zoom_in"), ["V02"])
seg("C1 Roma", "bastet", "eureka", "Ojo, que ese es el error de todo el mundo: la Inmaculada Concepción no es el embarazo de María. Es cuando a María la concibió su mamá.", BA("sprite", fondo="set_bastet"))
seg("C1 Roma", "gato", None, "Exacto. Mucha gente lo confunde. Y esa noche, la víspera, los fieles no se fueron a dormir. Según los relatos, sobre todo los españoles que estaban en Roma, prendieron velas, antorchas y faroles hasta el amanecer.", IMG("v1_roma_antorchas", "pan_left"), ["V03"])
seg("C1 Roma", "gato", None, "Al día siguiente, el ocho de diciembre, el papa Pío nono firmó la bula Ineffabilis Deus. Y lo que era una vigilia de una noche se volvió costumbre en varios países católicos.", H("hero_02_papa_bula"), ["V02"])
seg("C1 Roma", "gato", None, "Cómo llegó exactamente a Colombia, eso no está bien documentado. Lo que sí sabemos es que aquí prendió como en ninguna parte.", E("pensativo"), ["V01"])
seg("C1 Roma", "gato", None, "Pero para entender por qué un papa tuvo que proclamar algo así, hay que retroceder seis siglos. Porque esto venía con pelea.", E("enfasis"))

# ── C2 LA PELEA DE 600 AÑOS ───────────────────────────────────────────────
era("EUROPA · 1300–1760")
seg("C2 Pelea", "gato", None, "Capítulo dos. Una pelea de seiscientos años.", C(2, "UNA PELEA DE 600 AÑOS"), sfx="bell")
seg("C2 Pelea", "gato", None, "Hacia el año mil trescientos, un fraile franciscano escocés, Juan Duns Escoto, llegó de Oxford a la Universidad de París y defendió la idea de la Inmaculada con argumentos que convencieron a mucha gente.", IMG("v2_duns_escoto", "zoom_in"), ["V04"])
seg("C2 Pelea", "gato", None, "Del otro lado estaban los dominicos, que seguían a Santo Tomás de Aquino y no estaban de acuerdo. Y así, franciscanos contra dominicos, la discusión siguió durante siglos.", IMG("v2_frailes_debate", "pan_right"), ["V04"])
seg("C2 Pelea", "bastet", "asombrada", "¿Siglos? ¿Y nadie se cansó?", BA("envivo"))
seg("C2 Pelea", "gato", None, "Nadie. Y el punto más caliente fue en Sevilla, en mil seiscientos trece. Un fraile dominico predicó un sermón dudando de la Inmaculada, y la ciudad lo tomó como un insulto a la Virgen.", H("hero_03_sevilla_1613"), ["V05"])
seg("C2 Pelea", "gato", None, "Hubo protestas, coplas en la calle y presión hasta llegar al rey. Felipe tercero creó una junta para empujar la causa en Roma. Y en mil seiscientos diecisiete, el papa Paulo quinto prohibió predicar en público en contra.", IMG("v2_sevilla_coplas", "zoom_in"), ["V05"])
seg("C2 Pelea", "gato", None, "Las universidades españolas incluso empezaron a hacer un juramento público para defenderla: Valencia en mil quinientos treinta, Sevilla y Granada en mil seiscientos diecisiete, Salamanca un año después.", IMG("v2_juramento_universidad", "zoom_in"), ["V21"])
seg("C2 Pelea", "gato", None, "Para España esto se volvió casi un asunto de Estado. En mil setecientos sesenta, a pedido del rey Carlos tercero, el papa declaró a la Inmaculada patrona de España.", IMG("v2_carlos_iii", "zoom_in"), ["V06"])
seg("C2 Pelea", "gato", None, "Y todo lo que era importante para España llegaba en barco a sus colonias: misas, cofradías, iglesias con el nombre de la Concepción. Por eso esta devoción echó raíces tan profundas en América Latina.", IMG("v2_barco_colonia", "pan_left"))
seg("C2 Pelea", "gato", None, "Así que cuando Pío nono la proclamó en mil ochocientos cincuenta y cuatro, en buena parte del mundo hispano mucha gente lo vivió como el final de una discusión de seiscientos años. Con razón celebraron.", E("asiente"), ["V02", "V04"])

# ── C3 ¿POR QUÉ UNA VELA? ─────────────────────────────────────────────────
era("LA HISTORIA DE LA LUZ")
seg("C3 Vela", "gato", None, "Capítulo tres. ¿Por qué una vela?", C(3, "¿POR QUÉ UNA VELA?"), sfx="bell")
seg("C3 Vela", "bastet", "pregunta", "Ahora sí explícame lo de las velas. En mil ochocientos cincuenta y cuatro, ¿no había otra cosa?", BA("sprite", fondo="set_bastet"))
seg("C3 Vela", "gato", None, "Casi no. Durante siglos, la luz fue un lujo. Las velas baratas eran de sebo, grasa animal: daban humo, olían mal y había que estar recortando la mecha.", H("hero_04_velas_sebo"), ["V07"])
seg("C3 Vela", "gato", None, "Las buenas eran de cera de abeja. Ardían limpias, pero eran caras. Por eso durante la Edad Media la Iglesia era uno de los grandes compradores de cera: la luz en un altar era casi un símbolo de riqueza.", IMG("v3_cera_altar", "zoom_in"), ["V07"])
seg("C3 Vela", "gato", None, "En mil ochocientos treinta, un químico alemán obtuvo la parafina, que sale del petróleo y del carbón. Y hacia mediados del siglo diecinueve, justo en la época de nuestra historia, las velas se volvieron mucho más baratas.", G(forma="barras", titulo="De qué estaban hechas las velas", unidad="", datos=[["Sebo animal: barata, humo y olor", 1], ["Cera de abeja: limpia y cara", 3], ["Parafina (desde 1830): limpia y barata", 2]], fuente="History of candle making · Academia-Lab"), ["V07"])
seg("C3 Vela", "gato", None, "Y hay un científico que se obsesionó con esto. Michael Faraday, uno de los padres de la electricidad, dio en Londres unas charlas de Navidad para niños sobre una sola cosa: una vela.", H("hero_13_faraday"), ["V22"])
seg("C3 Vela", "gato", None, "Les explicaba que lo que arde no es la cera sólida, sino el vapor de la cera que sube por la mecha. Y que la luz amarilla viene de partículas diminutas de carbón que se ponen al rojo vivo dentro de la llama.", IMG("v3_llama_ciencia", "zoom_in"), ["V22"])
seg("C3 Vela", "gato", None, "Esas charlas se publicaron en mil ochocientos sesenta y uno, y el libro no ha dejado de imprimirse desde entonces.", IMG("v3_faraday_libro", "pan_right"), ["V22"])
seg("C3 Vela", "bastet", "asombrada", "O sea que cada velita del andén es un experimento de química. Mira tú.", BA("microphone"))
seg("C3 Vela", "gato", None, "Una vela pasó a ser algo que cualquier familia podía comprar. Y prender una en la puerta de tu casa se volvió la forma más sencilla de decir: aquí también estamos celebrando.", IMG("v3_vela_ventana", "zoom_in"))
seg("C3 Vela", "bastet", "eureka", "Ah, ya. Era el estado de WhatsApp de mil ochocientos cincuenta y cuatro.", BA("envivo"))
seg("C3 Vela", "gato", None, "Exactamente eso. Y hay otro detalle que me encanta. En el video pasado vimos que casi todas las fiestas de diciembre nacen de celebrar la luz en la noche más larga del año.", E("rie"), ["V20"])
seg("C3 Vela", "gato", None, "Pero Colombia está casi sobre la línea del ecuador. Aquí el día dura unas doce horas todo el año. Así que las velitas no nacen de ningún miedo a la oscuridad. Nacen de puro gusto por celebrar.", E("navidad"), ["V20"])

seg("C3 Vela", "gato", None, "Y en Colombia la luz tiene su propia historia. En la Santa Fe colonial, de noche las calles eran casi negras. Se veían hombres con lámparas de sebo, y después faroles colgados de cuerdas de esquina a esquina.", IMG("v3_bogota_colonial", "pan_right"), ["V26"])
seg("C3 Vela", "gato", None, "Para mil ochocientos sesenta y cinco, Bogotá ya cobraba un impuesto de alumbrado público. Y una empresa con nombre en inglés, la Bogotá Electric Light Company, se encargó de hacer la primera prueba de luz eléctrica en las calles.", IMG("v3_bogota_arco", "zoom_in"), ["V26"])
seg("C3 Vela", "gato", None, "¿Sabes qué noche fue esa prueba? La noche del siete de diciembre de mil ochocientos ochenta y nueve. La noche de las velitas.", E("sorprendido"), ["V26"])
seg("C3 Vela", "bastet", "asombrada", "[shocked] ¡No te creo! ¿Prendieron el primer bombillo justo la noche de las velas?", BA("asustada"))
seg("C3 Vela", "gato", None, "Así lo cuentan los estudios de historia de la ciudad. El servicio formal arrancó el primero de enero de mil ochocientos noventa, con unas cien lámparas de arco. Y ciento treinta y siete años después, aquí seguimos, prendiendo velitas.", E("rie"), ["V26"])

# ── C4 LA MISMA NOCHE EN OTROS PAÍSES ─────────────────────────────────────
era("AMÉRICA Y EUROPA")
seg("C4 Otros", "gato", None, "Capítulo cuatro. La misma noche, en otros países.", C(4, "LA MISMA NOCHE EN OTROS PAÍSES"), sfx="bell")
seg("C4 Otros", "gato", None, "Empecemos por Roma, donde todo arrancó. Tres años después del dogma, en mil ochocientos cincuenta y siete, se inauguró junto a la Plaza de España una columna con la Virgen en la punta.", IMG("v4_columna_roma", "zoom_in"), ["V23"])
seg("C4 Otros", "gato", None, "La levantaron doscientos veinte bomberos. Y desde entonces, cada ocho de diciembre, los bomberos de Roma suben con una escalera gigante a ponerle una corona de flores. Y desde mil novecientos cincuenta y ocho, los papas van en persona a llevarle flores.", H("hero_14_bomberos_roma"), ["V23"])
seg("C4 Otros", "gato", None, "En América, la noche del siete tiene varios primos. En Nicaragua está la Gritería. La noche del siete, la gente va de casa en casa donde hay altares a la Virgen, y desde la puerta grita una pregunta.", H("hero_05_griteria"), ["V08"])
seg("C4 Otros", "gato", None, "¿Quién causa tanta alegría? Y adentro responden: ¡La Concepción de María! A cambio, te dan dulces, frutas o algún regalito.", IMG("v4_griteria_altar", "zoom_in"), ["V08"])
seg("C4 Otros", "gato", None, "La tradición se atribuye a un obispo, Gordiano Carranza, en el barrio San Felipe de León, en mil ochocientos cincuenta y siete: tres años después del dogma. Aunque ya había altares con luces desde antes.", IMG("v4_leon_iglesia", "pan_right"), ["V08"])
seg("C4 Otros", "bastet", "eureka", "[laughs] O sea, Halloween pero gritándole a la Virgen. Me encanta.", BA("microphone"))
seg("C4 Otros", "gato", None, "En Guatemala la misma noche se hace todo lo contrario: a las seis de la tarde se quema al diablo. La gente saca basura, cosas viejas y figuras del diablo, y les prende fuego en la calle para limpiar el año.", H("hero_06_quema_diablo"), ["V09"])
seg("C4 Otros", "gato", None, "Su origen exacto no está claro. Se habla de las luminarias de la época colonial, cuando se prendían fogatas para alumbrar las procesiones. Hoy es patrimonio cultural del país, aunque las autoridades piden no quemar plásticos.", IMG("v4_diablo_figura", "zoom_in"), ["V09"])
seg("C4 Otros", "gato", None, "En Panamá, el ocho de diciembre es el Día de las Madres, y es feriado nacional desde mil novecientos treinta.", IMG("v4_panama_madres", "pan_left"), ["V10"])
seg("C4 Otros", "gato", None, "En Paraguay, esos mismos días cerca de un millón de personas peregrinan hasta el santuario de la Virgen de Caacupé. Algunos caminan días enteros o pedalean cientos de kilómetros.", IMG("v4_caacupe", "zoom_in"), ["V11"])
seg("C4 Otros", "gato", None, "Y en Europa hay una hermana gemela de las velitas: la Fiesta de las Luces de Lyon, en Francia.", H("hero_07_lyon"), ["V12"])
seg("C4 Otros", "gato", None, "En mil ochocientos cincuenta y dos iban a inaugurar una estatua dorada de la Virgen en la colina de Fourvière. La ceremonia se aplazó al ocho de diciembre, y esa noche los vecinos pusieron velas en todas las ventanas.", IMG("v4_lyon_ventanas", "zoom_in"), ["V12"])
seg("C4 Otros", "gato", None, "Hoy es un festival enorme de luces, con más de dos millones de visitantes en cuatro noches. Y todavía hay quien pone sus velitas en la ventana, como hace más de ciento setenta años.", G(forma="numero", titulo="Fiesta de las Luces de Lyon (2025)", unidad="millones de visitantes", datos=[["en 4 noches", 2.0]], fuente="Ville de Lyon vía LyonMag"), ["V12"])
seg("C4 Otros", "bastet", "senala", "Y esta misma semana, el cuatro de diciembre, empieza Janucá, la fiesta judía de las luces. Diciembre está lleno de velas por todos lados.", BA("envivo"), ["V19"])

# ── C5 COLOMBIA ───────────────────────────────────────────────────────────
era("COLOMBIA · HOY")
seg("C5 Colombia", "gato", None, "Capítulo cinco. La noche de las velitas.", C(5, "LA NOCHE DE LAS VELITAS"), sfx="bell")
seg("C5 Colombia", "gato", None, "En Colombia, la noche del siete es para muchos el arranque oficial de la Navidad. Se sale a la puerta, se arma la fila de velitas en el andén, en las ventanas, en los balcones, y se queda uno afuera hablando hasta que se apagan.", E("navidad"), ["V01"])
seg("C5 Colombia", "gato", None, "Hay quien le da un significado a cada color de vela: blanca para la paz, verde para la esperanza, roja para el amor. Eso no es oficial, es creencia popular. Pero se respeta.", IMG("v5_colores_velas", "zoom_in"))
seg("C5 Colombia", "gato", None, "Y luego están los faroles. Y si hay un lugar donde los faroles son religión, es Quimbaya, en el Quindío.", H("hero_09_quimbaya"), ["V13"])
seg("C5 Colombia", "gato", None, "Desde mil novecientos ochenta y dos, cada barrio compite con faroles hechos a mano: más de doscientas ochenta cuadras iluminadas. Familias enteras pasan semanas armándolos con papel, varillas y mucha paciencia.", IMG("v5_quimbaya_taller", "pan_right"), ["V13"])
seg("C5 Colombia", "gato", None, "Hoy el festival es patrimonio cultural inmaterial del Quindío.", IMG("v5_quimbaya_calle", "zoom_in"), ["V13"])
seg("C5 Colombia", "gato", None, "En Villa de Leyva, en Boyacá, se celebra el Festival de Luces: un concurso donde pirotécnicos artesanales compiten llenando el cielo de la plaza mayor, una de las más grandes del país.", IMG("v5_villa_de_leyva", "pan_left"), ["V24"])
seg("C5 Colombia", "gato", None, "Y en Medellín, la luz es a otra escala. Desde mil novecientos cincuenta y cinco, la empresa de servicios públicos de la ciudad monta los alumbrados navideños. El año pasado usaron ocho millones de bombillas LED y veinticinco mil figuras.", H("hero_10_alumbrados"), ["V14"])
seg("C5 Colombia", "bastet", "asombrada", "¿Ocho millones de bombillos? Con razón no necesitan velas.", BA("sprite", fondo="set_bastet"), ["V14"])
seg("C5 Colombia", "gato", None, "Y aun así prenden velas. Esa es la gracia. El alumbrado lo pone la ciudad. La velita la pone uno, en su propia puerta.", E("asiente"))

# ── C6 ECONOMÍA ───────────────────────────────────────────────────────────
era("LA ECONOMÍA · 2025")
seg("C6 Plata", "gato", None, "Capítulo seis. Lo que mueve una velita.", C(6, "LO QUE MUEVE UNA VELITA"), sfx="coins")
seg("C6 Plata", "gato", None, "En Colombia se venden unos cuatrocientos millones de velas al año. Y alrededor del sesenta por ciento, unos doscientos cuarenta millones, se vende en diciembre.", G(forma="barras", titulo="Velas vendidas en Colombia (millones)", unidad="M", datos=[["Todo el año", 400], ["Solo diciembre", 240]], fuente="La República"), ["V15"], sfx="coins")
seg("C6 Plata", "gato", None, "Para el siete de diciembre del año pasado se esperaba vender más de doscientos millones. Según los comerciantes de Bogotá, ese día las ventas de velas se multiplican por cinco frente a un día normal.", G(forma="barras", titulo="Ventas de velas: 7 de diciembre vs día normal", unidad="×", datos=[["Día normal", 1], ["7 de diciembre", 5]], fuente="Fenalco Bogotá vía Portafolio"), ["V15"])
seg("C6 Plata", "bastet", "eureka", "Doscientos millones de velas. Alguien en una fábrica de parafina está celebrando más que la Virgen.", BA("envivo"))
seg("C6 Plata", "gato", None, "Y no solo velas. Faroles, fósforos, encendedores, natilla, buñuelos. Los restaurantes calculan que el puente de Velitas les deja entre el cuatro y el seis por ciento de todo lo que venden en diciembre.", IMG("v6_natilla_bunuelos", "pan_left"), ["V16"])
seg("C6 Plata", "gato", None, "Y como el ocho es festivo, para mucha gente es el primer puente de la temporada: viajes, fincas, carretera llena.", E("dinero"))

# ── C7 LA PARTE OSCURA ────────────────────────────────────────────────────
era("LA PARTE OSCURA")
seg("C7 Polvora", "gato", None, "Capítulo siete. La parte oscura.", C(7, "LA PARTE OSCURA"), sfx="bell_suave")
seg("C7 Polvora", "gato", None, "La noche de las velitas también es una de las noches con más pólvora del año. Y aquí la historia deja de ser bonita.", H("hero_11_polvora"))
seg("C7 Polvora", "gato", None, "En la temporada pasada, antes de velitas, el Instituto Nacional de Salud llevaba setenta y nueve quemados con pólvora en el país. Un día después, ya eran ciento setenta y dos. Más del doble en una sola fecha.", G(forma="barras", titulo="Quemados con pólvora en Colombia (temporada 2025)", unidad="personas", datos=[["Antes de velitas (7 dic)", 79], ["Después de velitas (8 dic)", 172]], fuente="INS vía Vanguardia y Caracol"), ["V17"])
seg("C7 Polvora", "gato", None, "Para el veintiséis de diciembre iban más de novecientos lesionados, y doscientos ochenta y tres eran menores de edad. La temporada cerró con más de mil trescientos.", G(forma="numero", titulo="Lesionados por pólvora, temporada 2025–2026", unidad="personas", datos=[["más de 280 eran menores de edad", 1313]], fuente="INS vía El Espectador y Colombia.com"), ["V17"])
seg("C7 Polvora", "gato", None, "Y eso que la ley colombiana, desde dos mil uno, prohíbe venderle pólvora a menores de edad y castiga a los adultos que dejan que los niños la manipulen.", IMG("v7_ley_polvora", "zoom_in"), ["V25"])
seg("C7 Polvora", "bastet", "triste", "Uf. Eso ya no da risa.", BA("sprite", fondo="set_bastet"))
seg("C7 Polvora", "gato", None, "No. Y hay una costumbre que muestra cómo una tradición puede tener un origen bastante feo: la alborada de Medellín, la pólvora a medianoche del primero de diciembre.", IMG("v7_alborada_cielo", "zoom_in"), ["V18"])
seg("C7 Polvora", "gato", None, "Esa no viene de la Virgen ni de ningún santo. Nació en dos mil tres, asociada a la desmovilización de un bloque paramilitar. La ciudad ha intentado prohibir la pólvora por decreto y aun así cada año vuelve a sonar.", IMG("v7_ciudad_noche", "pan_right"), ["V18"])
seg("C7 Polvora", "gato", None, "La velita, en cambio, es de lo más inofensivo que existe. Así que si la noche es de luz, que sea de luz. La pólvora, en manos de expertos y lejos de los niños.", E("serio"))

# ── FINAL ─────────────────────────────────────────────────────────────────
era("HOY")
seg("FINAL", "gato", None, "Entonces, ¿qué celebramos cuando prendemos una velita en el andén?", E("navidad"))
seg("FINAL", "gato", None, "Una pelea de seiscientos años entre frailes. Una noche en Roma en la que nadie durmió. Una vela que por fin se volvió barata. Y una costumbre que Colombia hizo suya mejor que nadie.", IMG("v8_collage", "zoom_out"))
seg("FINAL", "gato", None, "Pero lo que de verdad pasa esa noche es más sencillo: es la única noche del año en que todo el barrio está afuera, al mismo tiempo, mirando la misma luz.", H("hero_12_final"))
seg("FINAL", "bastet", "triste", "Bueno, ya me convenciste. Este año prendo una. O dos.", BA("envivo"))
seg("FINAL", "gato", None, "Cuéntame en los comentarios cómo celebras tú el siete de diciembre, de qué ciudad eres y de qué color es tu vela. Y si no has visto el video de la Navidad y el Sol Invicto, te lo dejo aquí. Felices velitas.", {"t": "endscreen"})
seg("FINAL", "bastet", "eureka", "[laughs] Y cuidado con los dedos y la cera. Nos vemos.", {"t": "endscreen", "cola": 14.0})


def _p(t):
    return len(re.sub(r"\[[^\]]+\]", "", t).split())


def main():
    base = Path(__file__).parent
    for i, s in enumerate(S, 1):
        s["n"] = i
    (base / "guion.json").write_text(json.dumps({"titulo": "La noche de las velitas", "segmentos": S}, ensure_ascii=False, indent=1), encoding="utf-8")
    total = sum(_p(s["texto"]) for s in S)
    L = ["# GUION — La noche de las velitas (v2)", "", f"Palabras: **{total}** → ~{total/165:.1f} min de voz.", ""]
    r = None
    for s in S:
        if s["ronda"] != r:
            r = s["ronda"]; L += ["", f"## {r} · _{s['era']}_", ""]
        v = s["visual"]
        vd = v["t"] + ":" + str(v.get("clip") or v.get("img") or v.get("nombre") or (v.get("spec") or {}).get("titulo") or "")
        L.append(f"[{s['n']}] [{s['quien'].upper()}] {s['texto']} [{vd}] [{', '.join(s['fuentes']) or '—'}]")
    (base / "GUION.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"{len(S)} segmentos · {total} palabras · ~{total/165:.1f} min de voz")


if __name__ == "__main__":
    main()

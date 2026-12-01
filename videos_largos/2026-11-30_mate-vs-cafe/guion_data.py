# -*- coding: utf-8 -*-
"""GUION v2 (final de trabajo) — MATE VS CAFÉ. Fuente única de verdad.
Cada segmento: ronda, quien (gato|bastet|locutor), pose, texto (lo que se OYE), visual, fuentes (F## de FUENTES.md).
`marcador` = puntaje DESPUÉS del segmento (solo en los segmentos de punto).
Genera guion.json y GUION.md con:  python guion_data.py
"""
import json
from pathlib import Path

H = lambda clip, **k: {"t": "hero", "clip": clip, **k}
D = lambda **k: {"t": "duelo", **k}
IMG = lambda img, mov="zoom_in", **k: {"t": "img", "img": img, "mov": mov, **k}
G = lambda **spec: {"t": "grafica", "spec": spec}
R = lambda n, nombre: {"t": "round", "n": n, "nombre": nombre}
M = lambda cafe, mate, msg: {"t": "marcador", "cafe": cafe, "mate": mate, "msg": msg}

S = []
def seg(ronda, quien, pose, texto, visual, fuentes=(), sfx=None):
    S.append({"ronda": ronda, "quien": quien, "pose": pose, "texto": texto,
              "visual": visual, "fuentes": list(fuentes), "sfx": sfx})

# ── 0. HOOK ───────────────────────────────────────────────────────────────
seg("HOOK", "gato", "revela", "La mateína no existe. Es cafeína. La misma molécula, con nombre de marketing.", H("hero_01_hook_choque"), ["F29"], sfx="punch")
seg("HOOK", "bastet", "indignada", "[shocked] ¿Perdón? ¿Me estás diciendo que mi mate es un café disfrazado?", D(), ["F29"])
seg("HOOK", "gato", "senala", "Te digo más. Una sesión larga de mate puede sumar casi lo mismo que tres tazas de café.", D(), ["F28", "F27"])
seg("HOOK", "bastet", "senala", "[sarcastic] Ay, sí. Habló el que toma cuatro cafés antes del almuerzo. Muy bien, gatito. Vamos a pelear con datos.", D())
seg("HOOK", "locutor", None, "¡Mate contra café! ¡La pelea definitiva!", {"t": "titulo"}, sfx="bell")

# ── 1. PRESENTACIÓN DE PELEADORES ─────────────────────────────────────────
seg("PRESENTACION", "locutor", None, "En la esquina marrón: nacido en Etiopía, criado en Yemen. Ciento setenta y cinco millones de sacos que se toman al año. Poder especial: el madrugón.", {"t": "ficha", "lado": "cafe"}, ["F01", "F13"])
seg("PRESENTACION", "gato", "dinero", "Ese soy yo. Bueno, mi bebida. Profesor Gato, doctor en espresso.", H("hero_02_presentacion_gato"))
seg("PRESENTACION", "locutor", None, "En la esquina verde: herencia guaraní. En Uruguay se toman unos diez kilos por persona al año. Poder especial: la ronda.", {"t": "ficha", "lado": "mate"}, ["F06", "F17"])
seg("PRESENTACION", "bastet", "envivo", "[confident] Bastet. Y vengo a ganar, che.", H("hero_03_presentacion_bastet"))

# ── 2. ROUND 1: ORIGEN ────────────────────────────────────────────────────
seg("R1 Origen", "locutor", None, "¡Round uno! ¡Origen!", R(1, "ORIGEN"), sfx="bell")
seg("R1 Origen", "gato", "explica", "El café arranca en Etiopía. Pero como bebida aparece en Yemen, en el siglo quince.", IMG("r1_yemen", "pan_right"), ["F01"])
seg("R1 Origen", "gato", "explica", "Los sufíes lo tomaban para aguantar despiertos las oraciones de la noche.", IMG("r1_sufies", "zoom_in"), ["F01"])
seg("R1 Origen", "bastet", "pregunta", "[sarcastic] O sea que el café nació para no dormir. Qué saludable todo.", D())
seg("R1 Origen", "gato", "indignado", "Y fue tan poderoso que lo prohibieron. En La Meca, en mil quinientos once, cerraron los cafés y quemaron los granos.", IMG("r1_meca_prohibicion", "zoom_in"), ["F02"])
seg("R1 Origen", "gato", "explica", "En Estambul, el sultán Murad cuarto cerró los cafés por miedo a que ahí se armaran conspiraciones.", IMG("r1_estambul", "pan_left"), ["F03"])
seg("R1 Origen", "gato", "piensa", "Y Suecia lo prohibió cinco veces. En mil setecientos noventa y cuatro, la gente le hizo un funeral a su cafetera.", IMG("r1_funeral_cafetera", "zoom_in"), ["F05"])
seg("R1 Origen", "bastet", "asombrada", "[laughs] ¿Un funeral a la cafetera? Bueno, a mí también me prohibieron, ¿eh?", D())
seg("R1 Origen", "bastet", "explica", "Los guaraníes ya tomaban yerba antes de que llegaran los españoles. Y en mil seiscientos dieciséis, el gobernador Hernandarias la prohibió.", IMG("r1_guaranies", "pan_right"), ["F06", "F07"])
seg("R1 Origen", "bastet", "senala", "Los jesuitas primero la criticaban. Después la cultivaron tanto que le decían el té de los jesuitas.", IMG("r1_jesuitas", "zoom_in"), ["F08"])
seg("R1 Origen", "bastet", "eureka", "Y la mejor: en el Paraguay colonial, como casi no había monedas, la yerba se usaba como plata. ¿Tu café pagó cuentas, gatito?", IMG("r1_yerba_moneda", "zoom_in"), ["F09"])
seg("R1 Origen", "gato", "piensa", "Paso.", D())
seg("R1 Origen", "locutor", None, "¡Punto para el mate!", M(0, 1, "PUNTO PARA EL MATE"), sfx="ko")
seg("R1 Origen", "gato", "senala", "Disfrútalo. Porque en el round dos saco la calculadora.", D())

# ── 3. ROUND 2: PRODUCCIÓN ────────────────────────────────────────────────
seg("R2 Produccion", "locutor", None, "¡Round dos! ¡Quién lo produce!", R(2, "¿QUIÉN LO PRODUCE?"), sfx="bell")
seg("R2 Produccion", "gato", "dinero", "El mundo produce unos ciento setenta y nueve millones de sacos de café al año. Cada saco, de sesenta kilos.", G(forma="numero", titulo="Café producido en el mundo", unidad="M sacos", datos=[["2025/26", 178.8]], fuente="USDA FAS 2026"), ["F10"])
seg("R2 Produccion", "gato", "explica", "Brasil solo hace sesenta y cinco millones. Vietnam, treinta y dos. Y tercero, Colombia, con casi quince.", G(forma="barras", titulo="Top productores de café", unidad="M sacos", datos=[["Brasil", 65.0], ["Vietnam", 31.7], ["Colombia", 14.8]], fuente="USDA FAS · FNC 2025"), ["F11"])
seg("R2 Produccion", "gato", "revela", "Y Colombia viene de su mejor cosecha en más de treinta años. Lo digo con orgullo de parce.", IMG("r2_cafetal_colombia", "pan_right"), ["F12"])
seg("R2 Produccion", "bastet", "explica", "La yerba sale casi toda de tres países: Argentina, Brasil y Paraguay. Y Argentina es la primera.", IMG("mapa_yerba", "zoom_in"), ["F15"])
seg("R2 Produccion", "bastet", "senala", "El año pasado, de sus molinos salieron unos trescientos veinticinco millones de kilos.", G(forma="numero", titulo="Yerba a salida de molino · Argentina", unidad="M kg", datos=[["2025", 324.8]], fuente="INYM 2025"), ["F14"])
seg("R2 Produccion", "gato", "senala", "Trescientos veinticinco millones de kilos. Qué tierno. El café del mundo pesa unas treinta y tres veces eso.", G(forma="barras", titulo="Toneladas por año", unidad="M t", datos=[["Café (mundo)", 10.7], ["Yerba (Argentina)", 0.32]], fuente="USDA 2026 · INYM 2025"), ["F10", "F14"])
seg("R2 Produccion", "bastet", "pregunta", "Ajá. Pero adivina quién compra más de la mitad de la yerba que exporta Argentina.", D())
seg("R2 Produccion", "gato", "piensa", "¿Uruguay?", D())
seg("R2 Produccion", "bastet", "eureka", "Siria. Más del sesenta por ciento. Y Uruguay, que casi no cultiva yerba, es el país que más toma del mundo. Se la compra a Brasil.", IMG("mapa_siria", "zoom_in"), ["F16", "F17"])
seg("R2 Produccion", "gato", "dinero", "Lindo dato. Igual pierdes por kilos.", D())
seg("R2 Produccion", "locutor", None, "¡Punto para el café!", M(1, 1, "PUNTO PARA EL CAFÉ"), sfx="ko")
seg("R2 Produccion", "bastet", "senala", "[sarcastic] Bueno, hablemos de plata entonces. Ahí sí te quiero ver.", D())

# ── 4. ROUND 3: PRECIO ────────────────────────────────────────────────────
seg("R3 Precio", "locutor", None, "¡Round tres! ¡Cuánto cuesta!", R(3, "¿CUÁNTO CUESTA?"), sfx="bell")
seg("R3 Precio", "gato", "indignado", "El precio del café es una montaña rusa. En octubre del año pasado, el arábica tocó su récord: casi cuatro dólares y medio la libra.", G(forma="barras", titulo="Café arábica (USD por libra)", unidad="USD/lb", datos=[["Récord oct 2025", 4.38], ["Oct 2026", 2.85]], fuente="Bloomberg · Trading Economics"), ["F20", "F21"])
seg("R3 Precio", "gato", "explica", "Este año volvió a bajar, a menos de tres. Pero la taza en el bar sigue siendo otra historia.", IMG("r3_cafeteria", "pan_left"), ["F21"])
seg("R3 Precio", "gato", "explica", "A principios del año pasado, una taza costaba un dólar y medio en Bogotá. Dos y medio en Ciudad de México. Y tres y medio en Buenos Aires.", G(forma="barras", titulo="Una taza de café en un bar", unidad="USD", datos=[["Bogotá", 1.5], ["CDMX", 2.5], ["Buenos Aires", 3.5]], fuente="iProfesional · Portafolio 2025"), ["F22"])
seg("R3 Precio", "bastet", "asombrada", "[laughs] ¿Tres dólares y medio por un cafecito? Con razón allá toman mate.", D())
seg("R3 Precio", "bastet", "explica", "Medio kilo de yerba en Argentina cuesta entre uno y medio y dos y medio dólares. Un mate lleva unos cincuenta gramos.", IMG("r3_yerba_paquete", "zoom_in"), ["F24", "F25"])
seg("R3 Precio", "bastet", "senala", "Eso da unos veinte centavos por mate. Y si lo compartes entre cuatro, cinco centavos cada uno.", G(forma="barras", titulo="¿Cuánto pagas por persona?", unidad="USD", datos=[["Taza en bar (Bs. As.)", 3.5], ["Mate (cada uno)", 0.05]], fuente="CEPA 2026 · cálculo propio"), ["F24", "F25", "F26", "F22"], sfx="coins")
seg("R3 Precio", "gato", "indignado", "Eso no es un precio. Eso es una propina.", D())
seg("R3 Precio", "bastet", "senala", "Y además viene con amigos. ¿Tu taza de tres dólares viene con amigos?", D())
seg("R3 Precio", "locutor", None, "¡Punto para el mate!", M(1, 2, "PUNTO PARA EL MATE"), sfx="ko")
seg("R3 Precio", "gato", "revela", "Fácil ganar en lo barato. Pero ahora vamos al cuerpo. Y ahí te tengo una sorpresa.", D())

# ── 5. ROUND 4: CUERPO ────────────────────────────────────────────────────
seg("R4 Cuerpo", "locutor", None, "¡Round cuatro! ¡Efectos en el cuerpo!", R(4, "EFECTOS EN EL CUERPO"), sfx="bell")
seg("R4 Cuerpo", "gato", "revela", "La mateína es cafeína. No es una prima, no es una versión suave. Es la misma molécula.", H("hero_04_molecula"), ["F29"])
seg("R4 Cuerpo", "bastet", "pregunta", "[sigh] Bueno, sí. Pero el mate trae teobromina, la misma que tiene el chocolate.", IMG("r4_teobromina", "zoom_in"), ["F29"])
seg("R4 Cuerpo", "gato", "explica", "Te la acepto. Ahora, cantidades. Una taza de café colado tiene unos noventa y cinco miligramos de cafeína.", D(), ["F27"])
seg("R4 Cuerpo", "gato", "senala", "Un estudio midió una sesión de mate tradicional, con quince cebadas. Sumó hasta doscientos setenta miligramos. Casi tres tazas de café.", G(forma="barras", titulo="Cafeína (mg)", unidad="mg", datos=[["1 taza de café", 95], ["Mate (15 cebadas)", 270]], fuente="MDPI Beverages 2026"), ["F28", "F27"], sfx="punch")
seg("R4 Cuerpo", "bastet", "indignada", "¡Pero repartidos en toda la tarde!", D(), ["F28"])
seg("R4 Cuerpo", "gato", "explica", "Eso es verdad. Y la autoridad europea de alimentos dice que en un adulto sano, hasta cuatrocientos miligramos al día no preocupan. En el embarazo, la mitad.", G(forma="barras", titulo="Cafeína al día sin problema (EFSA)", unidad="mg", datos=[["Adulto sano", 400], ["Embarazo", 200]], fuente="EFSA 2015"), ["F30"])
seg("R4 Cuerpo", "gato", "dinero", "Lo bueno: una revisión enorme encontró que quien toma tres o cuatro tazas al día tiene cerca de un diecisiete por ciento menos riesgo de morir.", IMG("r4_estudio", "zoom_in"), ["F33"])
seg("R4 Cuerpo", "gato", "piensa", "Pero es una asociación. No prueba que el café sea la causa. Los mismos autores dicen que nadie empiece a tomar café por eso.", D(), ["F33"])
seg("R4 Cuerpo", "bastet", "preocupada", "Y lo malo me toca a mí. La agencia de cáncer de la OMS dice que las bebidas a más de sesenta y cinco grados probablemente causan cáncer de esófago.", IMG("r4_termometro", "zoom_in"), ["F32"])
seg("R4 Cuerpo", "bastet", "triste", "Y el mate muchas veces se toma así de caliente.", IMG("r4_termometro", "zoom_out"), ["F32"])
seg("R4 Cuerpo", "gato", "senala", "¿Ves? El mate es peligroso.", D())
seg("R4 Cuerpo", "bastet", "indignada", "No. El agua hirviendo es peligrosa. El mate frío no mostró ese efecto. Y tu café hirviendo cuenta igual, gatito.", D(), ["F32"])
seg("R4 Cuerpo", "gato", "piensa", "Bueno. Y el mío te quita el sueño. Con cien miligramos cerca de la hora de dormir, a algunos ya les cambia la noche.", IMG("r4_insomnio", "zoom_in"), ["F31"])
seg("R4 Cuerpo", "locutor", None, "¡Empate! ¡Un punto para cada uno!", M(2, 3, "EMPATE · 1 PUNTO C/U"), sfx="ko")
seg("R4 Cuerpo", "bastet", "senala", "Y si es la misma droga, adivina qué pasa cuando la dejas.", D())

# ── 6. ROUND 5: ADICCIÓN ──────────────────────────────────────────────────
seg("R5 Adiccion", "locutor", None, "¡Round cinco! ¡La adicción!", R(5, "¿GENERA ADICCIÓN?"), sfx="bell")
seg("R5 Adiccion", "gato", "explica", "La cafeína genera dependencia física. Si la dejas de golpe, entre las doce y las veinticuatro horas llega el dolor de cabeza.", IMG("r5_dolor_cabeza", "zoom_in"), ["F34"])
seg("R5 Adiccion", "gato", "senala", "Después, el cansancio y el mal humor. Lo peor llega entre el primer y el segundo día. Y puede durar hasta nueve días.", G(forma="barras", titulo="Abstinencia de cafeína", unidad="horas", datos=[["Empieza", 24], ["Pico", 51], ["Puede durar", 216]], fuente="Juliano & Griffiths 2004"), ["F34"])
seg("R5 Adiccion", "bastet", "envivo", "[confident] Yo eso nunca lo he sentido.", D())
seg("R5 Adiccion", "gato", "revela", "Porque nunca has dejado el mate. Es la misma molécula, Bastet. Tu abstinencia es igualita a la mía.", D(), ["F29", "F34"])
seg("R5 Adiccion", "bastet", "pregunta", "[sigh] Okay. Pero lo mío no es solo química. El mate es un ritual. Alguien ceba, pasa el mate, se conversa. Uno vuelve por la gente.", H("hero_07_ronda_mate"))
seg("R5 Adiccion", "gato", "dinero", "Y yo vuelvo por la gente de la cafetería. Aunque no les hable.", IMG("r5_cafeteria_solo", "zoom_in"))
seg("R5 Adiccion", "bastet", "senala", "[sarcastic] Eso se llama soledad, gatito.", D())
seg("R5 Adiccion", "locutor", None, "¡Punto para el café! ¡Por no esconderse con otro nombre!", M(3, 3, "PUNTO PARA EL CAFÉ"), sfx="ko")
seg("R5 Adiccion", "gato", "explica", "Empatados. Ahora hablemos de plata grande. De países enteros que viven de esto.", D())

# ── 7. ROUND 6: ECONOMÍA BUENA ────────────────────────────────────────────
seg("R6 Economia buena", "locutor", None, "¡Round seis! ¡Economía, lo bueno!", R(6, "ECONOMÍA: LO BUENO"), sfx="bell")
seg("R6 Economia buena", "gato", "explica", "En el mundo hay unos doce millones y medio de fincas de café. Y casi todas son pequeñas: el noventa y cinco por ciento tiene menos de cinco hectáreas.", IMG("r6_finca_pequena", "pan_right"), ["F35"])
seg("R6 Economia buena", "gato", "dinero", "Unos veinticinco millones de familias lo cultivan. Y unos ciento veinticinco millones de personas viven de él.", G(forma="barras", titulo="Quién vive del café", unidad="millones", datos=[["Fincas", 12.5], ["Familias", 25], ["Viven de él", 125]], fuente="Fairtrade · ICO"), ["F35", "F36"])
seg("R6 Economia buena", "gato", "revela", "Colombia lo convirtió en marca país. A finales de los cincuenta nació Juan Valdez, para representar a medio millón de caficultores.", IMG("r6_arriero_mula", "pan_left"), ["F43"])
seg("R6 Economia buena", "gato", "explica", "Y el Paisaje Cultural Cafetero es patrimonio de la humanidad desde dos mil once.", IMG("r6_eje_cafetero", "zoom_in"), ["F44"])
seg("R6 Economia buena", "bastet", "senala", "La yerba también tiene lo suyo. Argentina rompió su récord de exportación el año pasado: casi cincuenta y ocho millones de kilos.", IMG("r6_yerbal_exportacion", "pan_right"), ["F14"])
seg("R6 Economia buena", "bastet", "envivo", "Y en el Río de la Plata y el sur de Brasil, el mate es casi un documento de identidad.", IMG("r6_mate_identidad", "zoom_in"))
seg("R6 Economia buena", "gato", "dinero", "Lindo. Pero cuando hablamos de trabajo, el café juega en otra liga.", D())
seg("R6 Economia buena", "locutor", None, "¡Punto para el café!", M(4, 3, "PUNTO PARA EL CAFÉ"), sfx="ko")
seg("R6 Economia buena", "bastet", "preocupada", "Ya. Ahora cuenta la otra parte. La que no sale en los comerciales.", D())

# ── 8. ROUND 7: ECONOMÍA MALA (serio) ─────────────────────────────────────
seg("R7 Economia mala", "locutor", None, "Round siete. Economía, lo malo.", R(7, "ECONOMÍA: LO MALO"), sfx="bell_suave")
seg("R7 Economia mala", "gato", "piensa", "Esta parte no tiene chiste. De lo que pagas por tu café, al caficultor le llega más o menos entre el cinco y el quince por ciento.", H("hero_05_cosecha_cafe"), ["F37"])
seg("R7 Economia mala", "gato", "piensa", "Y por lo menos cinco millones y medio de caficultores viven bajo la línea de pobreza.", G(forma="barras", titulo="Al caficultor le llega…", unidad="% del precio final", datos=[["Estimación baja", 5], ["Estimación alta", 15]], fuente="IDH 2024 · U. Melbourne"), ["F37", "F36"])
seg("R7 Economia mala", "bastet", "triste", "En la yerba pasa lo mismo. A fines del año pasado, al productor le llegaba cerca del once por ciento del precio del paquete. Lo más bajo desde dos mil diecinueve.", H("hero_06_cosecha_yerba"), ["F38"])
seg("R7 Economia mala", "bastet", "triste", "Le pagaban la hoja verde a unos doscientos pesos el kilo. Y producirla cuesta más de cuatrocientos. Exportación récord, y el que la cosecha pierde plata.", G(forma="barras", titulo="Hoja verde de yerba (pesos/kg)", unidad="ARS/kg", datos=[["Le pagan", 200], ["Le cuesta producirla", 424]], fuente="CEPA · INYM 2025"), ["F39", "F14"])
seg("R7 Economia mala", "gato", "piensa", "Y encima viene el clima. Hay estudios que calculan que para dos mil cincuenta la tierra buena para el café podría caer a la mitad.", IMG("r7_clima_seco", "zoom_in"), ["F40"])
seg("R7 Economia mala", "bastet", "preocupada", "Y en los dos cultivos hay trabajo precario. Estados Unidos lista el café con trabajo infantil en varios países.", IMG("r7_manos_cosecha", "zoom_in"), ["F41"])
seg("R7 Economia mala", "bastet", "triste", "Y en la cosecha de yerba, los tareferos muchas veces trabajan a destajo y sin contrato.", IMG("r7_tarefero", "pan_left"), ["F42"])
seg("R7 Economia mala", "gato", "piensa", "Este round no lo gana ninguno de los dos.", D(serio=True))
seg("R7 Economia mala", "bastet", "triste", "Lo pierde el que cosecha.", D(serio=True))
seg("R7 Economia mala", "locutor", None, "Sin puntos.", M(4, 3, "SIN PUNTOS · PIERDE EL PRODUCTOR"), sfx="bell_suave")
seg("R7 Economia mala", "gato", "explica", "Respira. Que falta el round que de verdad importa.", D())

# ── 9. ROUND 8: ¿CUÁL ES MÁS RICO? ────────────────────────────────────────
seg("R8 Sabor", "locutor", None, "¡Round ocho! ¡Cuál es más rico!", R(8, "¿CUÁL ES MÁS RICO?"), sfx="bell")
seg("R8 Sabor", "bastet", "pregunta", "¿Cuál es más rico? Objetivamente, ninguno. Así que contemos votos.", D())
seg("R8 Sabor", "gato", "dinero", "Votos en kilos. Finlandia: unos doce kilos de café por persona al año. Campeones del mundo.", G(forma="barras", titulo="Kilos por persona al año", unidad="kg", datos=[["Finlandia (café)", 12], ["Uruguay (yerba)", 10], ["Argentina (yerba)", 6.5]], fuente="ICO · Statista · INYM"), ["F19", "F17", "F18"])
seg("R8 Sabor", "bastet", "senala", "Uruguay: unos diez kilos de yerba por persona. Y eso que casi no la cultivan.", IMG("r8_uruguay_rambla", "pan_right"), ["F17"])
seg("R8 Sabor", "gato", "revela", "Doce contra diez. Gano yo.", D())
seg("R8 Sabor", "bastet", "envivo", "Pero el mate se pasa de mano en mano. El que ceba cuida a los demás. Eso no se mide en kilos.", H("hero_07_ronda_mate", offset=4.0))
seg("R8 Sabor", "gato", "piensa", "Eso fue un golpe bajo.", D(), sfx="punch")
seg("R8 Sabor", "locutor", None, "¡Punto para el mate!", M(4, 4, "PUNTO PARA EL MATE"), sfx="ko")

# ── 10. RESULTADO FINAL + CTA ─────────────────────────────────────────────
seg("FINAL", "locutor", None, "¡Resultado final! ¡Cuatro a cuatro! ¡Empate técnico!", H("hero_08_final_empate", offset=3.0), sfx="crowd")
seg("FINAL", "gato", "senala", "Empate. Que conste que el café ganó en producción, en trabajo y en honestidad.", D())
seg("FINAL", "bastet", "senala", "[sarcastic] Y el mate en historia, en precio y en amigos. Además, lo tuyo también es cafeína.", D())
seg("FINAL", "gato", "indignado", "Y lo tuyo es cafeína con bombilla.", D())
seg("FINAL", "bastet", "pregunta", "Entonces que decidan ellos.", D())
seg("FINAL", "gato", "explica", "Comenta si eres team café o team mate. Y si te gustó la pelea, suscríbete. La revancha la eliges tú.", {"t": "endscreen"})
seg("FINAL", "bastet", "envivo", "[laughs] Y mira el video que sigue. Chao, gatito.", {"t": "endscreen", "cola": 14.0})


def _palabras(t):
    import re
    return len(re.sub(r"\[[^\]]+\]", "", t).split())


def main():
    base = Path(__file__).parent
    for i, s in enumerate(S, 1):
        s["n"] = i
    data = {"titulo": "MATE vs CAFÉ", "segmentos": S}
    (base / "guion.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    total = sum(_palabras(s["texto"]) for s in S)
    lines = ["# GUION — MATE VS CAFÉ (v2, final de trabajo)", "",
             f"Palabras habladas: **{total}** → ~{total/150:.1f} min a 150 ppm (+ round cards, marcadores y cola ≈ +1 min).", "",
             "Formato: `[ESCENA #] [PERSONAJE] [TEXTO HABLADO] [VISUAL] [DURACIÓN EST.] [FUENTE]`", "",
             "Pronunciación ElevenLabs: yerba (yér-ba), Etiopía, teobromina, Hernandarias, Murad cuarto, sufíes, tareferos. Números ≥1000 se deletrean solos (num_es). Tags [sarcastic]/[laughs] SOLO en Bastet (v3); el Gato (v2) no los lleva.", ""]
    ronda = None
    for s in S:
        if s["ronda"] != ronda:
            ronda = s["ronda"]
            lines += ["", f"## {ronda}", ""]
        v = s["visual"]
        vdesc = v["t"] + (":" + str(v.get("clip") or v.get("img") or v.get("nombre") or v.get("lado") or (v.get("spec") or {}).get("titulo") or v.get("msg") or "")) if v else ""
        dur = _palabras(s["texto"]) / 2.5
        lines.append(f"[{s['n']}] [{s['quien'].upper()}{'/'+s['pose'] if s['pose'] else ''}] {s['texto']} [{vdesc}] [{dur:.0f}s] [{', '.join(s['fuentes']) or '—'}]")
    (base / "GUION.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(S)} segmentos · {total} palabras · ~{total/150:.1f} min de voz")


if __name__ == "__main__":
    main()

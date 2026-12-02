# -*- coding: utf-8 -*-
"""GUION v2 — "Del Sol Invicto a tu aguinaldo" (Navidad, Janucá, Saturnalia, Yule, Inti Raymi, LatAm, economía).
Narra el Profesor Gato (voz luigi v2) desde el set del GATO-CAST; Bastet (voz Aline v3) entra como la escéptica.
Visual: E = set GATO-CAST (clips de Luigi, rotan y siguen continuos) · BA = Bastet (clip o sprite) · H = hero clip
nuevo (Veo) · IMG = ilustración pixel + dato · G = gráfica · C = tarjeta de capítulo (con la "era" del viaje).
Genera guion.json y GUION.md:  python guion_data.py
"""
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
def era(txt):
    ERA["v"] = txt
def seg(ronda, quien, pose, texto, visual, fuentes=(), sfx=None):
    S.append({"ronda": ronda, "quien": quien, "pose": pose, "texto": texto, "visual": visual,
              "fuentes": list(fuentes), "sfx": sfx, "era": ERA["v"]})
g = lambda *a, **k: seg(*a[:1], "gato", None, *a[1:], **k)

# ── 0. COLD OPEN ──────────────────────────────────────────────────────────
era("ROMA · AÑO 354")
seg("HOOK", "gato", None, "Roma, año trescientos cincuenta y cuatro. Un copista termina un calendario de lujo para un aristócrata.", H("hero_01_roma_354"), ["N07"])
seg("HOOK", "gato", None, "En la página de diciembre, junto al día veinticinco, anota una fiesta enorme: treinta carreras de carros en el circo. El motivo: el nacimiento del Invicto.", IMG("r3_cronografo", "zoom_in"), ["N07"])
seg("HOOK", "gato", None, "Y unas páginas más adelante, en el mismo libro, aparece otra nota para ese mismo día: nació Cristo en Belén.", IMG("r0_belen_manuscrito", "zoom_in"), ["N07"])
seg("HOOK", "bastet", "asombrada", "[shocked] Espera, espera. ¿El mismo día y en el mismo libro? Entonces la Navidad es robada.", BA("microphone"))
seg("HOOK", "gato", None, "Esa es la pregunta de hoy. Y la respuesta es mucho más interesante que un sí o un no.", E("ojo"))
seg("HOOK", "gato", None, "Del Sol Invicto a tu aguinaldo", {"t": "titulo"}, sfx="bell")
seg("HOOK", "gato", None, "Vamos a viajar cinco mil años. Romanos, judíos, vikingos, puritanos que multaban a la gente por celebrar, el señor que inventó la tarjeta de Navidad… y tu aguinaldo.", E("navidad"))
seg("HOOK", "gato", None, "Soy el Profesor Gato. Ponte cómodo, que esta va larga.", E("navidad"))

# ── 1. LA NOCHE MÁS LARGA ─────────────────────────────────────────────────
era("HACE 5.000 AÑOS")
seg("C1 Noche", "gato", None, "Capítulo uno. La noche más larga.", C(1, "LA NOCHE MÁS LARGA"), sfx="bell")
seg("C1 Noche", "gato", None, "Antes de cualquier dios, de cualquier pesebre y de cualquier centro comercial, hay un dato astronómico. A finales de diciembre, en el hemisferio norte, llega la noche más larga del año.", E("hablando"), ["N01"])
seg("C1 Noche", "gato", None, "Ese día, en Helsinki, el sol dura menos de seis horas. En Estocolmo, unas seis. Para un campesino de hace miles de años, eso no era poesía. Era miedo.", G(forma="barras", titulo="Horas de luz el día del solsticio de diciembre", unidad="h", datos=[["Helsinki", 5.8], ["Estocolmo", 6.1], ["Quito", 12.1], ["Ushuaia", 17.3]], fuente="timeanddate · Wikipedia"), ["N02"])
seg("C1 Noche", "gato", None, "Imagínate: la comida guardada se acaba, hace frío, y el sol parece que se está apagando. Y de pronto, después de esa noche, los días empiezan a crecer otra vez.", IMG("r1_aldea_invierno", "pan_right"))
seg("C1 Noche", "gato", None, "Ese es el origen de casi todo lo que vas a ver hoy: celebrar que la luz vuelve.", E("asiente"))
seg("C1 Noche", "gato", None, "Y hay una prueba hecha de piedra. En Irlanda está Newgrange, una tumba construida hace unos cinco mil doscientos años. Es más antigua que las pirámides de Egipto.", H("hero_02_newgrange"), ["N03"])
seg("C1 Noche", "gato", None, "Sobre la entrada tiene una pequeña ventana. Y en los amaneceres del solsticio de invierno, el sol entra por ahí y alumbra el pasillo hasta el fondo de la cámara.", IMG("r1_newgrange_interior", "zoom_in"), ["N03"])
seg("C1 Noche", "gato", None, "Hace cinco mil años, alguien levantó una montaña de piedra para atrapar exactamente ese rayo de luz. Así de importante era.", E("sorprendido"), ["N03"])
seg("C1 Noche", "gato", None, "Y no era cosa solo de Europa. En Irán, esa misma noche se celebra Yalda: la familia se queda despierta hasta el amanecer, con granadas y sandía, frutas rojas como el sol que va a volver.", H("hero_14_yalda"), ["N29"])
seg("C1 Noche", "gato", None, "Y se leen poemas de Hafez, abriendo el libro al azar como si fuera un oráculo. La Unesco la declaró patrimonio inmaterial en dos mil veintidós, junto con Afganistán.", IMG("r1_yalda_hafez", "zoom_in"), ["N29"])
seg("C1 Noche", "gato", None, "En China está el Dongzhi, la fiesta del solsticio. En el norte se comen empanaditas, los dumplings, y en el sur unas bolitas dulces de arroz. Hay un dicho que asegura que es más importante que el Año Nuevo.", IMG("r1_dongzhi", "pan_right"), ["N30"])
seg("C1 Noche", "gato", None, "Irlanda, Irán, China. Pueblos que no se conocían, haciendo lo mismo la misma noche: comer juntos y esperar la luz.", E("revela"))
seg("C1 Noche", "bastet", "pregunta", "Bueno, pero eso es en Irlanda. Aquí en Latinoamérica, en diciembre, lo que hay es calor.", BA("sprite", fondo="set_bastet"))
seg("C1 Noche", "gato", None, "Guarda esa idea, que vuelve y es una de las claves del video. Primero vamos a Roma, que ahí empieza el desorden.", E("senala"))

# ── 2. SATURNALIA ─────────────────────────────────────────────────────────
era("ROMA · SIGLO I a.C.")
seg("C2 Saturnalia", "gato", None, "Capítulo dos. Roma: la fiesta al revés.", C(2, "ROMA: LA FIESTA AL REVÉS"), sfx="bell")
seg("C2 Saturnalia", "gato", None, "Diecisiete de diciembre. En Roma empieza la Saturnalia, la fiesta del dios Saturno. Y era, básicamente, el puente festivo más largo del imperio.", H("hero_03_saturnalia"), ["N04"])
seg("C2 Saturnalia", "gato", None, "Al principio era un solo día. Pero en tiempos de Cicerón ya duraba una semana: del diecisiete al veintitrés. Augusto intentó recortarla a tres días. Calígula, a cinco.", G(forma="barras", titulo="¿Cuántos días duraba la Saturnalia?", unidad="días", datos=[["Lo que quería Augusto", 3], ["Lo que permitió Calígula", 5], ["Lo que hacía la gente", 7]], fuente="Encyclopaedia Romana · Wikipedia"), ["N04"])
seg("C2 Saturnalia", "gato", None, "¿Y la gente? Siguió celebrando siete días. Nadie le hizo caso al emperador.", E("rie"), ["N04"])
seg("C2 Saturnalia", "gato", None, "Lo más loco era la inversión de roles. Los amos se ponían el gorro de los esclavos liberados, y durante esos días se podía hablar sin miedo al castigo.", IMG("r2_mundo_al_reves", "pan_left"), ["N05"])
seg("C2 Saturnalia", "gato", None, "Y había regalos. Velas, y unas figuritas de cera o de barro que se compraban en un mercado especial. También regalos de broma, que el poeta Marcial dejó anotados.", IMG("r2_sigillaria", "zoom_in"), ["N05"])
seg("C2 Saturnalia", "gato", None, "Banquetes, regalos, velas, la ciudad entera de fiesta en diciembre. Te suena, ¿no?", E("hablando"))
seg("C2 Saturnalia", "bastet", "eureka", "[sarcastic] Me suena a mi familia el veinticuatro.", BA("envivo"))
seg("C2 Saturnalia", "gato", None, "Pero hay un detalle que casi nadie cuenta: la Saturnalia terminaba el veintitrés. No el veinticinco.", E("pensativo"), ["N04", "N08"])

# ── 3. SOL INVICTO ────────────────────────────────────────────────────────
era("ROMA · 274–354 d.C.")
seg("C3 Sol", "gato", None, "Capítulo tres. El Sol Invicto.", C(3, "EL SOL INVICTO"), sfx="bell")
seg("C3 Sol", "gato", None, "Año doscientos setenta y cuatro. El emperador Aureliano acaba de reunificar un imperio que se caía a pedazos. Y le construye en Roma un gran templo al Sol.", H("hero_04_sol_invicto"), ["N06"])
seg("C3 Sol", "gato", None, "El Sol se vuelve el gran protector del emperador y del ejército. Aparece en monedas, con su corona de rayos.", IMG("r3_moneda_sol", "zoom_in"), ["N06"])
seg("C3 Sol", "gato", None, "Aquí viene la frase que se repite en todas las redes: que Aureliano inauguró su templo un veinticinco de diciembre.", E("hablando"), ["N06"])
seg("C3 Sol", "gato", None, "Pues no hay ninguna fuente antigua que diga en qué día lo inauguró. Es una tradición, no un dato.", E("senala"), ["N06"])
seg("C3 Sol", "gato", None, "Lo que sí existe es el calendario del principio, el del año trescientos cincuenta y cuatro. Ahí, el veinticinco de diciembre dice: nacimiento del Invicto, con treinta carreras.", IMG("r3_cronografo", "pan_right"), ["N07"])
seg("C3 Sol", "gato", None, "Y en la lista de mártires del mismo libro: Cristo nació el veinticinco de diciembre. Es la mención más antigua que se conserva de la Navidad en esa fecha.", IMG("r0_belen_manuscrito", "pan_left"), ["N07"])
seg("C3 Sol", "bastet", "indignada", "O sea que sí la copiaron.", BA("sprite", fondo="set_bastet"))
seg("C3 Sol", "gato", None, "Calma, que aquí los historiadores se pelean de verdad. Hay dos teorías.", E("enfasis"), ["N08"])
seg("C3 Sol", "gato", None, "Teoría uno: los cristianos pusieron su fiesta encima de las fiestas paganas del invierno, para competir con ellas. Es la que todo el mundo repite.", IMG("r3_teoria_paganos", "zoom_in"), ["N08"])
seg("C3 Sol", "gato", None, "Teoría dos, la del cálculo. Algunos cristianos antiguos creían que Jesús había sido concebido un veinticinco de marzo. Súmale nueve meses. ¿Qué te da?", IMG("r3_teoria_calculo", "zoom_in"), ["N08"])
seg("C3 Sol", "bastet", "eureka", "El veinticinco de diciembre… ah, mira.", BA("microphone"))
seg("C3 Sol", "gato", None, "Y en Oriente hicieron otra cuenta y les dio el seis de enero. Por eso hay iglesias que ponen la fiesta grande ese día.", E("hablando"), ["N08"])
seg("C3 Sol", "gato", None, "¿Cuál es la buena? Los expertos todavía no se ponen de acuerdo. Lo más probable es que pesaran las dos cosas: un cálculo teológico, y un calendario que ya estaba lleno de luz y de fiesta.", E("pensativo"), ["N08"])
seg("C3 Sol", "gato", None, "Así que robo, lo que se dice robo, no es. Pero tampoco cayó del cielo. Y mientras Roma discutía fechas, en Jerusalén había un pueblo que llevaba siglos encendiendo luces en invierno.", E("navidad"))

# ── 4. JANUCÁ ─────────────────────────────────────────────────────────────
era("JERUSALÉN · 164 a.C.")
seg("C4 Januca", "gato", None, "Capítulo cuatro. Janucá, la fiesta de las luces.", C(4, "JANUCÁ: LA FIESTA DE LAS LUCES"), sfx="bell")
seg("C4 Januca", "gato", None, "Jerusalén, año ciento sesenta y cuatro antes de Cristo. El rey Antíoco cuarto, de la dinastía griega de los seléucidas, había profanado el Templo y prohibido practicar el judaísmo.", IMG("r4_templo_profanado", "zoom_in"), ["N09"])
seg("C4 Januca", "gato", None, "Un grupo de rebeldes, los Macabeos, se levantó contra él, lo derrotó y volvió a dedicar el Templo. Fue el veinticinco de Kislev, un mes del calendario hebreo.", IMG("r4_macabeos", "pan_right"), ["N09"])
seg("C4 Januca", "gato", None, "Janucá significa justamente eso: dedicación. Y se celebra durante ocho noches, encendiendo una vela más cada noche.", H("hero_05_januca"), ["N09"])
seg("C4 Januca", "gato", None, "La historia más famosa es la del aceite: encontraron una sola jarrita pura, que alcanzaba para un día, y la llama duró ocho.", IMG("r4_jarra_aceite", "zoom_in"), ["N10"])
seg("C4 Januca", "gato", None, "Dato curioso: ese milagro no aparece en los libros de los Macabeos. Se escribe por primera vez siglos después, en el Talmud. Con el tiempo, la fiesta pasó de recordar una victoria militar a celebrar la luz.", E("ojo"), ["N10"])
seg("C4 Januca", "gato", None, "Y como el calendario hebreo se guía por la luna, Janucá se mueve. Este año empieza al atardecer del cuatro de diciembre y termina el doce.", IMG("r4_janukia_ventana", "zoom_in"), ["N11"])
seg("C4 Januca", "gato", None, "En América Latina, la comunidad judía más grande está en Argentina: unas doscientas cincuenta mil personas. Y en Buenos Aires encienden una janukiá gigante en plena plaza pública.", IMG("r4_januca_plaza", "pan_left"), ["N12"])
seg("C4 Januca", "bastet", "senala", "Una aclaración importante: Janucá no es la Navidad judía. Es otra fiesta, con otra historia. Solo coinciden en la fecha y en las luces.", BA("envivo"))
seg("C4 Januca", "gato", None, "Exacto. Y es más antigua que la Navidad. Ahora vámonos al norte, que llegan los vikingos.", E("asiente"))

# ── 5. YULE, ÁRBOL Y PURITANOS ────────────────────────────────────────────
era("EUROPA · SIGLOS X–XVII")
seg("C5 Norte", "gato", None, "Capítulo cinco. Vikingos, árboles y puritanos.", C(5, "VIKINGOS, ÁRBOLES Y PURITANOS"), sfx="bell")
seg("C5 Norte", "gato", None, "En el norte de Europa, los pueblos germánicos tenían su propia fiesta de invierno: el Yule, o Jól. De ahí viene la palabra que todavía se usa en Suecia o en Dinamarca para decir Navidad.", H("hero_06_yule"), ["N13"])
seg("C5 Norte", "gato", None, "Según una saga, un rey de Noruega, Haakon el Bueno, mandó mover el Jól para que coincidiera con la Navidad cristiana. Una forma elegante de fusionar fiestas sin pelear.", IMG("r5_haakon", "zoom_in"), ["N13"])
seg("C5 Norte", "gato", None, "Ahora, qué se hacía exactamente en el Yule original, eso los historiadores lo discuten bastante. Lo que sobrevive seguro es el nombre y la idea: fiesta grande en lo más oscuro del invierno.", E("pensativo"), ["N13"])
seg("C5 Norte", "gato", None, "El árbol llega mucho después. Tallin y Riga se pelean el título del primer árbol público, en mil cuatrocientos cuarenta y uno y en mil quinientos diez.", IMG("r5_arbol_plaza", "pan_right"), ["N14"])
seg("C5 Norte", "gato", None, "La primera descripción escrita de un árbol dentro de una casa es de Estrasburgo, en mil seiscientos cinco.", IMG("r5_arbol_casa", "zoom_in"), ["N14"])
seg("C5 Norte", "gato", None, "Pero el que lo volvió moda mundial fue un grabado de mil ochocientos cuarenta y ocho: la reina Victoria y el príncipe Alberto, que era alemán, alrededor de su árbol. Todo el mundo quiso uno igual.", IMG("r5_victoria_arbol", "zoom_in"), ["N14"])
seg("C5 Norte", "gato", None, "Y ahora, mi parte favorita. En mil seiscientos cuarenta y siete, el Parlamento de Inglaterra, dominado por los puritanos, prohibió la Navidad.", H("hero_07_puritanos"), ["N15"])
seg("C5 Norte", "gato", None, "Decían que era una fiesta de excesos, sin base en la Biblia. Y en Massachusetts, desde mil seiscientos cincuenta y nueve, celebrar la Navidad te costaba una multa de cinco chelines.", IMG("r5_multa", "zoom_in"), ["N15"])
seg("C5 Norte", "bastet", "asombrada", "¿Multa por celebrar? ¿Y qué hacían, mandar a alguien a revisar quién estaba de fiesta?", BA("asustada"))
seg("C5 Norte", "gato", None, "Casi. La prohibición inglesa duró hasta mil seiscientos sesenta, y la de Massachusetts hasta mil seiscientos ochenta y uno. La Navidad sobrevivió. Pero todavía le faltaba algo para ser la de hoy.", E("rie"), ["N15"])

# ── 6. LA NAVIDAD MODERNA ─────────────────────────────────────────────────
era("LONDRES · NUEVA YORK · SIGLO XIX")
seg("C6 Moderna", "gato", None, "Capítulo seis. La Navidad moderna se inventa.", C(6, "LA NAVIDAD MODERNA SE INVENTA"), sfx="bell")
seg("C6 Moderna", "gato", None, "Londres, diecinueve de diciembre de mil ochocientos cuarenta y tres. Charles Dickens publica Canción de Navidad, la historia del tacaño Scrooge y sus tres fantasmas.", H("hero_08_dickens"), ["N16"])
seg("C6 Moderna", "gato", None, "Imprimieron seis mil ejemplares. Para Nochebuena ya no quedaba ninguno. Y el libro le dio a la Navidad un tono nuevo: familia, generosidad, mesa compartida.", IMG("r6_libro_dickens", "zoom_in"), ["N16"])
seg("C6 Moderna", "gato", None, "Ese mismo año, un funcionario inglés llamado Henry Cole mandó imprimir la primera tarjeta de Navidad comercial. Costaba un chelín, que era caro, y se vendió mal. Hoy se mandan millones.", IMG("r6_tarjeta", "zoom_in"), ["N17"])
seg("C6 Moderna", "gato", None, "Y faltaba el protagonista. ¿De dónde salió Santa Claus?", E("ojo"))
seg("C6 Moderna", "gato", None, "Empieza con San Nicolás, un obispo del siglo cuarto en Mira, en lo que hoy es Turquía, famoso por dar regalos en secreto.", IMG("r6_san_nicolas", "pan_right"), ["N18"])
seg("C6 Moderna", "gato", None, "Los holandeses lo llamaban Sinterklaas. Lo llevaron a Nueva York, y ahí el nombre se deformó hasta quedar en Santa Claus.", IMG("r6_sinterklaas", "zoom_in"), ["N18"])
seg("C6 Moderna", "gato", None, "En mil ochocientos veintitrés, un poema le dio el trineo y los renos. Y desde mil ochocientos sesenta y tres, el caricaturista Thomas Nast lo dibujó gordito, barbudo y viviendo en el Polo Norte.", IMG("r6_nast_santa", "zoom_in"), ["N18"])
seg("C6 Moderna", "bastet", "pregunta", "Y después Coca-Cola lo pintó de rojo, ¿verdad?", BA("sprite", fondo="set_bastet"))
seg("C6 Moderna", "gato", None, "Ese es el mito más famoso de diciembre. Coca-Cola contrató en mil novecientos treinta y uno a un ilustrador, Haddon Sundblom, y sus anuncios hicieron popularísimo a ese Santa sonriente. Pero Santa ya vestía de rojo desde mucho antes.", E("enfasis"), ["N18"])
seg("C6 Moderna", "gato", None, "Y un episodio que muestra el poder de esta fecha. Navidad de mil novecientos catorce, Primera Guerra Mundial. En buena parte del frente, soldados británicos y alemanes dejaron de dispararse.", IMG("r6_tregua_1914", "pan_right"), ["N33"])
seg("C6 Moderna", "gato", None, "Salieron de las trincheras, se regalaron cigarrillos y comida, y aprovecharon para enterrar a sus muertos. Se habla de partidos de fútbol en tierra de nadie: hubo partiditos informales, pero el gran partido organizado no está bien documentado.", E("triste"), ["N33"])
seg("C6 Moderna", "gato", None, "Esa tregua no se repitió en toda la guerra.", E("serio"), ["N33"])
seg("C6 Moderna", "gato", None, "Y la lista de fiestas de diciembre sigue creciendo. En mil novecientos sesenta y seis, en Estados Unidos, el profesor Maulana Karenga creó Kwanzaa: siete días, del veintiséis de diciembre al primero de enero, con una vela por noche y un principio por día, como la unidad o el trabajo colectivo.", IMG("r6_kwanzaa", "zoom_in"), ["N31"])
seg("C6 Moderna", "gato", None, "Así que la Navidad de las películas, con nieve, árbol, tarjetas y Santa, es en buena parte un invento del siglo diecinueve. Y es un invento del norte. Que nos lleva directo a la pregunta de Bastet.", E("hablando"))

# ── 7. HEMISFERIO SUR ─────────────────────────────────────────────────────
era("HEMISFERIO SUR")
seg("C7 Sur", "gato", None, "Capítulo siete. ¿Y si diciembre es verano?", C(7, "¿Y SI DICIEMBRE ES VERANO?"), sfx="bell")
seg("C7 Sur", "gato", None, "Mientras en Helsinki el sol dura menos de seis horas, en Ushuaia, en la punta sur de Argentina, ese mismo día tiene más de diecisiete horas de luz. Es el día más largo del año.", IMG("r7_mapa_hemisferios", "zoom_in"), ["N01", "N02"])
seg("C7 Sur", "gato", None, "Por eso en Buenos Aires, en Santiago, en Río o en Sídney, la Navidad se pasa con calor, ventilador, piscina o playa… y con un Papá Noel sudando debajo del abrigo de piel.", H("hero_10_navidad_playa"))
seg("C7 Sur", "bastet", "eureka", "[laughs] Pobre señor.", BA("envivo"))
seg("C7 Sur", "gato", None, "Y aquí viene lo bonito. Los pueblos del sur también celebraban el regreso del sol. Pero lo hacían en junio, que es su invierno.", E("revela"))
seg("C7 Sur", "gato", None, "Los incas tenían el Inti Raymi, la fiesta del Sol, en el solsticio de invierno andino: el veinticuatro de junio, en Cusco. Viene del siglo quince, de la época de Pachacútec.", H("hero_11_inti_raymi"), ["N20"])
seg("C7 Sur", "gato", None, "Los españoles la prohibieron. Y desde mil novecientos cuarenta y cuatro se vuelve a representar cada año en Sacsayhuamán.", IMG("r7_sacsayhuaman", "pan_left"), ["N20"])
seg("C7 Sur", "gato", None, "¿Te das cuenta? Es la misma idea de Newgrange: celebrar que la luz vuelve. Solo que en el sur eso pasa en junio. La Navidad en diciembre es un calendario del norte que llegó en barco.", E("sorprendido"))

# ── 8. LATINOAMÉRICA ──────────────────────────────────────────────────────
era("AMÉRICA LATINA · HOY")
seg("C8 LatAm", "gato", None, "Capítulo ocho. Cómo lo celebramos nosotros.", C(8, "CÓMO LO CELEBRAMOS NOSOTROS"), sfx="bell")
seg("C8 LatAm", "gato", None, "Y aun así, Latinoamérica agarró esa Navidad del norte y la volvió suya. Hagamos el recorrido.", E("navidad"))
seg("C8 LatAm", "gato", None, "En México están las posadas, del dieciséis al veinticuatro de diciembre: se recrea a María y José pidiendo alojamiento, con cantos, ponche y piñata.", H("hero_12_posada"), ["N21"])
seg("C8 LatAm", "gato", None, "Su origen se liga al convento de Acolman, donde en mil quinientos ochenta y siete un fraile agustino consiguió permiso del papa para celebrar las misas de aguinaldo.", IMG("r8_acolman", "zoom_in"), ["N21"])
seg("C8 LatAm", "gato", None, "En Colombia, en esas mismas fechas, se reza la Novena de Aguinaldos. Y lo curioso: la escribió un fraile de Quito, en el siglo dieciocho.", IMG("r8_novena", "pan_right"), ["N22"])
seg("C8 LatAm", "bastet", "indignada", "¿Un ecuatoriano? Eso no se lo digas a un colombiano en diciembre.", BA("microphone"))
seg("C8 LatAm", "gato", None, "Antes de eso, el siete de diciembre, Colombia prende el Día de las Velitas: velas y faroles en las calles, en la víspera de la Inmaculada Concepción, un dogma que se proclamó en mil ochocientos cincuenta y cuatro.", IMG("r8_velitas", "zoom_in"), ["N23"])
seg("C8 LatAm", "gato", None, "En Venezuela, diciembre huele a hallaca: masa de maíz rellena de guiso y envuelta en hoja de plátano. Hacerlas es un trabajo de toda la familia, en cadena, y el país ya inició el trámite para pedir que la Unesco la reconozca como patrimonio.", IMG("r8_hallacas", "pan_left"), ["N32"])
seg("C8 LatAm", "gato", None, "Y Puerto Rico presume la Navidad más larga del mundo: parrandas que van de casa en casa cantando hasta el amanecer, desde noviembre hasta las Fiestas de la Calle San Sebastián, ya en enero.", IMG("r8_parranda", "pan_right"), ["N35"])
seg("C8 LatAm", "gato", None, "En Perú, el panetón es casi religión: comen más de un kilo por persona al año. Más que en Italia, que es de donde viene.", G(forma="barras", titulo="Panetón por persona al año", unidad="kg", datos=[["Perú", 1.3], ["Italia", 1.2]], fuente="Nestlé Perú vía La República"), ["N24"])
seg("C8 LatAm", "gato", None, "Para cerrar el año están las doce uvas a medianoche, que llegaron de España. Su origen se discute: hay crónicas de Madrid en la década de mil ochocientos ochenta, y una cosecha que sobró en Alicante en mil novecientos nueve la volvió costumbre.", IMG("r8_uvas", "zoom_in"), ["N25"])
seg("C8 LatAm", "gato", None, "Y todavía falta el seis de enero, los Reyes Magos, que en muchos países es el día de los regalos. Y los ortodoxos, que celebran la Navidad el siete de enero: unos doscientos cincuenta millones de cristianos.", IMG("r8_reyes", "pan_left"), ["N19"])
seg("C8 LatAm", "gato", None, "Diciembre en Latinoamérica no es una fiesta. Es una temporada entera. Y eso tiene un costo… y un negocio.", E("hablando"))

# ── 9. ECONOMÍA ───────────────────────────────────────────────────────────
era("LA ECONOMÍA · 2025")
seg("C9 Economia", "gato", None, "Capítulo nueve. El negocio de la luz.", C(9, "EL NEGOCIO DE LA LUZ"), sfx="coins")
seg("C9 Economia", "gato", None, "En Estados Unidos, las compras de noviembre y diciembre del año pasado pasaron por primera vez el billón de dólares. Un millón de millones.", G(forma="numero", titulo="Compras de fin de año en EE.UU. (nov–dic 2025)", unidad="billón de USD", datos=[["primera vez en la historia", 1.0]], fuente="NRF 2026"), ["N26"], sfx="coins")
seg("C9 Economia", "gato", None, "Por eso las tiendas pasan el año entero esperando diciembre.", E("dinero"))
seg("C9 Economia", "gato", None, "Y el marketing hasta puede inventar tradiciones. En Japón, en mil novecientos setenta y cuatro, una cadena de pollo frito lanzó la campaña Kentucky para Navidad. Hoy, comer pollo frito en Nochebuena es costumbre allá, y es el día de más ventas del año para la cadena.", IMG("r9_pollo_japon", "zoom_in"), ["N34"])
seg("C9 Economia", "bastet", "eureka", "[laughs] Pollo frito en Navidad. Esa tradición sí la apruebo.", BA("envivo"))
seg("C9 Economia", "gato", None, "En América Latina, el motor se llama aguinaldo. En México, la ley obliga a pagar al menos quince días de salario antes del veinte de diciembre. En Brasil existe el décimo tercer sueldo. En Argentina, el medio aguinaldo. En Colombia, la prima.", G(forma="barras", titulo="Salario extra de fin de año (días)", unidad="días", datos=[["México (mínimo)", 15], ["Colombia (prima)", 15], ["Argentina (½ aguinaldo)", 15], ["Brasil (13º sueldo)", 30]], fuente="PROFEDET · Bloomberg Línea"), ["N27"])
seg("C9 Economia", "gato", None, "Es plata que entra justo cuando se dispara el gasto: regalos, cenas, viajes y ropa para el treinta y uno.", IMG("r9_mercado_diciembre", "pan_right"))
seg("C9 Economia", "gato", None, "Y del norte también llega dinero. Las remesas a México bajaron casi cinco por ciento el año pasado, pero en diciembre crecieron casi dos por ciento. En diciembre, la familia que está lejos también quiere estar presente.", G(forma="barras", titulo="Remesas a México: cambio anual", unidad="%", datos=[["Todo 2025 (bajaron)", 4.6], ["Diciembre (subieron)", 1.9]], fuente="Banxico"), ["N28"])
seg("C9 Economia", "gato", None, "El problema es enero. Nos gastamos el aguinaldo, a veces más de lo que tenemos, y la tarjeta de crédito pasa la cuenta en la famosa cuesta de enero.", E("serio"))
seg("C9 Economia", "bastet", "triste", "[sigh] La cuesta de enero sí que es una tradición milenaria.", BA("sprite", fondo="set_bastet"))
seg("C9 Economia", "gato", None, "Esa la inventamos nosotros solitos. Sin ayuda de los romanos.", E("rie"))

# ── 10. CIERRE ────────────────────────────────────────────────────────────
era("HOY")
seg("FINAL", "gato", None, "Entonces, ¿la Navidad es robada? No exactamente. Es una mezcla.", E("navidad"))
seg("FINAL", "gato", None, "Tiene un cálculo de los primeros cristianos, la fiesta al revés de los romanos, el nombre de los vikingos, el árbol de los alemanes, el Santa de Nueva York, la tarjeta de un inglés… y el aguinaldo de tu jefe.", IMG("r10_collage", "zoom_out"))
seg("FINAL", "gato", None, "Pero debajo de todo hay algo mucho más viejo. Hace cinco mil años, en la noche más larga, alguien se juntó con los suyos para esperar que volviera la luz.", H("hero_13_final"))
seg("FINAL", "gato", None, "Romanos, judíos, incas, vikingos, posadas, novenas. Cambian los nombres y cambian las fechas. La idea es la misma: no pasar la oscuridad solos.", E("navidad"))
seg("FINAL", "bastet", "triste", "Eso estuvo bonito, gatito. Casi lloro.", BA("envivo"))
seg("FINAL", "gato", None, "Cuéntame en los comentarios cómo se celebra diciembre en tu país, y qué tradición te parece la más rara. Si te gustó el viaje, suscríbete. Felices fiestas, celebres lo que celebres.", {"t": "endscreen"})
seg("FINAL", "bastet", "eureka", "[laughs] Y no te gastes todo el aguinaldo. Nos vemos.", {"t": "endscreen", "cola": 14.0})


def _palabras(t):
    return len(re.sub(r"\[[^\]]+\]", "", t).split())


def main():
    base = Path(__file__).parent
    for i, s in enumerate(S, 1):
        s["n"] = i
    (base / "guion.json").write_text(json.dumps({"titulo": "Del Sol Invicto a tu aguinaldo", "segmentos": S}, ensure_ascii=False, indent=1), encoding="utf-8")
    total = sum(_palabras(s["texto"]) for s in S)
    L = ["# GUION — Del Sol Invicto a tu aguinaldo (v2)", "", f"Palabras: **{total}** → ~{total/150:.1f} min a 150 ppm (+ tarjetas y cola ≈ +1,5 min).", "",
         "Formato: `[ESCENA #] [PERSONAJE] [TEXTO] [VISUAL] [DURACIÓN] [FUENTE]` · Gato = voz luigi v2 (sin tags) · Bastet = voz Aline v3", ""]
    r = None
    for s in S:
        if s["ronda"] != r:
            r = s["ronda"]; L += ["", f"## {r}  ·  _{s['era']}_", ""]
        v = s["visual"]
        vd = v["t"] + ":" + str(v.get("clip") or v.get("img") or v.get("nombre") or (v.get("spec") or {}).get("titulo") or "")
        L.append(f"[{s['n']}] [{s['quien'].upper()}] {s['texto']} [{vd}] [{_palabras(s['texto'])/2.5:.0f}s] [{', '.join(s['fuentes']) or '—'}]")
    (base / "GUION.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"{len(S)} segmentos · {total} palabras · ~{total/150:.1f} min de voz")


if __name__ == "__main__":
    main()

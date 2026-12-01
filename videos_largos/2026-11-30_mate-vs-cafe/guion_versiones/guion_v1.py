# GUION v1 — primera versión completa (se conserva como histórico; la buena es guion_data.py)
# Formato: (ronda, quien, pose, texto, visual)
V1 = [
 ("HOOK","gato","revela","Café o mate. Hoy se resuelve esto de una vez. Y antes de empezar, tengo un dato que a ella le va a doler mucho.","hero_01"),
 ("HOOK","bastet","envivo","¿A mí? Yo tomo mate, gatito. Energía suave, natural, con mateína, que es muchísimo más sana que tu cafecito.","duelo"),
 ("HOOK","gato","senala","La mateína no existe. Es cafeína. La misma molécula exacta, con otro nombre más bonito.","duelo"),
 ("HOOK","bastet","indignada","¿Perdón? ¿Qué acabas de decir?","duelo"),
 ("HOOK","gato","explica","Y una sesión larga de mate puede tener casi lo mismo que tres tazas de café. Hoy vamos a hacer las cuentas en ocho rounds, con datos reales, y vamos a ver quién gana.","duelo"),
 ("PRESENTACION","locutor",None,"¡Mate contra café! ¡La pelea definitiva!","titulo"),
 ("PRESENTACION","locutor",None,"En la esquina marrón: nacido en Etiopía, criado en Yemen, ciento setenta y cinco millones de sacos al año. Poder especial: el madrugón.","ficha_cafe"),
 ("PRESENTACION","gato","dinero","Ese soy yo. Bueno, mi bebida. Profesor Gato, doctor en espresso, para servirle a usted.","duelo"),
 ("PRESENTACION","locutor",None,"En la esquina verde: herencia guaraní, campeón en Uruguay, diez kilos por persona al año. Poder especial: la ronda.","ficha_mate"),
 ("PRESENTACION","bastet","senala","Bastet. Y vengo a ganar, che.","duelo"),
 # ... (v1 seguía con ~110 líneas; frases más largas, 2 chistes por round, sin mini-hooks)
]
# Notas de la 2ª pasada (aplicadas en guion_data.py):
# - Cortado relleno: "para servirle a usted", "de una vez", "y vamos a ver quién gana" (−18 % palabras en el hook).
# - Hook arranca con el GOLPE (mateína = cafeína) en la línea 1, no en la 3.
# - Mini-hooks de transición antes de cada round (pedido del brief).
# - Bastet con más remates cortos; el Gato pierde con estilo (arrogante que se cree ganador).
# - Quitadas frases que no estaban en FUENTES (el "decían que era un vicio" de Hernandarias; "tu taza no bajó igual").
# - Frases ≤25 palabras; "ni... ni..." eliminados (disparan glitches de la voz v2).

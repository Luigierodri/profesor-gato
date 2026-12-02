# -*- coding: utf-8 -*-
"""Imágenes del video Navidad / Sol Invicto: keyframes de hero clips, set navideño del GATO-CAST, ilustraciones.
Idempotente. Uso: python gen_imagenes.py [prefijo]"""
import sys
from concurrent.futures import ThreadPoolExecutor
from gen_img import gen, BASE

HERO = BASE / "assets" / "hero"
IMG = BASE / "assets" / "img"
RG, RB, RSET = HERO / "ref_gato_pose.png", HERO / "ref_bastet.png", HERO / "ref_gato_set.png"
GATO = ("Profesor Gato, an anthropomorphic ORANGE TABBY cat with ROUND BLACK GLASSES, GREEN SUIT JACKET, white shirt and RED TIE "
        "(keep his look EXACTLY like the reference)")
BASTET = ("Bastet, an anthropomorphic female BROWN TABBY cat with a GOLDEN EGYPTIAN DIADEM with blue gem and ankh, dark blue-and-gold "
          "headdress lappets, GREEN SWEATER VEST, white shirt, red bow, RED PLAID SKIRT (keep her look EXACTLY like the reference)")
NOTXT = " Absolutely no text, letters, numbers, signs or writing anywhere."

JOBS = {
 # ── set navideño del GATO-CAST (edición del set real) ──
 HERO / "kf_15_estudio_navidad.png": ("Edit this exact scene: keep the room, the desk, the microphone, the cat character and the camera framing IDENTICAL, "
     "but decorate the podcast studio for the winter holidays: warm string lights along the shelves, a small decorated Christmas tree in a corner, "
     "a lit Hanukkah menorah on a shelf, a golden sun ornament, some red and green garlands, cozy warm glow. Same pixel-art style." + NOTXT, [RSET]),
 # ── keyframes hero clips ──
 HERO / "kf_01_roma_354.png": ("Ancient Rome, year 354, night. A Roman scribe in a tunic sits at a wooden desk by oil-lamp light, carefully copying an illuminated "
     "calendar codex with colorful illustrations of months (no legible writing, only decorative squiggles). Scrolls, ink pots, a window showing Roman rooftops under the moon." + NOTXT, []),
 HERO / "kf_02_newgrange.png": ("Dawn of the winter solstice at Newgrange, Ireland: the great round neolithic passage tomb with white quartz facade and the carved entrance stone; "
     "the first golden ray of the rising sun enters a small roof-box window above the entrance and shoots a beam of light deep into the dark stone passage. Frosty grass, mist." + NOTXT, []),
 HERO / "kf_03_saturnalia.png": ("Ancient Rome during the Saturnalia festival at dusk: a lively street feast with long tables, candles and oil lamps everywhere, people in tunics "
     "wearing felt caps (pileus), laughing, exchanging small clay figurines as gifts, musicians, garlands of greenery. Joyful, warm golden light." + NOTXT, []),
 HERO / "kf_04_sol_invicto.png": ("Ancient Rome, 3rd century: a majestic temple of the Sun god with a golden statue of the sun deity wearing a radiant crown of sunrays, "
     "Roman soldiers and citizens in procession, golden sunlight bursting behind the columns, banners with sun symbols (no writing). Full-bleed image filling the whole frame, no borders or black bars." + NOTXT, []),
 HERO / "kf_05_januca.png": ("Night. Close view of a window of a stone house in old Jerusalem where a family's hand lights the candles of a Hanukkah menorah (hanukkiah, 9 branches) "
     "with the helper candle; warm flames glowing against the dark blue night and the old city walls outside." + NOTXT, []),
 HERO / "kf_06_yule.png": ("A Norse longhall in deep winter at night: a great central fire, warriors and families feasting at long wooden tables with drinking horns, "
     "a huge log burning, snow and stars outside the open door, carved wooden pillars with knotwork. Warm, festive, primal." + NOTXT, []),
 HERO / "kf_07_puritanos.png": ("17th-century snowy Boston street: stern Puritan constables in black hats and white collars confront a family caught celebrating Christmas, "
     "taking away a plum pudding and a sprig of holly; neighbors peek from windows. Slightly comic, period accurate." + NOTXT, []),
 HERO / "kf_08_dickens.png": ("Victorian London, December 1843, snowy evening: a bustling street with gas lamps, a bookshop window glowing (blank shop signs with no letters at all), people in top hats and bonnets "
     "queuing and buying a small red book with gold decorations (no legible title), carolers singing, horse carriage passing." + NOTXT, []),
 HERO / "kf_10_navidad_playa.png": ("Christmas in the southern hemisphere summer: a sunny South American beach, a sweating Santa Claus in full red suit under a beach umbrella fanning himself, "
     "a family barbecue (asado) nearby, kids in swimsuits with Santa hats, a small Christmas tree stuck in the sand, bright blue sky." + NOTXT, []),
 HERO / "kf_11_inti_raymi.png": ("The Inti Raymi festival at Sacsayhuamán, Cusco: Inca-costumed participants in colorful ceremonial dress and golden sun ornaments raise their arms "
     "to the rising sun over the giant zigzag stone walls and the Andes; crowds watching; golden sunrise light." + NOTXT, []),
 HERO / "kf_12_posada.png": ("A Mexican posada at night: a neighborhood procession with candles and paper lanterns, people dressed as Mary and Joseph, children carrying candles, "
     "a colorful seven-pointed star piñata hanging over the street, a pot of warm ponche steaming, papel picado garlands (blank, no letters)." + NOTXT, []),
 HERO / "kf_13_final.png": (f"Inside a cozy podcast studio decorated for the holidays at night (string lights, a small Christmas tree, a lit menorah, a golden sun ornament): "
     f"on the left {GATO} and on the right {BASTET} together light a big candle in the middle of the desk, smiling warmly; snow falling outside the window." + NOTXT, [RG, RB]),
 HERO / "kf_14_yalda.png": ("Yalda night in Iran: a Persian family sitting on a carpet around a low table (korsi) late at night, bowls of red pomegranate seeds and slices of watermelon, "
     "nuts, candles, an old book of poetry open, a grandmother reading aloud, warm red and gold tones." + NOTXT, []),
 # ── fondo de Bastet (set de noticias navideño) ──
 IMG / "set_bastet.png": ("Empty cozy TV-news set at night decorated for the holidays: blue-purple background with soft bokeh string lights, a small Christmas tree and a lit menorah "
     "on the sides, a golden sun ornament; the center of the frame is free (space for a presenter). No people." + NOTXT, []),
 # ── ilustraciones ──
 IMG / "r0_belen_manuscrito.png": ("Close-up of an ancient illuminated Roman codex page lit by an oil lamp, showing a small painted nativity scene with a star over Bethlehem "
     "in the margin, decorative calendar columns of squiggles (no legible letters)." + NOTXT, []),
 IMG / "r3_cronografo.png": ("Close-up of an ornate late-Roman illuminated calendar page for December: a painted figure of a man warming hands by a fire, a chariot race "
     "illustration in the margin, decorative calendar columns of squiggles (no legible letters), oil lamp light." + NOTXT, []),
 IMG / "r1_aldea_invierno.png": ("A prehistoric village in deep winter at dusk: huts covered in snow, people huddled around a fire, empty food baskets, a weak pale sun "
     "sinking on the horizon, long blue shadows. Cold and anxious mood." + NOTXT, []),
 IMG / "r1_newgrange_interior.png": ("Inside the dark stone passage of Newgrange: a narrow golden beam of solstice sunrise light travels along the floor of the corridor and "
     "illuminates carved spiral stones at the end of the chamber. Magical, awe-inspiring." + NOTXT, []),
 IMG / "r1_yalda_hafez.png": ("Close-up: an old Persian poetry book open on a red cloth beside pomegranates, watermelon slices and a candle; a hand about to open a random page. "
     "Warm red and gold." + NOTXT, []),
 IMG / "r1_dongzhi.png": ("A Chinese family kitchen on the winter solstice: grandparents and kids folding dumplings at a table, and a bowl of sweet glutinous rice balls "
     "(tangyuan) in syrup steaming, red lanterns, frosty window." + NOTXT, []),
 IMG / "r2_mundo_al_reves.png": ("Ancient Roman villa during Saturnalia: a wealthy master wearing a simple felt cap serves food to household servants seated at the table, "
     "everyone laughing, role reversal, candles and garlands. Humorous and warm." + NOTXT, []),
 IMG / "r2_sigillaria.png": ("Ancient Roman market stall at the Saturnalia: shelves of small clay and wax figurines, candles, little toys and gag gifts, people bargaining, "
     "evening lamp light." + NOTXT, []),
 IMG / "r3_moneda_sol.png": ("Macro close-up of an ancient Roman gold coin showing the radiant-crowned Sun god in profile with rays, lying on a dark velvet cloth, "
     "dramatic light. The coin has NO inscription at all: a smooth plain rim with only a beaded border pattern, no letters." + NOTXT, []),
 IMG / "r3_teoria_paganos.png": ("Split scene: on the left a pagan Roman winter festival with torches and a sun statue, on the right an early Christian gathering in a "
     "lamplit room celebrating; a single winter calendar day connecting them as a glowing line." + NOTXT, []),
 IMG / "r3_teoria_calculo.png": ("An early Christian scholar in a lamplit study surrounded by scrolls and an astrolabe, counting on his fingers, with a glowing arc drawn "
     "on a chalkboard-like wax tablet from a spring flower symbol to a winter star symbol (nine marks between them, no numbers)." + NOTXT, []),
 IMG / "r4_templo_profanado.png": ("Ancient Jerusalem Temple courtyard in the 2nd century BC after desecration: toppled altar, Greek-style soldiers standing guard, sad "
     "worshippers kept outside, smoky dusk. Dramatic but respectful." + NOTXT, []),
 IMG / "r4_macabeos.png": ("The Maccabees, Judean rebels with simple armor and spears, cleaning and rededicating the Jerusalem Temple, carrying the great golden "
     "seven-branched menorah back inside, people rejoicing. Respectful, heroic, warm light." + NOTXT, []),
 IMG / "r4_jarra_aceite.png": ("Close-up: a small sealed clay jar of pure olive oil found among broken jars on a temple floor, a ray of light falling on it, a single flame "
     "burning nearby. Miraculous mood." + NOTXT, []),
 IMG / "r4_janukia_ventana.png": ("A modern apartment window at night with a lit Hanukkah menorah (hanukkiah) showing all eight candles plus the helper candle, "
     "city lights and a crescent moon outside." + NOTXT, []),
 IMG / "r4_januca_plaza.png": ("A big public Hanukkah celebration in a leafy city plaza at night in Buenos Aires style (generic Parisian-style buildings, jacaranda trees): "
     "a giant lit hanukkiah on a stage, families and children watching, warm lights." + NOTXT, []),
 IMG / "r5_haakon.png": ("A Viking king of Norway in a fur cloak standing in a great hall, raising his hand to announce something to his jarls; a Christian cross and a "
     "Yule fire both in the hall. Snow outside." + NOTXT, []),
 IMG / "r5_arbol_plaza.png": ("A medieval Baltic town square (Tallinn/Riga style) in winter: merchants dancing around a fir tree decorated with paper flowers, "
     "gothic gabled houses, snow, torches." + NOTXT, []),
 IMG / "r5_arbol_casa.png": ("A 1600s Alsatian (Strasbourg) house interior: a family decorating a small fir tree with apples, paper roses and wafers, timber-framed walls, "
     "candlelight." + NOTXT, []),
 IMG / "r5_victoria_arbol.png": ("Victorian royal family around a tall Christmas tree on a table, decorated with candles and ornaments: a queen, a prince with sideburns and "
     "children in 1840s clothing, engraving-like pixel style, warm candlelight." + NOTXT, []),
 IMG / "r5_multa.png": ("A stern Puritan magistrate at a wooden desk in 1659 New England writing out a fine to an embarrassed man holding a Christmas pie, "
     "five silver shilling coins on the desk, candle, snowy window." + NOTXT, []),
 IMG / "r6_libro_dickens.png": ("A small Victorian red cloth book with gold-stamped holly decorations (no legible title) on a table next to a candle and holly, "
     "a pile of the same books, snowy window behind." + NOTXT, []),
 IMG / "r6_tarjeta.png": ("Victorian 1843 printing shop: a printer pulling hand-colored greeting cards with a festive family toasting scene (no text on the cards) from a "
     "press; stacks of cards, a gentleman in a top hat inspecting one." + NOTXT, []),
 IMG / "r6_san_nicolas.png": ("4th-century bishop Saint Nicholas of Myra in red and white bishop robes with a mitre and crozier, secretly leaving a small bag of gold coins "
     "on a windowsill at night in an ancient Mediterranean town." + NOTXT, []),
 IMG / "r6_sinterklaas.png": ("Old New Amsterdam / New York harbor in the 1600s-1800s with Dutch-style gabled houses in winter; children leaving wooden shoes by the "
     "fireplace for Sinterklaas, an older bishop-like gift giver figure arriving by boat." + NOTXT, []),
 IMG / "r6_nast_santa.png": ("19th-century American Santa Claus, plump with a long white beard and fur-trimmed suit, at his North Pole workshop with toys, "
     "a sleigh and reindeer outside under the northern lights; engraving-inspired pixel style." + NOTXT, []),
 IMG / "r6_kwanzaa.png": ("An African-American family at home lighting a kinara candleholder with seven candles (three red, one black in the middle, three green), "
     "a harvest table with fruit, corn and a unity cup, kente cloth, warm light." + NOTXT, []),
 IMG / "r7_mapa_hemisferios.png": ("Stylized planet Earth seen from space in December: the northern hemisphere in winter night shadow with snow, the southern hemisphere "
     "bathed in bright summer sunlight, the tilted axis shown with the Sun to the side; clean, educational." + NOTXT, []),
 IMG / "r7_sacsayhuaman.png": ("The giant zigzag stone walls of Sacsayhuamán above Cusco at sunrise, perfectly fitted Inca stones, the Andes behind, crowds gathering "
     "for a ceremony." + NOTXT, []),
 IMG / "r8_acolman.png": ("The 16th-century Augustinian convent of Acolman, Mexico: plateresque stone church facade, an atrium with Indigenous and Spanish people "
     "gathering at night with candles for a December mass." + NOTXT, []),
 IMG / "r8_novena.png": ("A Colombian family living room in December: relatives and kids praying the novena around a large handmade nativity scene (pesebre) with "
     "mountains, moss and little figures; maracas and tambourines; Christmas lights." + NOTXT, []),
 IMG / "r8_velitas.png": ("A Colombian town street on the night of December 7: hundreds of candles and colorful paper lanterns lined on sidewalks and balconies, "
     "families lighting them, warm glow." + NOTXT, []),
 IMG / "r8_hallacas.png": ("A Venezuelan family assembly line making hallacas at a big kitchen table: banana leaves, corn dough, stew filling, olives, raisins, "
     "string ties; grandmother leading, kids helping, warm festive light." + NOTXT, []),
 IMG / "r8_uvas.png": ("New Year's Eve: a family at a dinner table each holding twelve green grapes as a clock strikes midnight, fireworks through the window, "
     "laughter. Clock face with plain marks, no numbers." + NOTXT, []),
 IMG / "r8_reyes.png": ("The Three Wise Kings on camels arriving at a Latin American town at dawn, children's shoes with grass left out for the camels, colorful houses." + NOTXT, []),
 IMG / "r9_mercado_diciembre.png": ("A crowded Latin American shopping street in December: shoppers with many bags, Christmas lights, street vendors, a big sale banner "
     "with only a % symbol shape (no letters)." + NOTXT, []),
 IMG / "r6_tregua_1914.png": ("Christmas 1914 on the Western Front: British and German soldiers in WWI uniforms meeting in the frosty no man's land between trenches, shaking hands and exchanging cigarettes, a small decorated tree on a trench parapet, barbed wire, grey winter dawn. Moving, peaceful." + NOTXT, []),
 IMG / "r8_parranda.png": ("A Puerto Rican parranda at night: a group of friends with a cuatro guitar, güiro and maracas singing in front of a colorful house, the family opening the door in pajamas, laughing, string lights, palm trees." + NOTXT, []),
 IMG / "r9_pollo_japon.png": ("A Japanese family at a cozy Tokyo apartment on Christmas Eve sharing a plain red-and-white striped bucket of fried chicken (NO logos, NO brand, NO letters) and a strawberry shortcake, city lights and a small Christmas tree by the window." + NOTXT, []),
 IMG / "r10_collage.png": ("A festive collage composition: a Roman sun statue, a Hanukkah menorah, a Viking Yule fire, a Victorian Christmas tree, Santa Claus, a Mexican "
     "piñata, a Colombian candle lantern and a pile of coins, all arranged around a glowing rising sun in the center." + NOTXT, []),
}


def _job(item):
    out, (prompt, refs) = item
    try:
        gen(prompt, out, refs=refs)
        return f"ok  {out.name}"
    except Exception as e:
        return f"ERR {out.name}: {e}"


if __name__ == "__main__":
    pref = sys.argv[1] if len(sys.argv) > 1 else ""
    items = [(o, j) for o, j in JOBS.items() if o.name.startswith(pref)]
    with ThreadPoolExecutor(2) as ex:
        for r in ex.map(_job, items):
            print(r, flush=True)

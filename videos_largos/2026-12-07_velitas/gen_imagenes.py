# -*- coding: utf-8 -*-
"""Imágenes del video Día de las Velitas. Idempotente. Uso: python gen_imagenes.py [prefijo]"""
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
NOTXT = " Absolutely no text, letters, numbers, signs or writing anywhere. Full-bleed image, no borders."
COL = "Colombian town street with colorful colonial houses, wooden balconies and sidewalks"

JOBS = {
 HERO / "kf_15_estudio_navidad.png": ("Edit this exact scene: keep the room, desk, microphone, the cat character and framing IDENTICAL, but decorate it for "
     "Colombia's Night of Little Candles: many small lit candles of different colors along the shelves and the desk edge, a few colorful paper "
     "lanterns (faroles) hanging, warm candle glow, night outside. Same pixel-art style." + NOTXT, [RSET]),
 HERO / "kf_01_roma_1854.png": ("Rome, the night of December 7, 1854: a crowd of 19th-century pilgrims holding candles, torches and lanterns in a square near "
     "St. Peter's dome, faces lit warmly, nobody sleeping, starry winter night." + NOTXT, []),
 HERO / "kf_02_papa_bula.png": ("Inside St. Peter's Basilica in 1854, a solemn ceremony: an elderly 19th-century pope in white and gold vestments on a throne raising "
     "a scroll with a red wax seal before cardinals and bishops in red, candles and golden light." + NOTXT, []),
 HERO / "kf_03_sevilla_1613.png": ("Seville, 1613: an agitated crowd in a narrow street below the Giralda tower, people singing and waving banners with a painted "
     "image of the Virgin, friars in brown habits arguing with friars in black-and-white habits, sunset." + NOTXT, []),
 HERO / "kf_04_velas_sebo.png": ("A 1700s candle maker's workshop: a craftsman dipping wicks into a pot of melted tallow, rows of hanging candles drying, smoky air, "
     "beeswax blocks on a shelf, warm dim light." + NOTXT, []),
 HERO / "kf_05_griteria.png": ("Nicaragua, night of December 7: a joyful crowd at the open door of a house with a brightly decorated altar to the Virgin full of "
     "flowers and lights; people shouting happily, the family handing out sweets and fruits; colonial street of León." + NOTXT, []),
 HERO / "kf_06_quema_diablo.png": ("Guatemala, dusk of December 7: neighbors burn a big papier-mâché red devil figure and a pile of old junk in the middle of a "
     "cobblestone street of Antigua, flames rising, families watching, volcano silhouette behind." + NOTXT, []),
 HERO / "kf_07_lyon.png": ("Lyon, France on the night of December 8: the golden statue of the Virgin atop the Fourvière basilica hill shines above the city, "
     "every window of the old town houses along the river has small candles in glass jars, festive crowds on the bridges." + NOTXT, []),
 HERO / "kf_08_velitas_barrio.png": (f"Night of December 7 in Colombia: a {COL}, families crouched on the sidewalk lighting rows of small colorful candles, kids "
     "holding candles, paper lanterns hanging from balconies, warm golden glow on faces, neighbors chatting." + NOTXT, []),
 HERO / "kf_09_quimbaya.png": ("Quimbaya, Colombia, Festival of Candles and Lanterns: a whole street covered by a tunnel of hundreds of colorful handmade paper "
     "lanterns (faroles) hanging overhead, glowing, people walking underneath amazed, coffee-region town at night." + NOTXT, []),
 HERO / "kf_10_alumbrados.png": ("Medellín's Christmas lights along the river at night: millions of colorful lights forming giant flower and bird figures over the "
     "water and bridges, crowds walking, mountains with city lights behind." + NOTXT, []),
 HERO / "kf_11_polvora.png": ("Serious mood: a dark street at night with smoke and scattered spent firework debris on the ground, a sign-less red warning tape, "
     "distant fireworks in the sky, an ambulance light glowing blue in the distance. No people injured shown." + NOTXT, []),
 HERO / "kf_12_final.png": (f"Night of little candles at the doorway of a cozy podcast studio: on the left {GATO} and on the right {BASTET} crouch on the "
     "sidewalk together lighting a row of small colorful candles, both smiling, paper lanterns above, neighbors' candles glowing down the street." + NOTXT, [RG, RB]),
 HERO / "kf_13_faraday.png": ("Royal Institution lecture theatre in Victorian London: a scientist with sideburns in a frock coat holds up a lit candle and "
     "explains to a semicircle of fascinated children in 1850s clothes, gas lamps, wooden benches." + NOTXT, []),
 HERO / "kf_14_bomberos_roma.png": ("Rome, December 8, Piazza di Spagna: firefighters on a very tall extended fire-truck ladder place a big wreath of white flowers "
     "on the statue of the Virgin atop a tall column, crowds below, Spanish Steps behind, morning light." + NOTXT, []),
 IMG / "set_bastet.png": ("Empty cozy TV-news set at night decorated for Colombia's Night of Little Candles: deep blue background with bokeh, rows of small "
     "colorful candles on the floor edges, a couple of glowing paper lanterns; the center of the frame is free for a presenter. No people." + NOTXT, []),
 IMG / "v0_anden_familia.png": (f"Close view on a sidewalk at night: a smiling grandmother and her adult children crouching to place and light small candles in a row with a long lighter, melted wax drops, "
     "paper lanterns, neighbors in the background on a {COL}." + NOTXT, []),
 IMG / "v1_inmaculada_pintura.png": ("A baroque-style painting of the Immaculate Conception: the young Virgin Mary in white and blue robes standing on a crescent "
     "moon surrounded by little angels and golden light, in the style of Spanish Golden Age painting, rendered in pixel art." + NOTXT, []),
 IMG / "v1_roma_antorchas.png": ("1854 Roman street at night: Spanish pilgrims in 19th-century clothes holding torches and lanterns in front of a church, singing, "
     "candles on windowsills, warm light against the dark." + NOTXT, []),
 IMG / "v2_duns_escoto.png": ("Medieval university of Paris around 1300: a young Franciscan friar in a brown habit debating passionately in front of scholars in "
     "academic robes, gothic hall, manuscripts on lecterns." + NOTXT, []),
 IMG / "v2_frailes_debate.png": ("Medieval debate scene: Franciscan friars in brown habits on one side and Dominican friars in white habits with black capes on the "
     "other, arguing across a long table with books, in a stone cloister." + NOTXT, []),
 IMG / "v2_sevilla_coplas.png": ("Seville 1613 street: townspeople singing songs and holding small painted images of the Virgin, a guitarist, a crowd outside a "
     "church, festive but defiant mood." + NOTXT, []),
 IMG / "v2_juramento_universidad.png": ("17th-century Spanish university hall (Salamanca style): professors in black academic robes raise their right hands to swear "
     "an oath before an altar with a painting of the Virgin, candles, stone arches." + NOTXT, []),
 IMG / "v2_carlos_iii.png": ("An 18th-century Spanish king with a long nose and powdered wig in royal robes, standing in a palace hall holding a document, with a "
     "painting of the Immaculate Virgin behind him." + NOTXT, []),
 IMG / "v2_barco_colonia.png": ("A Spanish galleon arriving at a colonial South American port (Cartagena style walls), unloading religious statues of the Virgin, "
     "church bells, palm trees, golden sunset." + NOTXT, []),
 IMG / "v3_cera_altar.png": ("A medieval church altar glowing with dozens of tall beeswax candles, golden altarpiece, a monk lighting them, dark nave around." + NOTXT, []),
 IMG / "v3_llama_ciencia.png": ("Macro close-up of a single candle flame: blue base, bright yellow middle, dark inner zone around the wick, tiny glowing particles, "
     "molten wax pool, black background. Scientific and beautiful." + NOTXT, []),
 IMG / "v3_faraday_libro.png": ("An old Victorian book bound in brown leather (blank cover, no title) open on a desk next to a lit candle, a magnifying glass and "
     "scientific glassware, gas lamp glow." + NOTXT, []),
 IMG / "v3_vela_ventana.png": ("A humble 19th-century house window at night with a single cheap white candle burning on the sill, a family silhouette inside, "
     "neighbors' windows with candles down the street." + NOTXT, []),
 IMG / "v3_bogota_colonial.png": ("Colonial Santa Fe de Bogotá at night in the 1700s: dark cobblestone street with whitewashed houses and balconies, a man walking "
     "with a portable tallow lamp, simple lanterns hanging from ropes stretched between corners, Monserrate mountain silhouette." + NOTXT, []),
 IMG / "v3_bogota_arco.png": ("Bogotá 1889 at night: a new electric arc lamp on a tall pole blazes white over a plaza with colonial buildings, astonished people in "
     "ponchos and top hats looking up, horse carriages, small candles still glowing in nearby windows." + NOTXT, []),
 IMG / "v4_columna_roma.png": ("The tall Roman column of the Immaculate Conception topped by a bronze statue of the Virgin near the Spanish Steps in Rome, blue sky, "
     "pigeons, travertine buildings." + NOTXT, []),
 IMG / "v4_griteria_altar.png": ("Close-up of a Nicaraguan home altar on December 7: a statue of the Virgin in white surrounded by flowers, colored lights and "
     "palm leaves, a basket of sweets and oranges ready to be handed out, happy family." + NOTXT, []),
 IMG / "v4_leon_iglesia.png": ("The white colonial church of San Felipe in León, Nicaragua at night, crowds gathering, lanterns, tropical trees." + NOTXT, []),
 IMG / "v4_diablo_figura.png": ("A big funny papier-mâché devil figure with horns and a pitchfork standing on a Guatemalan street before being burned, kids "
     "pointing, piles of old papers, dusk." + NOTXT, []),
 IMG / "v4_panama_madres.png": ("Panama City on Mother's Day, December 8: families bringing flowers and serenading mothers at home, a grandmother receiving a "
     "bouquet, tropical balcony, skyline in the background." + NOTXT, []),
 IMG / "v4_caacupe.png": ("Pilgrims walking on a road in Paraguay toward the white basilica of Caacupé, some carrying candles, some on bicycles, red earth, "
     "huge crowd, warm evening light." + NOTXT, []),
 IMG / "v4_lyon_ventanas.png": ("1852 Lyon old town at night: residents placing small candles in colored glass jars on every windowsill, the golden Virgin statue "
     "lit on the hill above, rain-wet cobblestones." + NOTXT, []),
 IMG / "v5_colores_velas.png": ("Close-up of rows of small candles in different colors (white, green, red, yellow, blue) burning on a sidewalk at night, wax "
     "dripping, soft bokeh of more candles behind." + NOTXT, []),
 IMG / "v5_quimbaya_taller.png": ("A Colombian family workshop at home: parents and kids building colorful paper lanterns with bamboo sticks, tissue paper and "
     "glue, piles of finished lanterns, coffee-region house." + NOTXT, []),
 IMG / "v5_quimbaya_calle.png": ("A Quimbaya street at night entirely decorated with giant handmade paper lantern sculptures and patterns glowing, families "
     "walking, coffee hills silhouette." + NOTXT, []),
 IMG / "v5_villa_de_leyva.png": ("The huge cobblestone main square of Villa de Leyva, Colombia, with whitewashed colonial houses and the church, at night with "
     "colorful fireworks bursting overhead, crowds watching." + NOTXT, []),
 IMG / "v6_natilla_bunuelos.png": ("A Colombian December table: a tray of natilla custard squares and golden round buñuelos, hot chocolate, candles and paper "
     "lanterns, family hands reaching." + NOTXT, []),
 IMG / "v7_alborada_cielo.png": ("Medellín at midnight seen from a hillside neighborhood: the whole valley filled with fireworks and smoke, city lights below, "
     "chaotic and loud mood, dark sky." + NOTXT, []),
 IMG / "v7_ciudad_noche.png": ("A quiet Medellín street at night with smoke drifting and spent firework tubes on the ground, no vehicles, "
     "neighbors on balconies looking." + NOTXT, []),
 IMG / "v7_ley_polvora.png": ("A gavel and an old law book (blank cover, no title) on a desk next to a box of confiscated fireworks, a child's toy car beside it, "
     "serious lighting." + NOTXT, []),
 IMG / "v8_collage.png": ("A festive composition: a candle in the center surrounded by a Roman square with torches, a medieval friar, a Victorian scientist's "
     "candle, a Nicaraguan altar, a Guatemalan devil figure, Lyon's golden Virgin, Quimbaya paper lanterns and Medellín lights, all glowing." + NOTXT, []),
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

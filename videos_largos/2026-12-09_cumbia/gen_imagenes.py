# -*- coding: utf-8 -*-
"""Genera TODAS las imágenes del video (keyframes de hero clips, arenas, ilustraciones). Idempotente.
Uso: python gen_imagenes.py [solo_prefijo]"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from gen_img import gen, BASE

HERO = BASE / "assets" / "hero"
IMG = BASE / "assets" / "img"
RG, RB = HERO / "ref_gato_pose.png", HERO / "ref_bastet.png"
RGS = HERO / "ref_gato_set.png"

NG = "{NG}"
GATO = ("Profesor Gato, an anthropomorphic ORANGE TABBY cat with ROUND BLACK GLASSES, a GREEN SUIT JACKET, "
        "white shirt and RED TIE (keep his look EXACTLY like reference image 1)")
BASTET = ("Bastet, an anthropomorphic female BROWN TABBY cat with big amber eyes, a GOLDEN EGYPTIAN DIADEM with a "
          "blue gem and ankh, dark blue-and-gold headdress lappets, GREEN SWEATER VEST, white shirt, red bow and "
          "RED PLAID SKIRT (keep her look EXACTLY like reference image 2)")
AMBOS = [RG, RB]

JOBS = {
 # ── keyframes de hero clips ──
 HERO / "kf_01_salida.png": (f"Retro 16-bit pixel art racing game starting grid seen from a low side angle: five small colorful go-karts lined up on a sunny race track, each kart painted in solid colors (yellow-blue-red, light blue-white, red-white, blue-red, green-white-red), helmeted drivers, a crowd in the grandstand behind, heat haze, dramatic. NO text, NO numbers, NO flags with symbols.", []),
 HERO / "kf_02_rio_magdalena.png": ("Sunset on the wide brown Magdalena River in the Colombian Caribbean lowlands: a riverside village of thatched-roof houses, a bonfire on the sandy bank, generic anonymous people (not any real or famous person) playing long gaita flutes and hand drums, women in long red ruffled skirts and white blouses dancing in a circle holding bundles of lit candles, palm trees, warm orange sky reflected on the water.", []),
 HERO / "kf_03_bigband.png": ("1940s elegant hotel ballroom in Bogotá: a big band orchestra in white dinner jackets on a stage with saxophones, trumpets and a clarinet player in front, generic anonymous people (not any real or famous person); well-dressed couples in 1940s suits and gowns dancing on a polished floor, chandeliers, warm golden light. No text on music stands.", []),
 HERO / "kf_04_boda_laplata.png": ("1955 wedding party in a modest hall in La Plata, Argentina, at night: a small group of young foreign university students (generic anonymous people (not any real or famous person)) playing accordion, guitar, maracas and a small drum for the guests, a bride in a 1950s white dress and groom dancing, string lights, joyful. No text.", []),
 HERO / "kf_05_chicha_selva.png": ("Late 1960s Peruvian Amazon: a band (generic anonymous people (not any real or famous person)) playing on a wooden stage at the edge of the jungle at dusk, an electric guitarist with a psychedelic patterned shirt in front, amplifiers, colorful fluorescent painted wooden stage, dense green jungle and river behind, glowing lights. No text.", []),
 HERO / "kf_06_sonidero.png": ("Night street party in a working-class neighborhood of Mexico City: a huge wall of stacked loudspeakers with colorful neon lights, a DJ booth with record players and a microphone, a big crowd of generic anonymous people (not any real or famous person) dancing cumbia in the street, papel picado banners (plain, no letters) hanging above, vibrant.", []),
 HERO / "kf_07_santuario.png": ("Quiet roadside shrine on a rural Argentine highway at golden hour: a small chapel-like shrine covered with flowers, rosaries, candles, ribbons and handwritten notes (unreadable), a long straight road and flat green fields behind. Respectful, emotional, no people, no faces, no portraits.", []),
 HERO / "kf_08_fotofinish.png": ("Retro 16-bit pixel art racing game photo-finish moment: five small colorful go-karts crossing a black-and-white checkered finish line side by side, confetti and sparks, cheering crowd in the grandstand, a waving checkered flag. NO text, NO numbers.", []),
 HERO / "kf_09_rueda_velas.png": ("Night, Colombian Caribbean village square: traditional cumbia dance in a circle around musicians with drums and gaitas; women in long wide red and white ruffled skirts hold bundles of lit candles high in one hand while men in white clothes and straw hats dance around them courting them; warm candlelight, sparks, generic anonymous people (not any real or famous person).", []),
 # ── fondos de escenas ──
 IMG / "cabina_carrera.png": ("Retro 16-bit pixel art race commentary booth interior, wide 16:9, NO characters, NO people: a desk with two microphones on stands and small monitors (screens show only colored shapes), a big window behind overlooking a sunny race track and a grandstand full of a colorful crowd, a hanging checkered flag. The bottom third of the image is a clean empty desk area so characters can stand in front.", []),
 IMG / "pista_carrera.png": ("Retro 16-bit pixel art race track seen from the side, wide 16:9, NO cars, NO people in foreground: the upper half shows a big colorful grandstand packed with a cheering crowd, palm trees, tropical blue sky with clouds and bunting (plain triangles); the lower half is an empty gray asphalt straight. Bright, sunny, festive.", []),
 # ── ilustraciones ──
 IMG / "h_colegiala_francia.png": ("Early 1980s Paris living room: a family watching an old CRT television that shows a lush green tropical coffee plantation (no text, no logos on the screen); a coffee cup on the table, Eiffel tower visible through the window at dusk.", []),
 IMG / "v1_gaitas.png": ("Close-up of traditional Colombian gaita flutes (long cactus-wood flutes with beeswax and feather heads) and a short caña de millo cane flute resting on a woven mat, played earlier by indigenous musicians; riverside, warm evening light.", []),
 IMG / "v1_tambores.png": ("Traditional Colombian cumbia drums: a tall tambor alegre, a llamador and a tambora with goat skin heads tied with ropes, played by generic anonymous people (not any real or famous person) of African descent at a riverside fiesta at night, a woman in a long white ruffled skirt in the background.", []),
 IMG / "v1_ronda_velas.png": ("Overhead night view of a traditional cumbia circle dance in a Caribbean Colombian village: dozens of women in wide ruffled skirts holding bundles of lit candles forming a glowing ring around drummers, generic anonymous people (not any real or famous person), magical warm light.", []),
 IMG / "v2_lucho_bigband.png": ("1940s: a dapper clarinetist with slicked-back hair in a white tuxedo leading a big band orchestra on stage, generic anonymous people (not any real or famous person), art-deco hall, spotlights. No text on stands.", []),
 IMG / "v2_discos_fuentes.png": ("1950s Colombian record factory and studio: shelves full of vinyl records in plain sleeves (no text), a record-pressing machine, a technician holding a shiny black vinyl disc, a recording microphone, warm light.", []),
 IMG / "v2_pollera_colora.png": ("Night in a small 1960 riverside bar in Barrancabermeja, Colombia: a clarinetist playing for a few people, a woman dancing in a bright red long pollera skirt, oil refinery lights in the distance, palm trees.", []),
 IMG / "v2_tribunal.png": ("Comical scene: an old Colombian courtroom with a judge at a wooden bench holding a clarinet in one hand and a sheet of lyrics paper (blank, unreadable) in the other, deciding, while two old musicians (generic anonymous people (not any real or famous person)) argue in front. Humorous, warm.", []),
 IMG / "v2_sonora_dinamita.png": ("1960s Cartagena: a tropical orchestra in matching colorful shirts with trumpets, saxophones, congas and timbales playing on a stage by the colonial city walls at night, generic anonymous people (not any real or famous person), festive lights. No text.", []),
 IMG / "v2_piragua.png": ("A long wooden canoe (piragua) gliding on the wide Magdalena river at sunset with oarsmen standing, a riverside village of El Banco with a white church on the bank, birds flying.", []),
 IMG / "v3_estudiantes.png": ("1955 La Plata, Argentina: a group of young male medical students (generic anonymous people (not any real or famous person)) in white lab coats over their clothes rehearsing with an accordion, guitar and maracas in a university courtyard with neoclassical buildings, cheerful.", []),
 IMG / "v3_wawanco.png": ("1950s-60s Argentine dance hall: a cumbia band in matching shirts on a small stage with accordion and percussion, generic anonymous people (not any real or famous person), people dancing in couples, warm vintage light. No text.", []),
 IMG / "v4_selva_banda.png": ("Peruvian Amazon river town at dusk: a band (generic anonymous people (not any real or famous person)) with electric guitars and timbales playing on a riverboat stage, jungle around, colorful lights reflecting on the river.", []),
 IMG / "v4_pedales.png": ("Close-up of 1970s electric guitar effect pedals (wah-wah, fuzz) on a wooden stage floor, a foot pressing one, a colorful electric guitar above, psychedelic colored lights. No text, no brand names on pedals.", []),
 IMG / "v4_colegiala.png": ("1975 Lima: a young composer (generic anonymous people (not any real or famous person)) writing a song at a wooden table with a guitar, sheets of music paper (blank, no readable notes), a window showing a school with students in uniform walking by.", []),
 IMG / "v4_lima_migrantes.png": ("1980s Lima: families from the Andes arriving in the big city with bundles and colorful woven blankets, a busy street market, hills covered with new self-built brick houses, Andean hats, generic anonymous people (not any real or famous person).", []),
 IMG / "v4_shapis_estadio.png": ("1980s football stadium in Lima packed with a huge crowd at a night concert, a band (generic anonymous people (not any real or famous person)) in bright colorful Andean-inspired outfits on a stage at the center, stage lights. No text, no logos.", []),
 IMG / "v5_amparito.png": ("Early 1960s Santiago de Chile: a Colombian woman singer (generic anonymous people (not any real or famous person)) in a red ruffled dress singing into a vintage microphone with a tropical orchestra, dancing couples, the Andes mountains visible through big windows.", []),
 IMG / "v5_orquesta_chile.png": ("1960s Chilean dance hall: a tropical orchestra with trumpets and timbales, generic anonymous people (not any real or famous person), couples dancing, vintage decor. No text.", []),
 IMG / "v5_sonora_palacios.png": ("1960s Chile: a big brass 'sonora' orchestra with trumpets led by a trumpeter, a smiling singer with a microphone, generic anonymous people (not any real or famous person), a lively wedding party dancing in front. No text.", []),
 IMG / "v6_sonidero_calle.png": ("Daytime street in a Mexico City neighborhood: a sonidero setup with tall loudspeaker towers on a truck, crates of vinyl records, families dancing cumbia in the street, generic anonymous people (not any real or famous person), colorful houses.", []),
 IMG / "v6_tepito.png": ("Late 1960s Tepito, Mexico City: a small vinyl record shop full of crates of records (plain sleeves, no text), a young man (generic anonymous people (not any real or famous person)) carrying a big loudspeaker on his back, busy market stalls outside.", []),
 IMG / "v6_iztapalapa.png": ("A working-class neighborhood of Iztapalapa, Mexico City: siblings (generic anonymous people (not any real or famous person)) rehearsing cumbia on a rooftop with keyboard, guitar, bass and congas, laundry lines, hills with colorful houses behind, sunset.", []),
 IMG / "v6_monterrey_acordeon.png": ("Monterrey, Mexico: an accordion player (generic anonymous people (not any real or famous person)) in a cap playing on a city street at night with the Cerro de la Silla mountain silhouette behind, plain brick walls painted with simple colorful geometric murals (only stripes and circles, absolutely no letters or graffiti tags), urban vibe.", []),
 IMG / "v6_frontera.png": ("A young norteño band (generic anonymous people (not any real or famous person)) in cowboy hats with accordion, bajo sexto and drums playing at a backyard party in northern Mexico near the US border, string lights, people dancing, smartphones filming. No text.", []),
 IMG / "v7_gilda_escenario.png": ("1990s Buenos Aires bailanta dance hall: wide shot from the back of the stage: a small blonde woman singer in a long modest dress seen from behind, far away, facing a huge crowd that raises their hands, stage lights, smoke, generic anonymous people (not any real or famous person). Her face is NOT visible.", []),
 IMG / "v7_ruta.png": ("A long straight rural highway in Entre Ríos, Argentina, under a stormy sky at dusk, wet asphalt, flat green fields, melancholic. No vehicles, no people.", []),
 IMG / "v7_villa.png": ("Late 1990s outskirts of Buenos Aires: a poor neighborhood (villa) with brick houses, a young cumbia band (generic anonymous people (not any real or famous person)) rehearsing on a rooftop with a keyboard, speakers and drums, kids watching from below, sunset.", []),
 IMG / "v7_teclado.png": ("Close-up of hands playing a plain unbranded electronic keyboard (no logos, no lettering anywhere) on a crowded nightclub stage, crowd jumping in the background, strobe lights, generic anonymous people (not any real or famous person). No text, no brand names.", []),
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
    with ThreadPoolExecutor(1) as ex:
        for r in ex.map(_job, items):
            print(r, flush=True)

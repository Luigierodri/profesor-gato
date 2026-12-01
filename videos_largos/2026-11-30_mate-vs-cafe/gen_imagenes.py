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

GATO = ("Profesor Gato, an anthropomorphic ORANGE TABBY cat with ROUND BLACK GLASSES, a GREEN SUIT JACKET, "
        "white shirt and RED TIE (keep his look EXACTLY like reference image 1)")
BASTET = ("Bastet, an anthropomorphic female BROWN TABBY cat with big amber eyes, a GOLDEN EGYPTIAN DIADEM with a "
          "blue gem and ankh, dark blue-and-gold headdress lappets, GREEN SWEATER VEST, white shirt, red bow and "
          "RED PLAID SKIRT (keep her look EXACTLY like reference image 2)")
AMBOS = [RG, RB]

JOBS = {
 # ── keyframes de hero clips (primer fotograma) ──
 HERO / "kf_01_hook_choque.png": (f"Retro arcade fighting game VERSUS moment. On the LEFT: {GATO}, holding a steaming coffee mug like a weapon. On the RIGHT: {BASTET}, holding a calabash mate gourd with a metal bombilla straw. They face each other in fighting stance, mug and gourd about to clash in the center with a burst of sparks. The stage is split: left half a warm brown coffee plantation at golden hour, right half a lush green yerba mate forest. Dramatic, energetic, wide 16:9 shot, full bodies visible. Do NOT draw any VS sign or any letters; the sky must be clean.", AMBOS),
 HERO / "kf_02_presentacion_gato.png": (f"Fighting game character intro pose: {GATO} strikes a confident, slightly arrogant victory pose holding a steaming espresso cup, a swirling warm brown and orange energy aura around him, coffee beans flying around, background of plain unmarked burlap sacks (blank sacks, absolutely no printing or letters on them). Medium-wide shot, centered.", [RG]),
 HERO / "kf_03_presentacion_bastet.png": (f"Fighting game character intro pose: {BASTET} with a sly confident smirk, holding a mate gourd with bombilla in one paw and a thermos under her arm, a swirling GREEN energy aura with yerba mate leaves flying around her, lush green yerba forest background. Medium-wide shot, centered.", [RB]),
 HERO / "kf_04_molecula.png": (f"{GATO} wearing a white lab coat over his green suit, pointing triumphantly at a giant glowing holographic molecule made only of colored balls and sticks (a pure 3D ball-and-stick model with NO labels, NO words). On a lab table: a coffee cup on the left and a mate gourd on the right, BOTH connected by glowing beams to the SAME molecule. Retro science lab.", [RG]),
 HERO / "kf_05_cosecha_cafe.png": ("Serious, quiet, cinematic. Dawn on a steep misty Andean mountainside coffee farm. Close-medium shot of a weathered human farmer's hands picking ripe red coffee cherries into a woven basket tied at the waist. Soft fog, muted warm colors, dignified, melancholic.", []),
 HERO / "kf_06_cosecha_yerba.png": ("Serious, quiet, cinematic. Sunset over a yerba mate plantation with RED earth in Misiones, Argentina. A tired human harvest worker (tarefero) carries a huge white cloth bundle full of cut green leafy branches on his back, walking on a red dirt path between rows of LOW, ROUND, BUSHY yerba mate shrubs (waist-high bushes with glossy dark-green leaves, like tea bushes; NOT pine trees, NOT conifers). Dust in the air, long shadows, dignified, melancholic.", []),
 HERO / "kf_07_ronda_mate.png": (f"Warm, cozy, friendly. Sunset on the grassy riverbank of the wide Río de la Plata. {BASTET} sits in a small circle with three friends (an anthropomorphic capybara, a dog and an owl) on the grass, passing a mate gourd from paw to paw, a thermos in the middle. Golden light, sense of community.", [RB]),
 HERO / "kf_08_final_empate.png": (f"Retro fighting game FINAL RESULT screen moment: in the middle of the arena a small grey cat referee in a black-and-white striped shirt raises BOTH arms of the two exhausted fighters: on the left {GATO} (holding his coffee mug, glasses crooked) and on the right {BASTET} (holding her mate gourd). Both laughing. Brown and green confetti falling. Stage split brown coffee side / green yerba side. NO text, NO banners, NO letters anywhere.", AMBOS),
 # ── arenas para las escenas de duelo (SIN personajes; se componen encima) ──
 IMG / "arena_duelo.png": ("Empty retro arcade fighting game stage, wide 16:9 shot, NO characters, NO people. Flat walkable floor across the bottom third. The LEFT half is a warm coffee plantation with stacked burlap coffee sacks, a giant steaming coffee cup statue and warm brown/orange tones; the RIGHT half is a lush yerba mate plantation with a giant mate gourd statue, thermos and rich green tones. Golden hour sky with clouds. Background slightly soft so characters can stand in front.", []),
 IMG / "arena_duelo_serio.png": ("Empty retro arcade fighting game stage at dusk under heavy grey clouds, wide 16:9, NO characters, NO people. Left half: coffee plantation with burlap sacks, muted browns. Right half: yerba mate plantation, muted greens. Melancholic, desaturated, light rain.", []),
 # ── ilustraciones por round ──
 IMG / "r1_yemen.png": ("15th-century Yemen: terraced green mountainsides with coffee shrubs, an old stone mountain town with tall mud-brick tower houses, arid peaks, warm afternoon light. No people in foreground.", []),
 IMG / "r1_sufies.png": ("15th-century Yemen, night: Sufi mystics in simple robes sitting in a circle in a candlelit stone room, sipping dark coffee from small cups to stay awake for night prayers, a clay coffee pot on embers. Respectful, contemplative, warm candlelight.", []),
 IMG / "r1_meca_prohibicion.png": ("Year 1511, an old Arabian city street of the Hejaz at dusk: city guards pour sacks of coffee beans onto a bonfire, a coffeehouse door is boarded shut, townspeople watch in dismay. Smoke, dramatic orange light. No religious buildings visible.", []),
 IMG / "r1_estambul.png": ("17th-century Ottoman Istanbul coffeehouse at night: men in turbans whisper conspiratorially over small coffee cups by lantern light, while a stern Ottoman guard looks in through the arched doorway. Mosques silhouettes on the skyline through the window.", []),
 IMG / "r1_funeral_cafetera.png": ("Comical scene, year 1794 in snowy Stockholm: a small solemn funeral procession of townspeople in 18th-century clothes and black mourning hats carrying a shiny copper coffee pot on a tiny coffin, some wiping tears with handkerchiefs. Funny yet period-accurate.", []),
 IMG / "r1_guaranies.png": ("Pre-colonial South America: Guaraní people in a lush subtropical forest clearing, preparing yerba mate leaves in a calabash gourd, a small fire, sunbeams through tall trees. Respectful, natural, documentary feel.", []),
 IMG / "r1_jesuitas.png": ("17th-century Jesuit mission (reducción) in Paraguay: a red sandstone church with a bell tower, orderly rows of yerba mate shrubs in the foreground, a Jesuit priest in black cassock and Guaraní workers carrying baskets of leaves. Golden light.", []),
 IMG / "r1_yerba_moneda.png": ("Colonial Paraguay village market, 1600s: people trading bundles and leather sacks of dried yerba mate leaves in exchange for cattle, cloth and tools instead of coins; a merchant weighs a sack on an old balance scale.", []),
 IMG / "r2_cafetal_colombia.png": ("Colombian coffee region: very steep emerald-green mountains covered in coffee plants, a colorful farmhouse with a wooden balcony full of flowers, a classic Willys jeep loaded with coffee sacks on a dirt road, morning mist.", []),
 IMG / "r3_cafeteria.png": ("Busy modern Latin American city café: a shiny espresso machine steaming on a wooden bar counter, cups lined up, customers at small tables, warm interior lighting, big window to the street.", []),
 IMG / "r3_yerba_paquete.png": ("Kitchen table close-up: a plain unbranded paper bag of yerba mate (blank, no text), a calabash mate gourd filled with green yerba and a metal bombilla, a steel thermos, a few loose green leaves. Cozy morning light.", []),
 IMG / "r4_teobromina.png": ("Still life: a mate gourd with bombilla next to broken pieces of dark chocolate and an open cacao pod with beans, tiny golden sparkles floating between them suggesting a shared chemical compound. Dark warm background.", []),
 IMG / "r4_estudio.png": ("A scientist's desk at night: tall stacks of research papers, a laptop showing colorful charts (no text), several coffee cups, a magnifying glass, a desk lamp. Scholarly and slightly humorous mood.", []),
 IMG / "r4_termometro.png": ("Close-up: a steaming hot mate gourd and a steaming coffee cup side by side next to a giant old-fashioned glass thermometer whose red liquid reaches a glowing red danger zone (thermometer with plain tick marks only, no numbers). Wisps of hot steam, warning mood.", []),
 IMG / "r4_insomnio.png": (f"Funny scene: {GATO} in striped pajamas (still wearing his round glasses) lies in bed at night wide awake with huge open eyes staring at the ceiling, an empty coffee cup on the nightstand, moonlight through the window, an analog clock with hands only.", [RG]),
 IMG / "r5_dolor_cabeza.png": (f"Comedic scene: {GATO} slumped at his desk holding his head with both paws, suffering a headache, cartoon stars and a little storm cloud above his head, an EMPTY coffee cup tipped over in front of him, grumpy face.", [RG]),
 IMG / "r5_cafeteria_solo.png": (f"Comedic scene: {GATO} sits alone at a small table in a crowded coffee shop with a laptop and a latte, surrounded by other customers (humans) each also sitting alone staring at their own laptops and phones. Nobody talks. Warm café light, ironic mood.", [RG]),
 IMG / "r6_finca_pequena.png": ("A small family coffee farm on a hillside: a modest house, a mother, father and teenage son picking red coffee cherries together, drying coffee beans on a patio, chickens, green mountains. Hopeful morning light.", []),
 IMG / "r6_arriero_mula.png": ("A Colombian coffee grower with a white sombrero, a striped poncho over his shoulder and a mustache, walking along a steep mountain path leading a mule loaded with burlap coffee sacks, misty green mountains. Classic, proud. (generic person, not any brand mascot)", []),
 IMG / "r6_eje_cafetero.png": ("The Colombian Coffee Cultural Landscape: very tall wax palm trees in the green Cocora valley, and in the foreground a colorful colonial town street with painted wooden balconies, flowers and a jeep. Sunny, vibrant.", []),
 IMG / "r6_yerbal_exportacion.png": ("Yerba mate industry in Argentina: rows of yerba mate shrubs on red earth in the foreground, a drying mill with smoke in the middle, and in the distance trucks heading to a river port with stacked shipping containers. Bright day.", []),
 IMG / "r6_mate_identidad.png": ("Montevideo rambla at sunset by the wide river: people walking and sitting with a thermos tucked under the arm and a mate gourd in hand, an old man, a couple, a student. Warm, everyday, proud identity.", []),
 IMG / "r7_clima_seco.png": ("Drought on a coffee farm: withered brown coffee plants under a scorching white sun, cracked dry earth, dusty heat haze, a dry irrigation ditch. Somber, desaturated.", []),
 IMG / "r7_manos_cosecha.png": ("Somber close-up of the weathered, cracked hands of an elderly farm worker holding a small pile of red coffee cherries, dim light, dignified and sad. Nothing else in frame.", []),
 IMG / "r7_tarefero.png": ("Dawn in a yerba mate field: a group of tired harvest workers (tareferos) cutting branches with machetes and loading them onto big cloth bundles, an old truck waiting, red dust, cold blue morning light. Somber, dignified.", []),
 IMG / "r8_uruguay_rambla.png": ("A Montevideo city square in the afternoon: two friends on a park bench sharing mate, one pouring hot water from a thermos into the gourd, pigeons, old buildings and trees. Relaxed and cheerful.", []),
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

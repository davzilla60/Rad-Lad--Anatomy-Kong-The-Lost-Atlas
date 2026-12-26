# The Lost Atlas

(Formerly "Anatomy Kong: The Lost Atlas". The repo, file and film names keep the old name so existing links still work.)

A Rad-Lad retro jungle platformer that teaches anatomy. Dr Dissection has stolen the Atlas of Anatomy and scattered its pages across Anatomia; the great chapters are guarded by his five lieutenants. You play a radiographer who is pulled into this world to put it right.

## Now playable
- Opening cinematic, "The Theft of the Atlas" (about 2 minutes, skippable): the corridor and golden vault door, Dr Dissection taking the Atlas, the radiographer's arrival, the pages swirling and bursting across the night sky of Anatomia, the lieutenants, Dr Dissection's portal exit, and the last page landing in the radiographer's hands. Letterboxed, with camera moves, auto-advancing subtitles, close-up panels from the concept art, and a synthesised score.
- World 1, Fossil Falls: 1-1 "Welcome to the Jungle" (arm and hand), 1-2 "Shin Deep" (hip to foot, a waterfall gorge with moving logs and swinging weights) and 1-3 "Get a Backbone" (skull, spine and trunk, in the fossil caves with crumbling slabs, lifts and roll tunnels). "An Unwelcome Visitor" plays after 1-3. Layouts are in `BUILD` in game.html.
- Fossil Falls 1-4 "Disc Jockey" (along the giant's spine, tail to skull: springy discs, and the tips of the spinous processes make a high road), 1-5 "Phalanx Peaks" (a climb up and over its five fingers; the only level that scrolls upwards, with a marrow cave in the ring finger) and 1-6 "Ribcage Rumble" (inside the chest: curved rib bridges, and tremors that shake splinters loose). Ten images each.
- Fossil Falls 1-7 "Open Wide" (`src/dental.js`): inside the giant's mouth, over molars, braces, a toothbrush and a biting upper tooth. Jasper explains FDI tooth numbers with a lit-up chart, including how to say them (37 is "three seven"), then ten OPG and cone beam CT images. Eight of the ten images are carried by dental creatures instead of skeletons (`src/dental_foes.js`): the Chomper, Plaque Pack, Cavity Creeper, Wisdom Wrecker and Root Raiders. Each attacks until it's dizzy; walk up to it then to get its question. Lines: `cinematic/voice/dent_gen.py`.
- Fossil Falls 1-8 "Pelvic Peril" (`src/pelvis.js`): across the giant's pelvis. Climb the iliac crest under rolling stones, turn giant ball-and-socket joints with levers or by standing on them, and run through the obturator foramina to the sacrum. Ten X-ray, CT and 3D CT images; three new creatures carry eight of them: Osteo-Rollers, Rattlebones and Crawling Carpals.
- Fossil Falls 1-9 "Femur Falls" (`src/femur.js`): a giant thigh bone, shaped from a real CT scan, bridges a sunset ravine. Climb past the head and neck, cross the greater trochanter, then run: three stretches break up behind the player. Ten X-ray, CT and 3D CT images, eight of them carried by Fossil Skitters (new) and Osteo-Rollers. Clearing it opens 1-10.
- Fossil Falls 1-10 "Foramen Fortress" (`src/foramen.js`): through the openings of the giant's skull base. Five passages each end in a hall whose wall is a real view of the skull. Climb to the opening that is asked for (foramen magnum, hypoglossal canal, jugular foramen, optic canal, superior orbital fissure) and go in; any other loops back and keeps its name. Fifteen images: four CT or MRI, two cone beam CT, and nine 3D models that turn, with the nerve or artery shown after a right answer (`assets/foramen/`). New: Skeletal Sentries, Osteo-Golems and Great Bone Bats. Clearing it opens the 1-11 boss.
- "The Nerve Gate" (`src/gate.js`, film: `cinematic/anim/gate3d.py`): plays at the end of 1-10 and ends on a choice, to challenge an optional boss on the nerves of the skull or carry on to 1-11. The choice opens the Wild Warden.
- The Wild Warden (`src/warden.js`): the optional boss, a squirrel with twelve hearts, one for each cranial nerve. Five moves (Acorn Barrage, Tail Tornado, Canopy Pounce, Nerve Snare and the Twelve Pathways, where the right lane is the answer). Models: `tools/fossil/nerves`; art: `tools/fossil/warden`; voices: `cinematic/voice/warden_gen.py`.
- The Acorn of Revelation (`src/acorn.js`): the prize. C, controller Y or the acorn button throws it: the enemy it hits is stunned and shows its image. Not in boss fights.
- Skeletons: ten images a level (fifteen in 1-10), each carrying one real X-ray, CT or MRI image with a bone glowing (`FOSSIL` in game.html). A wrong answer gives a hint and another try. Image sources: `assets/xray/SOURCES.md`.
- Enemies: Knuckle Crab, Vertebat and Osteophyte, plus the Marrow Marksman (fires bone arrows: jump them or roll under), the Bone Bat (sleeps overhead, then swoops) and the Rib Guard (its ribcage shield bounces you off the front: jump over it or strike from behind). Touching one asks a quick question.
- Music: a loop for the vault and one for each level setting (from the jungle to the skull fortress), made with ElevenLabs Music (`cinematic/voice/level_music.py`).
- Level buttons on the title screen for the levels already reached. For testing, add `#editor` for a menu of every cutscene and level (with no-damage and next-skeleton buttons; progress isn't saved), or `#1-1` to `#1-11` to the address and press Start.
- Anatomy challenge: name the glowing bone at the plinth to rebuild the bone bridge.
- Enemy quizzes: bump into an enemy and it asks a Fossil Falls anatomy question (`QBANK` in game.html). Right defeats it; wrong costs a heart, shows the answer, and the enemy stays.
- Markers: "A Bone to Pick", "No Bones About It", "Anatomically Correct", "Best Foot Forward", "Showing Some Backbone", "Got Your Back", "High Five", "Rib-Roaring Success" and "Picture Perfect" (`MARKERS` in game.html).

## Controls
Arrows/WASD run and climb, Z/Space jump, X/Shift roll (for speed; it no longer defeats enemies), Up reads a plinth, Esc skips the intro. Touch: d-pad plus JUMP and ROLL buttons.

## Build
`game.html` is the source. `python tools/cut_concept.py` cuts the hero sprites and dialogue portraits out of `assets/concept/character_sheet.png` into `assets/sprites/`; `python build.py` then writes the self-contained `index.html` and `anatomy-kong.embed.html` (for Wix).

The game draws a 384x224 world at 3x resolution (1152x672), so art can carry the finer detail of the concept sheet. `python build.py --preview` writes `_preview.html`, which loads images as separate files, for testing on a local server.

The hero sprites and dialogue portraits come from Rad-Lad's concept sheet; the world, enemies, props and cutscene sets are original art drawn in code.

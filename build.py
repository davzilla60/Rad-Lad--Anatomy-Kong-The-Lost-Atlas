"""Build index.html / anatomy-kong.embed.html from game.html + assets/.

The world art is drawn in code. The build inlines the Rad-Lad logo, the
sprites/portraits cut from the concept sheet (run tools/cut_concept.py first)
and, when it has been rendered, the 3D opening cinematic's subtitle/sound
timing (cinematic/anim); the video itself is linked, not inlined (VIDEO_URL).

Usage:  python build.py            -> index.html + anatomy-kong.embed.html (self-contained)
        python build.py --preview  -> _preview.html (references assets/ files; for local testing,
                                      because this machine's local server stalls on large files)
"""
import base64, json, sys
from pathlib import Path

ROOT = Path(__file__).parent
A = ROOT / "assets"


CINE = ROOT / "cinematic" / "anim"
VIDEO = CINE / "theft_of_the_atlas_game.mp4"     # made by cinematic/anim/encode.py
# The video is too big to inline at a quality that keeps the pixel edges, so the
# full build streams it from the repo through jsDelivr (it serves GitHub files
# with the right video type). If it can't load, the game plays the code-drawn
# cinematic instead. The preview build uses the local file.
VIDEO_URL = ("https://cdn.jsdelivr.net/gh/davzilla60/Rad-Lad--Anatomy-Kong-The-Lost-Atlas@main/"
             "cinematic/anim/{}")
AUDIO_URL = ("https://cdn.jsdelivr.net/gh/davzilla60/Rad-Lad--Anatomy-Kong-The-Lost-Atlas@main/"
             "assets/audio/{}")
FILMS = {"f": CINE / "theft_of_the_atlas_f.mp4"}   # made by anim/encode3d.py


def data_uri(p):
    mime = {".png": "image/png", ".mp4": "video/mp4"}.get(p.suffix, "image/jpeg")
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


def main():
    preview = "--preview" in sys.argv
    ref = (lambda f: f.relative_to(ROOT).as_posix()) if preview else data_uri
    assets = {"logo_mark": ref(A / "logo_mark.png")}
    for f in sorted((A / "sprites").glob("*.png")):
        assets[f.stem] = ref(f)
    for f in sorted((A / "xray").glob("*.jpg")):          # real films the enemies hold up (credits: assets/xray/SOURCES.md)
        assets["xr_" + f.stem] = ref(f)
    for f in sorted((A / "boss").glob("*.jpg")):          # the 1-11 arena (tools/fight_sprites_post.py)
        assets[f.stem] = ref(f)
    timing = "null"
    films = {k: f for k, f in FILMS.items() if f.exists()}
    link = lambda f: f.relative_to(ROOT).as_posix() if preview else VIDEO_URL.format(f.name)
    if (films or VIDEO.exists()) and (CINE / "timing.json").exists():
        assets["cine_video"] = link(films.get("f", VIDEO))
        timing = json.dumps(json.loads((CINE / "timing.json").read_text(encoding="utf-8")))
    # tutorial Scene 1 (Jasper): its own timing
    tut = {k: CINE / f"tutorial_scene1_{k}.mp4" for k in ("f",)}
    tut_timing = "null"
    if all(f.exists() for f in tut.values()) and (CINE / "timing_j1.json").exists():
        for k, f in tut.items():
            assets["tut1_video"] = link(f)
        tut_timing = json.dumps(json.loads((CINE / "timing_j1.json").read_text(encoding="utf-8")))
    # tutorial Scenes 7-8 (the overlook): its own timing
    t78 = {k: CINE / f"tutorial_scene78_{k}.mp4" for k in ("f",)}
    t78_timing = "null"
    if all(f.exists() for f in t78.values()) and (CINE / "timing_j78.json").exists():
        for k, f in t78.items():
            assets["tut78_video"] = link(f)
        t78_timing = json.dumps(json.loads((CINE / "timing_j78.json").read_text(encoding="utf-8")))
    # "An Unwelcome Visitor" (after Fossil Falls 1-3): its own timing
    uv = {k: CINE / f"visitor_{k}.mp4" for k in ("f",)}
    uv_timing = "null"
    if all(f.exists() for f in uv.values()) and (CINE / "timing_uv.json").exists():
        for k, f in uv.items():
            assets["uv_video"] = link(f)
        uv_timing = json.dumps(json.loads((CINE / "timing_uv.json").read_text(encoding="utf-8")))
    # "The End of the Road" (before the Level 10 boss): its own timing
    b1, b1_timing = CINE / "boss1.mp4", "null"
    if b1.exists() and (CINE / "timing_b1.json").exists():
        assets["b1_video"] = link(b1)
        b1_timing = json.dumps(json.loads((CINE / "timing_b1.json").read_text(encoding="utf-8")))
    # "The Heart of the Island" (Katrina beaten once; Marrow Master rises): its own timing
    b2, b2_timing = CINE / "boss2.mp4", "null"
    if b2.exists() and (CINE / "timing_b2.json").exists():
        assets["b2_video"] = link(b2)
        b2_timing = json.dumps(json.loads((CINE / "timing_b2.json").read_text(encoding="utf-8")))
    # "What's in a Name?" (World 2, Muscle Mayhem, opening): its own timing
    m1, m1_timing = CINE / "muscle1.mp4", "null"
    if m1.exists() and (CINE / "timing_m1.json").exists():
        assets["m1_video"] = link(m1)
        m1_timing = json.dumps(json.loads((CINE / "timing_m1.json").read_text(encoding="utf-8")))
    # "The Fine Print" (secret scene after Katrina's defeat): its own timing. Until the film is rendered, only the preview has it, as the rough draft
    fp, fp_timing = CINE / "fineprint.mp4", "null"
    if not fp.exists() and preview:
        fp = CINE / "fine_print_draft.mp4"
    if fp.exists() and (CINE / "timing_fp.json").exists():
        assets["fp_video"] = link(fp)
        fp_timing = json.dumps(json.loads((CINE / "timing_fp.json").read_text(encoding="utf-8")))
    # "The Nerve Gate" (end of 1-10): its own timing; the preview has the rough draft until the film is rendered
    ng, ng_timing = CINE / "nervegate.mp4", "null"
    if not ng.exists() and preview:
        ng = CINE / "nerve_gate_draft.mp4"
    if ng.exists() and (CINE / "timing_ng.json").exists():
        assets["ng_video"] = link(ng)
        ng_timing = json.dumps(json.loads((CINE / "timing_ng.json").read_text(encoding="utf-8")))
    # "The Plexus Gate" (end of 2-5): the same arrangement
    pg, pg_timing = CINE / "plexusgate.mp4", "null"
    if not pg.exists() and preview:
        pg = CINE / "plexus_gate_draft.mp4"
    if pg.exists() and (CINE / "timing_pg.json").exists():
        assets["pg_video"] = link(pg)
        pg_timing = json.dumps(json.loads((CINE / "timing_pg.json").read_text(encoding="utf-8")))
    # "The Vault Keeper" (end of 2-3): the same arrangement
    vk, vk_timing = CINE / "vaultkeeper.mp4", "null"
    if not vk.exists() and preview:
        vk = CINE / "vault_keeper_draft.mp4"
    if vk.exists() and (CINE / "timing_vk.json").exists():
        assets["vk_video"] = link(vk)
        vk_timing = json.dumps(json.loads((CINE / "timing_vk.json").read_text(encoding="utf-8")))
    # the Keeper's fight with Katrina, the scene after that one (where it plays is not settled: so far only the editor shows it, and only the preview links it)
    dl, dl_timing = CINE / "vaultfight.mp4", "null"
    if not dl.exists():
        dl = CINE / "vault_fight_draft.mp4"
    if preview and dl.exists() and (CINE / "timing_dl.json").exists():
        assets["dl_video"] = link(dl)
        dl_timing = json.dumps(json.loads((CINE / "timing_dl.json").read_text(encoding="utf-8")))
    # the lieutenants' secret scene, after the Wild Warden: the same arrangement
    lt, lt_timing = CINE / "lieutenants.mp4", "null"
    if not lt.exists() and preview:
        lt = CINE / "lieut_draft.mp4"
    if lt.exists() and (CINE / "timing_lt.json").exists():
        assets["lt_video"] = link(lt)
        lt_timing = json.dumps(json.loads((CINE / "timing_lt.json").read_text(encoding="utf-8")))
    # the tutorial's spoken lines (cinematic/voice/tut_pack.py): linked like the films
    au = A / "audio"
    tut_voice = "null"
    if (au / "tut_voice.json").exists() and all((au / f"tut_voice_{k}.mp3").exists() for k in "f"):
        for k in "f":
            f = au / f"tut_voice_{k}.mp3"
            assets["tut_voice_" + k] = f.relative_to(ROOT).as_posix() if preview else AUDIO_URL.format(f.name)
        tut_voice = (au / "tut_voice.json").read_text(encoding="utf-8")
    # the 1-11 fight's spoken lines (cinematic/voice/fight_gen.py)
    fight_voice = "null"
    if (au / "fight_voice.json").exists() and (au / "fight_voice.mp3").exists():
        f = au / "fight_voice.mp3"
        assets["fight_voice"] = f.relative_to(ROOT).as_posix() if preview else AUDIO_URL.format(f.name)
        fight_voice = (au / "fight_voice.json").read_text(encoding="utf-8")
    # the World 2 tutorial: pictures (cinematic/muscles) and spoken lines (cinematic/voice/mtut_gen.py), linked like the films
    mu, mus_data, mus_voice = A / "muscles", "null", "null"
    if (mu / "muscles.json").exists():
        for f in sorted(mu.glob("*.webp")) + sorted(mu.glob("*.jpg")):
            assets["mus_" + f.stem] = f.relative_to(ROOT).as_posix() if preview else AUDIO_URL.replace("assets/audio/", "assets/muscles/").format(f.name)
        mus_data = (mu / "muscles.json").read_text(encoding="utf-8")
    if (au / "muscle_voice.json").exists() and (au / "muscle_voice.mp3").exists():
        assets["muscle_voice"] = "assets/audio/muscle_voice.mp3" if preview else AUDIO_URL.format("muscle_voice.mp3")
        mus_voice = (au / "muscle_voice.json").read_text(encoding="utf-8")
    # the turning models in 1-10 (tools/fossil/foramen/), linked like the muscle pictures
    fo, for_data = A / "foramen", "null"
    if (fo / "foramen.json").exists():
        for f in sorted(fo.glob("*.webp")):
            assets["for_" + f.stem] = f.relative_to(ROOT).as_posix() if preview else AUDIO_URL.replace("assets/audio/", "assets/foramen/").format(f.name)
        for_data = (fo / "foramen.json").read_text(encoding="utf-8")
    # Jasper's tooth-number lesson in 1-7 (cinematic/voice/dent_gen.py)
    dent_voice = "null"
    if (au / "dent_voice.json").exists() and (au / "dent_voice.mp3").exists():
        assets["dent_voice"] = "assets/audio/dent_voice.mp3" if preview else AUDIO_URL.format("dent_voice.mp3")
        dent_voice = (au / "dent_voice.json").read_text(encoding="utf-8")
    # the rotator cuff lessons in 2-1 (cinematic/voice/cuff_gen.py)
    cuff_voice = "null"
    if (au / "cuff_voice.json").exists() and (au / "cuff_voice.mp3").exists():
        assets["cuff_voice"] = "assets/audio/cuff_voice.mp3" if preview else AUDIO_URL.format("cuff_voice.mp3")
        cuff_voice = (au / "cuff_voice.json").read_text(encoding="utf-8")
    # the arm lessons in 2-2 (cinematic/voice/arm_gen.py)
    arm_voice = "null"
    if (au / "arm_voice.json").exists() and (au / "arm_voice.mp3").exists():
        assets["arm_voice"] = "assets/audio/arm_voice.mp3" if preview else AUDIO_URL.format("arm_voice.mp3")
        arm_voice = (au / "arm_voice.json").read_text(encoding="utf-8")
    # the thigh lessons in 2-4 (cinematic/voice/thigh_gen.py)
    quad_voice = "null"
    if (au / "thigh_voice.json").exists() and (au / "thigh_voice.mp3").exists():
        assets["thigh_voice"] = "assets/audio/thigh_voice.mp3" if preview else AUDIO_URL.format("thigh_voice.mp3")
        quad_voice = (au / "thigh_voice.json").read_text(encoding="utf-8")
    # the lessons in 2-5 (cinematic/voice/calf_gen.py)
    calf_voice = "null"
    if (au / "calf_voice.json").exists() and (au / "calf_voice.mp3").exists():
        assets["calf_voice"] = "assets/audio/calf_voice.mp3" if preview else AUDIO_URL.format("calf_voice.mp3")
        calf_voice = (au / "calf_voice.json").read_text(encoding="utf-8")
    # the lessons in 2-6 (cinematic/voice/citadel_gen.py)
    citadel_voice = "null"
    if (au / "citadel_voice.json").exists() and (au / "citadel_voice.mp3").exists():
        assets["citadel_voice"] = "assets/audio/citadel_voice.mp3" if preview else AUDIO_URL.format("citadel_voice.mp3")
        citadel_voice = (au / "citadel_voice.json").read_text(encoding="utf-8")
    # the abdominal wall lessons in 2-3 (cinematic/voice/abwall_gen.py)
    abwall_voice = "null"
    if (au / "abwall_voice.json").exists() and (au / "abwall_voice.mp3").exists():
        assets["abwall_voice"] = "assets/audio/abwall_voice.mp3" if preview else AUDIO_URL.format("abwall_voice.mp3")
        abwall_voice = (au / "abwall_voice.json").read_text(encoding="utf-8")
    # the Wild Warden (cinematic/voice/warden_gen.py)
    warden_voice = "null"
    if (au / "warden_voice.json").exists() and (au / "warden_voice.mp3").exists():
        assets["warden_voice"] = "assets/audio/warden_voice.mp3" if preview else AUDIO_URL.format("warden_voice.mp3")
        warden_voice = (au / "warden_voice.json").read_text(encoding="utf-8")
    # the Plexus Keeper (cinematic/voice/plexus_boss_gen.py)
    plexus_voice = "null"
    if (au / "plexus_voice.json").exists() and (au / "plexus_voice.mp3").exists():
        assets["plexus_voice"] = "assets/audio/plexus_voice.mp3" if preview else AUDIO_URL.format("plexus_voice.mp3")
        plexus_voice = (au / "plexus_voice.json").read_text(encoding="utf-8")
    # the tutorial level's music loop (cinematic/voice/music_pack.py)
    if (au / "tut_music.mp3").exists():
        f = au / "tut_music.mp3"
        assets["tut_music"] = f.relative_to(ROOT).as_posix() if preview else AUDIO_URL.format(f.name)
    # a loop for each Fossil Falls setting (cinematic/voice/level_music.py)
    for f in sorted(au.glob("music_*.mp3")):
        assets[f.stem] = f.relative_to(ROOT).as_posix() if preview else AUDIO_URL.format(f.name)
    src = (ROOT / "game.html").read_text(encoding="utf-8").replace("/*__MUSCLE_JS__*/", (ROOT / "src" / "muscle.js").read_text(encoding="utf-8")).replace("/*__GATE_JS__*/", (ROOT / "src" / "gate.js").read_text(encoding="utf-8")).replace("/*__ABWALL_JS__*/", (ROOT / "src" / "abwall.js").read_text(encoding="utf-8")).replace("/*__ARM_JS__*/", (ROOT / "src" / "arm.js").read_text(encoding="utf-8")).replace("/*__QUARRY_JS__*/", (ROOT / "src" / "quarry.js").read_text(encoding="utf-8")).replace("/*__CALF_JS__*/", (ROOT / "src" / "calf.js").read_text(encoding="utf-8")).replace("/*__CITADEL_JS__*/", (ROOT / "src" / "citadel.js").read_text(encoding="utf-8")).replace("/*__WARDEN_JS__*/", (ROOT / "src" / "warden.js").read_text(encoding="utf-8")).replace("/*__PLEXUS_JS__*/", (ROOT / "src" / "plexus.js").read_text(encoding="utf-8")).replace("/*__ACORN_JS__*/", (ROOT / "src" / "acorn.js").read_text(encoding="utf-8")).replace("/*__FORAMEN_JS__*/", (ROOT / "src" / "foramen.js").read_text(encoding="utf-8").replace("/*__FORAMEN__*/null", for_data)).replace("/*__FEMUR_JS__*/", (ROOT / "src" / "femur.js").read_text(encoding="utf-8")).replace("/*__PELVIS_JS__*/", (ROOT / "src" / "pelvis.js").read_text(encoding="utf-8")).replace("/*__DENTAL_JS__*/", (ROOT / "src" / "dental.js").read_text(encoding="utf-8") + (ROOT / "src" / "dental_foes.js").read_text(encoding="utf-8")).replace("/*__CUFF_JS__*/", (ROOT / "src" / "cuff.js").read_text(encoding="utf-8")).replace("/*__CUFF_VOICE__*/null", cuff_voice).replace("/*__DENT_VOICE__*/null", dent_voice).replace("/*__MUSCLES__*/null", mus_data).replace("/*__MUSCLE_VOICE__*/null", mus_voice)
    out = (src.replace("/*__ASSETS__*/{}", json.dumps(assets)).replace("/*__MUSIC_LEN__*/{}", (au / "music.json").read_text()).replace("/*__CINE_TIMING__*/null", timing)
           .replace("/*__TUT1_TIMING__*/null", tut_timing).replace("/*__TUT_VOICE__*/null", tut_voice).replace("/*__FIGHT_VOICE__*/null", fight_voice).replace("/*__WARDEN_VOICE__*/null", warden_voice).replace("/*__PLEXUS_VOICE__*/null", plexus_voice).replace("/*__ABWALL_VOICE__*/null", abwall_voice).replace("/*__ARM_VOICE__*/null", arm_voice).replace("/*__QUAD_VOICE__*/null", quad_voice).replace("/*__CALF_VOICE__*/null", calf_voice).replace("/*__CITADEL_VOICE__*/null", citadel_voice)
           .replace("/*__TUT78_TIMING__*/null", t78_timing).replace("/*__UV_TIMING__*/null", uv_timing).replace("/*__LT_TIMING__*/null", lt_timing).replace("/*__DL_TIMING__*/null", dl_timing).replace("/*__B1_TIMING__*/null", b1_timing).replace("/*__B2_TIMING__*/null", b2_timing).replace("/*__M1_TIMING__*/null", m1_timing).replace("/*__FP_TIMING__*/null", fp_timing).replace("/*__NG_TIMING__*/null", ng_timing).replace("/*__PG_TIMING__*/null", pg_timing).replace("/*__VK_TIMING__*/null", vk_timing)
           .replace("/*__FILMS__*/{}", (A / "xray" / "films.json").read_text(encoding="utf-8")))
    names = ["_preview.html"] if preview else ["index.html", "anatomy-kong.embed.html"]
    for n in names:
        (ROOT / n).write_text(out, encoding="utf-8")
    print(f"-> {', '.join(names)}, {len(out)/1e6:.2f} MB")


if __name__ == "__main__":
    main()

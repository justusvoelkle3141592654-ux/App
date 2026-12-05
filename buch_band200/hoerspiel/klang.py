"""Erzeugt Geräusche (AudioLDM) und Musik (MusicGen) für das Hörspiel.
Bereits vorhandene Dateien werden übersprungen.
Aufruf: python3 klang.py [sfx|musik|alle]
"""
import os, sys, json, time
import numpy as np, scipy.io.wavfile as wf, torch

HIER = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HIER, "klang")
torch.set_num_threads(4)

# key: (Prompt, Dauer s, Typ)  Typ: atmo (wird geloopt) oder sfx
SFX = {
    "hof_wind": ("warm wind rustling palm leaves, seagulls calling in the distance, outdoors", 10, "atmo"),
    "sturm_beginn": ("strong wind gusts and heavy rain beginning to fall, storm, outdoors", 10, "atmo"),
    "kueche_sturm": ("storm wind howling outside a house and rain drumming on a window, heard from indoors", 10, "atmo"),
    "dachzimmer_sturm": ("heavy rain pattering on a roof and a window, thunderstorm, heard from inside a room", 10, "atmo"),
    "nacht_regen": ("steady gentle rain at night, calm, heard from indoors", 10, "atmo"),
    "hof_regen_nacht": ("steady rain falling outdoors at night, water dripping from a roof", 10, "atmo"),
    "papier_blaettern": ("turning pages of a paper magazine", 3, "sfx"),
    "lkw_ankunft": ("old truck engine driving closer and stopping, engine turned off", 8, "sfx"),
    "autotuer": ("car door opening and slamming shut", 3, "sfx"),
    "tuer_auf": ("wooden door opening with a creak", 3, "sfx"),
    "abladen": ("unloading old wooden furniture from a truck, thumps and scraping", 6, "sfx"),
    "kiste_absetzen": ("heavy wooden chest being set down on the ground, thud", 3, "sfx"),
    "donner_fern": ("distant thunder rumbling", 6, "sfx"),
    "donner_nah": ("loud thunder clap close by, rumbling", 6, "sfx"),
    "geschirr": ("plates and cutlery clinking on a dinner table", 4, "sfx"),
    "tonne_rollt": ("empty metal barrel falls over and rolls on concrete", 6, "sfx"),
    "schreiben": ("pencil writing quickly on paper", 3, "sfx"),
    "metall_klicken": ("metal tool scratching and clicking inside a padlock", 4, "sfx"),
    "kopf_stoss": ("dull thud of a head bumping against a wooden beam", 2, "sfx"),
    "schritte_treppe": ("quick footsteps running down wooden stairs", 4, "sfx"),
    "lampe_klick": ("click of a flashlight switch", 2, "sfx"),
    "rennen": ("people running fast through puddles in the rain", 5, "sfx"),
    "zaun": ("someone climbing over a rattling chain link fence", 4, "sfx"),
    "auto_weg": ("car door slams in the distance, engine starts and the car drives away", 7, "sfx"),
    "klopfen_holz": ("knocking with knuckles on a wooden chest", 2, "sfx"),
}

MUSIK = {
    "titel": ("adventurous mysterious detective theme for a children's radio drama, catchy melody, orchestral strings, pizzicato, glockenspiel, drums, energetic", 22),
    "uebergang": ("short mysterious orchestral transition sting, strings and glockenspiel, detective radio drama", 6),
    "spannung": ("suspenseful mysterious ambient underscore, low strings, soft pulsing, night, tension, no drums", 20),
    "verfolgung": ("fast exciting chase music, driving strings and percussion, action, adventure", 15),
    "ende": ("adventurous detective theme for a children's radio drama, orchestral, triumphant ending, strings and glockenspiel", 20),
}


def norm(a, peak=0.9):
    a = a.astype(np.float32)
    m = np.max(np.abs(a)) or 1.0
    return a / m * peak


def sfx():
    from diffusers import AudioLDMPipeline
    pipe = AudioLDMPipeline.from_pretrained("cvssp/audioldm-m-full", torch_dtype=torch.float32)
    pipe.set_progress_bar_config(disable=True)
    g = torch.Generator().manual_seed(7)
    for k, (p, d, typ) in SFX.items():
        f = os.path.join(OUT, f"{k}.wav")
        if os.path.exists(f):
            continue
        t = time.time()
        a = pipe(p, num_inference_steps=100, audio_length_in_s=float(max(d, 4)), guidance_scale=3.0,
                 negative_prompt="low quality, music, speech, talking", generator=g).audios[0]
        a = a[: int(16000 * d)]
        wf.write(f, 16000, norm(a))
        print("sfx", k, round(time.time() - t), flush=True)


def musik():
    from transformers import AutoProcessor, MusicgenForConditionalGeneration
    p = AutoProcessor.from_pretrained("facebook/musicgen-small")
    m = MusicgenForConditionalGeneration.from_pretrained("facebook/musicgen-small")
    sr = m.config.audio_encoder.sampling_rate
    for k, (prompt, d) in MUSIK.items():
        f = os.path.join(OUT, f"musik_{k}.wav")
        if os.path.exists(f):
            continue
        t = time.time()
        inp = p(text=[prompt], padding=True, return_tensors="pt")
        torch.manual_seed(3)
        a = m.generate(**inp, max_new_tokens=int(d * 50) + 10, do_sample=True, guidance_scale=3.0)[0, 0].numpy()
        wf.write(f, sr, norm(a, 0.8))
        print("musik", k, round(time.time() - t), flush=True)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    was = sys.argv[1] if len(sys.argv) > 1 else "alle"
    if was in ("sfx", "alle"):
        sfx()
    if was in ("musik", "alle"):
        musik()

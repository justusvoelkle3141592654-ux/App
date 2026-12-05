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
    "dachzimmer_sturm": ("heavy rain on a window and thunder, thunderstorm", 10, "atmo"),
    "nacht_regen": ("gentle rain falling at night", 10, "atmo"),
    "hof_regen_nacht": ("steady rain falling outdoors, water dripping", 10, "atmo"),
    "papier_blaettern": ("turning pages of a paper magazine", 3, "sfx"),
    "lkw_ankunft": ("old truck engine driving closer and stopping, engine turned off", 8, "sfx"),
    "autotuer": ("car door opening and slamming shut", 3, "sfx"),
    "tuer_auf": ("door creaking open", 3, "sfx"),
    "abladen": ("moving heavy wooden furniture, thumps and scraping", 6, "sfx"),
    "kiste_absetzen": ("heavy wooden chest being set down on the ground, thud", 3, "sfx"),
    "donner_fern": ("thunder rumbling in the distance", 6, "sfx"),
    "donner_nah": ("loud thunder clap close by, rumbling", 6, "sfx"),
    "geschirr": ("plates and cutlery clinking on a dinner table", 4, "sfx"),
    "tonne_rollt": ("empty metal barrel falls over and rolls on concrete", 6, "sfx"),
    "schreiben": ("writing with a pencil on paper, scribbling", 3, "sfx"),
    "metall_klicken": ("lock picking, small metal clicking sounds", 4, "sfx"),
    "kopf_stoss": ("dull thud of a head bumping against a wooden beam", 2, "sfx"),
    "schritte_treppe": ("footsteps running down wooden stairs", 4, "sfx"),
    "lampe_klick": ("a single click of a plastic switch", 2, "sfx"),
    "rennen": ("footsteps running fast on wet ground", 5, "sfx"),
    "zaun": ("someone climbing over a rattling chain link fence", 4, "sfx"),
    "auto_weg": ("a car engine starts and the car drives away", 7, "sfx"),
    "klopfen_holz": ("knocking with knuckles on a wooden chest", 2, "sfx"),
    "moewen": ("seagulls calling over the ocean, waves in the distance", 8, "atmo"),
    "kies_schritte": ("footsteps walking on gravel", 4, "sfx"),
    "plane_flattert": ("tarpaulin flapping loudly in strong wind", 5, "sfx"),
    "blech_klappert": ("loose sheet metal rattling in the wind", 4, "sfx"),
    "ofen_auf": ("oven door opening, baking tray sliding out", 3, "sfx"),
    "telefon_auflegen": ("old telephone receiver being put down on the hook", 2, "sfx"),
    "schlafsack": ("rustling of a sleeping bag and blanket", 3, "sfx"),
    "fenster_regen": ("rain hitting a window pane hard, close up", 6, "sfx"),
    "schleichen": ("quiet creeping footsteps on a wooden floor at night", 4, "sfx"),
    "hintertuer_regen": ("door opens and heavy rain becomes louder outside", 4, "sfx"),
    "stolpern": ("someone stumbles over metal junk and keeps running", 3, "sfx"),
    "meer": ("ocean waves crashing against rocky cliffs, coast, wind", 10, "atmo"),
    "hoehle": ("water dripping inside a cave with echo, distant waves rumbling", 10, "atmo"),
    "innen": ("quiet indoor room tone with a clock ticking softly", 10, "atmo"),
    "nacht_grillen": ("crickets chirping at night outdoors, gentle wind", 10, "atmo"),
    "nebel": ("calm sea at night in thick fog, small waves lapping on rocks, very quiet", 10, "atmo"),
    "glocke": ("a single bright bronze bell struck once, ringing and decaying", 5, "sfx"),
    "tuer_klingel": ("doorbell ringing ding dong", 3, "sfx"),
    "telefon": ("old telephone ringing twice", 4, "sfx"),
    "hund": ("a dog barking a few times outdoors", 3, "sfx"),
    "moewen_sfx": ("seagulls calling close by", 4, "sfx"),
    "boot_motor": ("outboard motor boat engine starting and running on water", 6, "sfx"),
    "funk": ("walkie talkie radio static crackle and beep", 3, "sfx"),
    "kamera": ("camera shutter clicking several times", 3, "sfx"),
    "gitter": ("rattling and shaking a heavy iron gate with a chain", 3, "sfx"),
    "leiter": ("climbing up a rusty metal ladder, hands and feet on iron rungs", 4, "sfx"),
    "welle": ("big wave of water surging and rushing into a cave", 5, "sfx"),
    "fahrrad": ("riding a bicycle on a road, bicycle bell rings", 4, "sfx"),
    "tuer_zu": ("window slammed shut", 2, "sfx"),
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


def best(keys, n=3):
    """Mehrere Kandidaten erzeugen und den mit der besten CLAP-Übereinstimmung behalten."""
    from diffusers import AudioLDMPipeline
    from transformers import ClapModel, ClapProcessor
    import librosa
    pipe = AudioLDMPipeline.from_pretrained("cvssp/audioldm-m-full", torch_dtype=torch.float32)
    pipe.set_progress_bar_config(disable=True)
    cm = ClapModel.from_pretrained("laion/clap-htsat-unfused"); cp = ClapProcessor.from_pretrained("laion/clap-htsat-unfused")
    for k in keys:
        p, d, typ = SFX[k]
        cands = []
        for seed in range(n):
            a = pipe(p, num_inference_steps=100, audio_length_in_s=float(max(d, 4)), guidance_scale=3.0,
                     negative_prompt="low quality, music, speech, talking, noise",
                     generator=torch.Generator().manual_seed(100 + seed)).audios[0][: int(16000 * d)]
            cands.append(a)
        with torch.no_grad():
            te = cm.get_text_features(**cp(text=[p], return_tensors="pt", padding=True))
            ae = cm.get_audio_features(**cp(audios=[librosa.resample(c, orig_sr=16000, target_sr=48000) for c in cands],
                                            sampling_rate=48000, return_tensors="pt"))
        sim = (torch.nn.functional.normalize(ae, dim=-1) @ torch.nn.functional.normalize(te, dim=-1).T)[:, 0]
        i = int(sim.argmax())
        wf.write(os.path.join(OUT, f"{k}.wav"), 16000, norm(cands[i]))
        print("best", k, [round(float(x), 2) for x in sim], flush=True)


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "best":
        best(sys.argv[2:]); sys.exit()
    os.makedirs(OUT, exist_ok=True)
    was = sys.argv[1] if len(sys.argv) > 1 else "alle"
    if was in ("sfx", "alle"):
        sfx()
    if was in ("musik", "alle"):
        musik()

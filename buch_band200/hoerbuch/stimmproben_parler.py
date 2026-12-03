"""5 Hoerproben mit Parler-TTS Mini Multilingual v1.1 (Apache-2.0)."""
import os, subprocess, sys, time
import numpy as np, soundfile as sf, torch
from parler_tts import ParlerTTSForConditionalGeneration
from transformers import AutoTokenizer

H = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(H, "proben_parler"); os.makedirs(OUT, exist_ok=True)
REPO = "parler-tts/parler-tts-mini-multilingual-v1.1"
TEXT = ["Kapitel eins. Licht im Sturm.",
        "Der Wind kam am späten Nachmittag. Zuerst war es nur ein warmer Hauch, der die Palmen an der Uferstraße von Rocky Beach ein wenig zum Rascheln brachte.",
        "Dann wurde der Himmel über dem Pazifik gelb wie altes Papier, und schließlich schob sich eine dunkle, schwere Wolkenwand vom Meer heran, als wolle sie die ganze Küste zudecken.",
        "„Das gibt was“, sagte Peter Shaw und blickte hinaus aufs Wasser.",
        "„Mein Vater hat heute Morgen gesagt, der Wetterbericht meldet den stärksten Sommersturm seit Jahren.“",
        "„Dein Vater sagt das bei jedem zweiten Gewitter“, meinte Bob Andrews und schob seine Brille zurecht."]
PAUSE = [1.0, 0.5, 0.8, 0.4, 0.7, 0.6]
STIL = ("speaks in a warm, expressive storytelling voice at a moderate pace, "
        "with very clear audio quality and very close recording, no background noise.")
PROBEN = [("01", "Christopher", "Christopher " + STIL),
          ("02", "Nicole", "Nicole " + STIL),
          ("03", "Megan", "Megan " + STIL),
          ("04", "Michelle", "Michelle " + STIL),
          ("05", "tiefer_Maennerstimme", "A man with a deep, calm voice " + STIL)]
NUR = sys.argv[1:]  # optional: nur bestimmte Nummern

model = ParlerTTSForConditionalGeneration.from_pretrained(REPO)
tok = AutoTokenizer.from_pretrained(REPO, config=model.config.text_encoder)
dtok = AutoTokenizer.from_pretrained(model.config.text_encoder._name_or_path)
sr = model.config.sampling_rate
for nr, name, desc in PROBEN:
    if NUR and nr not in NUR:
        continue
    t0 = time.time()
    teile = []
    for i, (t, p) in enumerate(zip(TEXT, PAUSE)):
        torch.manual_seed(3)
        d = dtok(desc, return_tensors="pt")
        pr = tok(t, return_tensors="pt")
        gen = model.generate(input_ids=d.input_ids, attention_mask=d.attention_mask,
                             prompt_input_ids=pr.input_ids, prompt_attention_mask=pr.attention_mask)
        teile += [gen.cpu().numpy().squeeze(), np.zeros(int(sr * p))]
    wav = os.path.join(OUT, f"tmp{nr}.wav")
    sf.write(wav, np.concatenate(teile), sr)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-af", "loudnorm=I=-16:TP=-1.5",
                    "-ar", "44100", "-b:a", "192k", os.path.join(OUT, f"Parler_{nr}_{name}.mp3")], check=True)
    os.remove(wav)
    print("FERTIG", nr, name, round(time.time() - t0), "s", flush=True)

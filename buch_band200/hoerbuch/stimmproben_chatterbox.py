"""5 Hoerproben mit Chatterbox Multilingual (MIT-Lizenz). Stimmvorlagen sind synthetische Stimmen
aus den Piper- und XTTS-Proben, keine echten Personen-Aufnahmen."""
import os, subprocess, torch, torchaudio
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

H = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(H, "proben_chatterbox")
TEXT = ["Kapitel eins. Licht im Sturm.",
        "Der Wind kam am späten Nachmittag. Zuerst war es nur ein warmer Hauch, der die Palmen an der Uferstraße von Rocky Beach ein wenig zum Rascheln brachte.",
        "Dann wurde der Himmel über dem Pazifik gelb wie altes Papier, und schließlich schob sich eine dunkle, schwere Wolkenwand vom Meer heran, als wolle sie die ganze Küste zudecken.",
        "„Das gibt was“, sagte Peter Shaw und blickte hinaus aufs Wasser.",
        "„Mein Vater hat heute Morgen gesagt, der Wetterbericht meldet den stärksten Sommersturm seit Jahren.“",
        "„Dein Vater sagt das bei jedem zweiten Gewitter“, meinte Bob Andrews und schob seine Brille zurecht."]
PAUSE = [1.0, 0.5, 0.8, 0.4, 0.7, 0.6]
PROBEN = [("01", "Standardstimme", None, 0.5),
          ("02", "Vorlage_Thorsten", "thorsten.wav", 0.5),
          ("03", "Vorlage_Damien", "damien.wav", 0.5),
          ("04", "Vorlage_Ana", "ana.wav", 0.5),
          ("05", "Vorlage_Viktor_lebendig", "viktor.wav", 0.7)]
m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
for nr, name, ref, ex in PROBEN:
    torch.manual_seed(1)
    teile = []
    for t, p in zip(TEXT, PAUSE):
        kw = dict(language_id="de", exaggeration=ex, cfg_weight=0.5)
        if ref:
            kw["audio_prompt_path"] = os.path.join(H, "referenz", ref)
        w = m.generate(t, **kw)
        teile += [w, torch.zeros(1, int(m.sr * p))]
    wav = os.path.join(OUT, "tmp.wav")
    torchaudio.save(wav, torch.cat(teile, dim=1), m.sr)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-af", "loudnorm=I=-16:TP=-1.5",
                    "-ar", "44100", "-b:a", "192k", os.path.join(OUT, f"Chatterbox_{nr}_{name}.mp3")], check=True)
    os.remove(wav)
    print("FERTIG", nr, name, flush=True)

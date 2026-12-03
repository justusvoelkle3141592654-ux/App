"""10 Hoerproben mit XTTS-v2 (Coqui Public Model License, nicht-kommerziell; vom Nutzer akzeptiert)."""
import os, subprocess, time
os.environ["COQUI_TOS_AGREED"] = "1"
from TTS.api import TTS

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "proben")
TEXT = ("Kapitel eins. Licht im Sturm. "
        "Der Wind kam am späten Nachmittag. Zuerst war es nur ein warmer Hauch, der die Palmen an der Uferstraße "
        "von Rocky Beach ein wenig zum Rascheln brachte. Dann wurde der Himmel über dem Pazifik gelb wie altes Papier, "
        "und schließlich schob sich eine dunkle, schwere Wolkenwand vom Meer heran, als wolle sie die ganze Küste zudecken. "
        "„Das gibt was“, sagte Peter Shaw und blickte hinaus aufs Wasser. „Mein Vater hat heute Morgen gesagt, "
        "der Wetterbericht meldet den stärksten Sommersturm seit Jahren.“ "
        "„Dein Vater sagt das bei jedem zweiten Gewitter“, meinte Bob Andrews und schob seine Brille zurecht.")
SPRECHER = [("01", "Viktor Eka", "maennlich"), ("02", "Damien Black", "maennlich"),
            ("03", "Craig Gutsy", "maennlich"), ("04", "Baldur Sanjin", "maennlich"),
            ("05", "Aaron Dreschner", "maennlich"), ("06", "Ludvig Milivoj", "maennlich"),
            ("07", "Ana Florence", "weiblich"), ("08", "Claribel Dervla", "weiblich"),
            ("09", "Gitta Nikolina", "weiblich"), ("10", "Brenda Stern", "weiblich")]

tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2")
for nr, name, art in SPRECHER:
    t = time.time()
    wav = os.path.join(OUT, f"tmp_{nr}.wav")
    tts.tts_to_file(text=TEXT, speaker=name, language="de", file_path=wav, split_sentences=True)
    mp3 = os.path.join(OUT, f"Probe_{nr}_{art}_{name.split()[0]}.mp3")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-af", "loudnorm=I=-16:TP=-1.5",
                    "-ar", "44100", "-b:a", "192k", mp3], check=True)
    os.remove(wav)
    print(nr, name, f"{time.time()-t:.0f}s", flush=True)

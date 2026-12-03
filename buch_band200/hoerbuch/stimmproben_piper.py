"""10 Hoerproben mit Piper-Stimmen (gleiche Einstellungen wie der erste Test, ohne Effekte)."""
import io, os, subprocess, wave
from piper import PiperVoice, SynthesisConfig

V = "/tmp/claude-0/voices/"
BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "proben_piper")
os.makedirs(OUT, exist_ok=True)
TEXT = ["Kapitel eins. Licht im Sturm.",
        "Der Wind kam am späten Nachmittag. Zuerst war es nur ein warmer Hauch, der die Palmen an der Uferstraße "
        "von Rocky Beach ein wenig zum Rascheln brachte. Dann wurde der Himmel über dem Pazifik gelb wie altes Papier, "
        "und schließlich schob sich eine dunkle, schwere Wolkenwand vom Meer heran, als wolle sie die ganze Küste zudecken.",
        "„Das gibt was“, sagte Peter Shaw und blickte hinaus aufs Wasser. „Mein Vater hat heute Morgen gesagt, "
        "der Wetterbericht meldet den stärksten Sommersturm seit Jahren.“",
        "„Dein Vater sagt das bei jedem zweiten Gewitter“, meinte Bob Andrews und schob seine Brille zurecht."]
STIMMEN = [("01", "thorsten-high", None, "maennlich_Thorsten_hoch"),
           ("02", "thorsten-medium", None, "maennlich_Thorsten_mittel"),
           ("03", "thorsten_emotional-medium", 4, "maennlich_Thorsten_neutral"),
           ("04", "thorsten_emotional-medium", 0, "maennlich_Thorsten_heiter"),
           ("05", "karlsson-low", None, "maennlich_Karlsson"),
           ("06", "pavoque-low", None, "maennlich_Pavoque"),
           ("07", "kerstin-low", None, "weiblich_Kerstin"),
           ("08", "ramona-low", None, "weiblich_Ramona"),
           ("09", "eva_k-x_low", None, "weiblich_Eva"),
           ("10", "mls-medium", 20, "MLS_Sprecher20")]

for nr, modell, spk, name in STIMMEN:
    voice = PiperVoice.load(V + f"de_DE-{modell}.onnx")
    sr = voice.config.sample_rate
    cfg = SynthesisConfig(speaker_id=spk, length_scale=1.08, noise_scale=0.6, noise_w_scale=0.8)
    pcm = b""
    for i, t in enumerate(TEXT):
        buf = io.BytesIO()
        with wave.open(buf, "wb") as w:
            voice.synthesize_wav(t, w, syn_config=cfg)
        buf.seek(0)
        with wave.open(buf) as w:
            pcm += w.readframes(w.getnframes())
        pcm += b"\x00\x00" * int(sr * (1.2 if i == 0 else 0.7))
    tmp = os.path.join(OUT, "tmp.wav")
    with wave.open(tmp, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm)
    mp3 = os.path.join(OUT, f"Piper_{nr}_{name}.mp3")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-af", "loudnorm=I=-16:TP=-1.5",
                    "-ar", "44100", "-b:a", "192k", mp3], check=True)
    os.remove(tmp)
    print(nr, name, flush=True)

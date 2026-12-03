"""Erzeugt eine ca. 5-minuetige Hoerbuch-Probe (Anfang Kapitel 1) mit Piper TTS."""
import re, sys, wave, subprocess, os
from piper import PiperVoice, SynthesisConfig

BASE = os.path.dirname(os.path.abspath(__file__))
MODEL = sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-0/voices/de_DE-thorsten-high.onnx"
ZIEL = 300.0  # Sekunden
voice = PiperVoice.load(MODEL)
cfg = SynthesisConfig(length_scale=1.08, noise_scale=0.6, noise_w_scale=0.8)
sr = voice.config.sample_rate

raw = open(os.path.join(BASE, "..", "kapitel", "01.txt"), encoding="utf-8").read()
blocks = [b.strip() for b in re.split(r"\n\s*\n", raw) if b.strip()]
titel = blocks[0].lstrip("# ")
texte = ["Die drei Fragezeichen Kids. Band zweihundert. Das Licht der Pelikanspitze.",
         "Ein inoffizielles Fanprojekt.", f"Kapitel eins. {titel}."]
texte += [" ".join(b.split()) for b in blocks[1:] if not b.startswith("[[BILD")]

def synth(t):
    import io
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        voice.synthesize_wav(t, w, syn_config=cfg)
    buf.seek(0)
    with wave.open(buf) as w:
        return w.readframes(w.getnframes())

def stille(s):
    return b"\x00\x00" * int(sr * s)

pcm = b""
for i, t in enumerate(texte):
    teil = synth(t)
    pause = 1.4 if i < 3 else 0.7
    if (len(pcm) + len(teil)) / 2 / sr > ZIEL + 5:
        break
    pcm += teil + stille(pause)
    print(f"{len(pcm)/2/sr:6.1f}s  {t[:50]}")
out = os.path.join(BASE, "hoerbuch_test.wav")
with wave.open(out, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm + stille(1.0))
mp3 = os.path.join(BASE, "Hoerbuch_Test_Kapitel1.mp3")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out, "-af", "loudnorm=I=-16:TP=-1.5",
                "-ar", "44100", "-b:a", "192k", mp3], check=True)
os.remove(out)
print("fertig:", mp3)

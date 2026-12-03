"""Hoerbuch-Probe (ca. 5 Minuten, Anfang Kapitel 1) mit Piper TTS.
Natuerlicher Vortrag: Satz fuer Satz synthetisiert, Pausen je nach Satzzeichen,
Absatz und Sprecherwechsel, leicht variierendes Tempo."""
import io, os, random, re, subprocess, sys, wave
import numpy as np
from piper import PiperVoice, SynthesisConfig

BASE = os.path.dirname(os.path.abspath(__file__))
MODEL = sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-0/voices/de_DE-thorsten-high.onnx"
ZIEL = 300.0
random.seed(7)
voice = PiperVoice.load(MODEL)
sr = voice.config.sample_rate

# Aussprache-Hilfen
ERSATZ = [("T. Jonas", "Te Jonas"), ("...", "…"), ("–", ",")]

def synth(text, tempo):
    cfg = SynthesisConfig(length_scale=tempo, noise_scale=0.72, noise_w_scale=0.9)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        voice.synthesize_wav(text, w, syn_config=cfg)
    buf.seek(0)
    with wave.open(buf) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
    # Stille am Anfang/Ende abschneiden, damit nur unsere Pausen zaehlen
    idx = np.where(np.abs(a) > 300)[0]
    if len(idx):
        a = a[max(0, idx[0] - int(0.03 * sr)): idx[-1] + int(0.08 * sr)]
    return a

def stille(s):
    return np.zeros(int(sr * s), dtype=np.int16)

def saetze(absatz):
    # trennt nach . ! ? … auch wenn ein schliessendes Anfuehrungszeichen folgt
    teile = re.split(r"(?<=[.!?…])(?:“)?\s+(?=[„A-ZÄÖÜ0-9])|(?<=[.!?…]“)\s+", absatz)
    out = []
    for t in teile:
        t = t.strip()
        if t:
            out.append(t)
    return out

def tempo_fuer(s):
    woerter = len(s.split())
    t = 1.10
    if s.startswith("„") or s.endswith("“"):
        t = 1.04                      # Dialog etwas lebendiger
    if woerter <= 5:
        t = 1.17                      # kurze Saetze bewusst langsamer
    return t + random.uniform(-0.025, 0.025)

def pause_nach(s):
    s = s.rstrip("“”\" ")
    if s.endswith("…"):
        return random.uniform(0.75, 0.95)
    if s.endswith("?") or s.endswith("!"):
        return random.uniform(0.55, 0.7)
    return random.uniform(0.42, 0.6)

raw = open(os.path.join(BASE, "..", "kapitel", "01.txt"), encoding="utf-8").read()
for a, b in ERSATZ:
    raw = raw.replace(a, b)
blocks = [b.strip() for b in re.split(r"\n\s*\n", raw) if b.strip()]
titel = blocks[0].lstrip("# ")
absaetze = [" ".join(b.split()) for b in blocks[1:] if not b.startswith("[[BILD")]

teile = [stille(0.6)]
for t, p in [("Die drei Fragezeichen Kids.", 0.7), ("Band zweihundert.", 0.6),
             ("Das Licht der Pelikanspitze.", 1.2), ("Ein inoffizielles Fanprojekt.", 2.0),
             ("Kapitel eins.", 0.9), (titel + ".", 2.0)]:
    teile += [synth(t, 1.15), stille(p)]
dauer = lambda: sum(len(x) for x in teile) / sr

vorher_dialog = False
for absatz in absaetze:
    dialog = absatz.startswith("„")
    ss = saetze(absatz)
    block = []
    for i, s in enumerate(ss):
        block.append(synth(s, tempo_fuer(s)))
        if i < len(ss) - 1:
            block.append(stille(pause_nach(s)))
    blen = sum(len(x) for x in block) / sr
    if dauer() + blen > ZIEL + 4:
        break
    # Absatzpause: laenger bei Sprecherwechsel und nach Erzaehlpassagen
    teile += block
    p = random.uniform(0.85, 1.1)
    if dialog and vorher_dialog:
        p = random.uniform(0.7, 0.9)
    if len(absatz.split()) > 60:
        p += 0.25
    teile.append(stille(p))
    vorher_dialog = dialog
    print(f"{dauer():6.1f}s  {absatz[:55]}")

pcm = np.concatenate(teile + [stille(1.5)])
tmp = os.path.join(BASE, "tmp.wav")
with wave.open(tmp, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())
mp3 = os.path.join(BASE, "Hoerbuch_Test_Kapitel1.mp3")
# leichte Waerme (Tiefen), dezenter Raumklang, Lautheit normalisieren
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-af",
                "highpass=f=60,equalizer=f=180:t=q:w=1:g=2,aecho=0.85:0.4:28|47:0.10|0.06,loudnorm=I=-16:TP=-1.5",
                "-ar", "44100", "-b:a", "192k", mp3], check=True)
os.remove(tmp)
print("fertig:", mp3)

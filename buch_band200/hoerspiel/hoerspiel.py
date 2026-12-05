"""Hörspiel-Produktion: Skript -> Stimmen + Geräusche + Musik -> MP3.
Aufruf: python3 hoerspiel.py 1 [2 ...]
"""
import os, sys, io, re, wave, subprocess, tempfile
import numpy as np, scipy.io.wavfile as wf
from scipy.signal import resample_poly
from piper import PiperVoice, SynthesisConfig

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, "..", "hoerbuch"))
from hoerbuch_komplett import vorbereiten  # Aussprache-Liste (englische Namen, Zahlen)

SR = 44100
V = "/tmp/claude-0/voices/de_DE-"
KLANG = os.path.join(HIER, "klang")
OUT = os.path.join(HIER, "fertig")

# Erzähler: Piper thorsten-high (wie im Hörbuch)
ERZAEHLER = ("thorsten-high", None, 1.08)
# Figuren: vorab erzeugte Speko-Aufnahmen in stimmen/NN/<zeile>.wav
# Rolle: (Speko-Stimme, Tonhöhe in Halbtönen, Tempo-Faktor, Lautstärke-Faktor)
FIGUREN = {
    "JUSTUS": ("Inworld Reinhard", 0, 1.0, 1.0),
    "PETER": ("Qwen Dylan", 0, 1.0, 1.0),
    "BOB": ("Qwen Ethan", 0, 1.0, 1.0),
    "TITUS": ("xAI Leo", -0.5, 1.0, 1.0),
    "MATHILDA": ("Gradium Nele", -1.5, 0.95, 1.0),  # etwas tiefer und ernster
}
STIMMEN = os.path.join(HIER, "stimmen")

# Ziel-Lautheit (RMS der aktiven Anteile); Sprache = 0.12
PEGEL_ATMO = 0.014
PEGEL_SFX = 0.05
PEGEL_MUSIK_SOLO = 0.07
PEGEL_MUSIK_BETT = 0.018


def rmsnorm(a, ziel):
    aktiv = np.abs(a) > (np.max(np.abs(a)) * 0.05 + 1e-9)
    r = np.sqrt(np.mean(a[aktiv] ** 2)) if np.any(aktiv) else 1.0
    a = a / r * ziel
    spitze = np.max(np.abs(a))
    return a / spitze * 0.7 if spitze > 0.7 else a

_stimmen = {}


def stimme(modell):
    if modell not in _stimmen:
        _stimmen[modell] = PiperVoice.load(V + modell + ".onnx")
    return _stimmen[modell]


def lade(pfad):
    sr, a = wf.read(pfad)
    a = a.astype(np.float32)
    if a.dtype != np.float32 or np.max(np.abs(a)) > 1.5:
        a = a / 32768.0
    if a.ndim > 1:
        a = a.mean(axis=1)
    if sr != SR:
        g = np.gcd(sr, SR)
        a = resample_poly(a, SR // g, sr // g).astype(np.float32)
    return a


def tonhoehe(a, halbtoene, tempo=1.0, formant="shifted"):
    if halbtoene == 0 and tempo == 1.0:
        return a
    with tempfile.TemporaryDirectory() as d:
        i, o = os.path.join(d, "i.wav"), os.path.join(d, "o.wav")
        wf.write(i, SR, a)
        r = 2 ** (halbtoene / 12)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", i, "-af",
                        f"rubberband=pitch={r}:tempo={tempo}:formant={formant}", o], check=True)
        return lade(o)


def pegel(a, vol=1.0):
    rms = np.sqrt(np.mean(a[np.abs(a) > 0.01] ** 2)) if np.any(np.abs(a) > 0.01) else 1
    return a / rms * 0.12 * vol


def figur(rolle, n, zeile):
    _, ht, tempo, vol = FIGUREN[rolle]
    a = lade(os.path.join(STIMMEN, f"{n:02d}", f"{zeile:03d}.wav"))
    # Stille am Anfang/Ende kürzen
    idx = np.nonzero(np.abs(a) > 0.01)[0]
    if len(idx):
        a = a[max(0, idx[0] - int(0.03 * SR)): idx[-1] + int(0.08 * SR)]
    a = tonhoehe(a, ht, tempo, "preserved")
    return pegel(fade(a, 0.01, 0.03), vol)


def sprich(text):
    modell, spk, ls = ERZAEHLER
    ht, vol = 0, 1.0
    v = stimme(modell)
    cfg = SynthesisConfig(speaker_id=spk, length_scale=ls, noise_scale=0.6, noise_w_scale=0.8)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        v.synthesize_wav(vorbereiten(text), w, syn_config=cfg)
    buf.seek(0)
    with wave.open(buf) as w:
        sr = w.getframerate()
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    g = np.gcd(sr, SR)
    a = resample_poly(a, SR // g, sr // g).astype(np.float32)
    return pegel(a, vol)


def fade(a, ein=0.05, aus=0.05):
    a = a.copy()
    n1, n2 = int(SR * ein), int(SR * aus)
    if n1:
        a[:n1] *= np.linspace(0, 1, n1)
    if n2:
        a[-n2:] *= np.linspace(1, 0, n2)
    return a


def loop(a, laenge, xf=1.5):
    """Atmo auf gewünschte Länge loopen (mit Überblendung)."""
    n = int(xf * SR)
    out = np.zeros(laenge, np.float32)
    pos = 0
    seg = a
    while pos < laenge:
        teil = seg[: max(0, min(len(seg), laenge - pos))]
        t = teil.copy()
        if pos > 0:
            k = min(n, len(t))
            t[:k] *= np.linspace(0, 1, k)
        k = min(n, len(t))
        t[-k:] *= np.linspace(1, 0, k)
        out[pos:pos + len(t)] += t
        pos += len(seg) - n
    return out


class Spur:
    def __init__(self):
        self.a = np.zeros(SR * 60, np.float32)

    def add(self, sig, start):
        s = int(start * SR)
        e = s + len(sig)
        if e > len(self.a):
            self.a = np.concatenate([self.a, np.zeros(e - len(self.a) + SR * 30, np.float32)])
        self.a[s:e] += sig


def produziere(n):
    zeilen = open(os.path.join(HIER, "skript", f"{n:02d}.txt"), encoding="utf-8").read().splitlines()
    sprache, effekte, musik, atmo = Spur(), Spur(), Spur(), Spur()
    t = 0.5
    atmo_aktiv = None  # (key, start)
    atmo_liste = []
    letzte_rolle = None
    nr = 0  # laufende Nummer der Figurenzeilen
    for z in zeilen:
        z = z.strip()
        if not z or z.startswith("#"):
            continue
        kopf, _, rest = z.partition(":")
        rest = rest.strip()
        if kopf == "MUSIK":
            m = lade(os.path.join(KLANG, f"musik_{rest}.wav"))
            if rest in ("titel", "ende", "uebergang"):
                m = fade(m, 0.02, 1.5 if rest != "uebergang" else 0.8)
                musik.add(rmsnorm(m, PEGEL_MUSIK_SOLO), t)
                # Sprache setzt kurz vor Ende ein
                t += len(m) / SR - (2.0 if rest == "titel" else 0.6)
            else:
                m = fade(m, 1.0, 3.0)
                musik.add(rmsnorm(m, PEGEL_MUSIK_BETT), t)
                t += 0.8
            letzte_rolle = None
        elif kopf == "ATMO":
            if atmo_aktiv:
                atmo_liste.append((atmo_aktiv[0], atmo_aktiv[1], t))
            atmo_aktiv = None if rest == "aus" else (rest, max(0, t - 0.5))
        elif kopf == "SFX":
            s = lade(os.path.join(KLANG, f"{rest}.wav"))
            s = fade(s, 0.01, 0.3)
            effekte.add(rmsnorm(s, PEGEL_SFX), t)
            d = len(s) / SR
            t += min(d * 0.7, 3.0) if d > 2.5 else d * 0.8
            letzte_rolle = None
        elif kopf == "PAUSE":
            t += float(rest)
        elif kopf == "ERZÄHLER" or kopf in FIGUREN:
            if kopf == "ERZÄHLER":
                a = sprich(rest)
            else:
                nr += 1
                a = figur(kopf, n, nr)
            if letzte_rolle is not None:
                t += 0.3 if letzte_rolle != kopf else 0.15
            sprache.add(a, t)
            t += len(a) / SR
            letzte_rolle = kopf
        else:
            raise ValueError(f"Unbekannte Zeile: {z}")
    if atmo_aktiv:
        atmo_liste.append((atmo_aktiv[0], atmo_aktiv[1], t + 1))
    for key, s, e in atmo_liste:
        a = lade(os.path.join(KLANG, f"{key}.wav"))
        lang = int((e - s + 1.5) * SR)
        a = fade(loop(rmsnorm(a, PEGEL_ATMO), lang), 1.5, 2.0)
        atmo.add(a, s)
    ende = int((t + 1.0) * SR)
    L = max(len(x.a) for x in (sprache, effekte, musik, atmo))
    for x in (sprache, effekte, musik, atmo):
        x.a = np.pad(x.a, (0, L - len(x.a)))
    ende = max(ende, int(np.max(np.nonzero(np.abs(musik.a) + np.abs(effekte.a) > 1e-4)[0], initial=0)) + SR)
    # Stereo: Sprache mittig, Atmo/Effekte leicht breiter (kleine Verzögerung rechts)
    d = int(0.012 * SR)
    breit = atmo.a + effekte.a * 0.5
    links = sprache.a + musik.a + breit + effekte.a * 0.5
    rechts = sprache.a + musik.a + np.concatenate([np.zeros(d, np.float32), breit[:-d]]) + effekte.a * 0.5
    st = np.stack([links[:ende], rechts[:ende]], axis=1)
    st = st / max(1.0, np.max(np.abs(st)) / 0.95)
    os.makedirs(OUT, exist_ok=True)
    tmp = os.path.join(OUT, f"_tmp{n:02d}.wav")
    wf.write(tmp, SR, (st * 32767).astype(np.int16))
    mp3 = os.path.join(OUT, f"Hoerspiel_Kapitel_{n:02d}.mp3")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-af", "loudnorm=I=-16:TP=-1.5",
                    "-ar", "44100", "-b:a", "192k", mp3], check=True)
    os.remove(tmp)
    print("fertig", mp3, round(ende / SR / 60, 1), "min", flush=True)


if __name__ == "__main__":
    for a in sys.argv[1:]:
        produziere(int(a))

"""QA: Transkribiert die fertigen MP3s mit Whisper und vergleicht sie mit dem Text.
Gibt abweichende Stellen aus (Kandidaten für Aussprachefehler).
Aufruf: python3 qa_vergleich.py [kapitelnummern ...]
"""
import os, re, sys, difflib, subprocess, json
import numpy as np
from faster_whisper import WhisperModel
from num2words import num2words
import hoerbuch_komplett as h

def load(p):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", p, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768

def norm(t):
    t = t.lower()
    t = re.sub(r"\d+", lambda m: num2words(int(m.group()), lang="de"), t)
    t = re.sub(r"[^a-zäöüßáé ]+", " ", t)
    return t.split()

def main():
    m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
    os.makedirs(os.path.join(h.OUT, "..", "qa"), exist_ok=True)
    for n in [int(a) for a in sys.argv[1:]] or range(1, 16):
        titel, abs_ = h.kapitel_lesen(n)
        ref = " ".join([f"Kapitel {n}. {titel}."] + abs_)
        for a, b in h.ZAHLEN_FEST:
            ref = ref.replace(a, b)
        seg, _ = m.transcribe(load(os.path.join(h.OUT, f"{n:02d}_Kapitel_{n:02d}.mp3")), language="de", beam_size=5)
        hyp = " ".join(s.text.strip() for s in seg)
        open(os.path.join(h.OUT, "..", "qa", f"{n:02d}_transkript.txt"), "w").write(hyp)
        r, hy = norm(ref), norm(hyp)
        sm = difflib.SequenceMatcher(a=r, b=hy, autojunk=False)
        out = []
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op != "equal":
                out.append(f"{' '.join(r[max(0,i1-3):i1])} [{' '.join(r[i1:i2])} -> {' '.join(hy[j1:j2])}] {' '.join(r[i2:i2+3])}")
        open(os.path.join(h.OUT, "..", "qa", f"{n:02d}_abweichungen.txt"), "w").write("\n".join(out))
        print(f"Kapitel {n}: Übereinstimmung {sm.ratio():.3f}, {len(out)} Abweichungen", flush=True)

if __name__ == "__main__":
    main()

"""Zerlegt eine Speko-Stapelaufnahme (mehrere Figurenzeilen) anhand von Whisper-Wortzeiten in Einzelzeilen.
Aufruf: python3 zerlegen.py <stapel.json> <aufnahme.wav> [...]
stapel.json: {"kapitel": n, "rolle": "BOB", "nummern": [..], "texte": [..]}
Schreibt stimmen/NN/<nummer>.wav und gibt pro Zeile die Übereinstimmung aus.
"""
import os, re, sys, json, difflib, subprocess
import numpy as np, scipy.io.wavfile as wf
from faster_whisper import WhisperModel

HIER = os.path.dirname(os.path.abspath(__file__))
_m = None


def modell():
    global _m
    if _m is None:
        _m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
    return _m


def lade(p, sr=24000):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", p, "-f", "s16le", "-ac", "1", "-ar", str(sr), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


ERSATZ = {"mr": "mister", "mrs": "missis", "ms": "miss"}


def norm(w):
    w = re.sub(r"[^a-zäöüß0-9]", "", w.lower())
    return ERSATZ.get(w, w)


def zerlegen(stapel, wav):
    sr = 24000
    a = lade(wav, sr)
    a16 = lade(wav, 16000)
    seg, _ = modell().transcribe(a16, language="de", beam_size=5, word_timestamps=True,
                                 condition_on_previous_text=False, vad_filter=False)
    worte = [(w.start, w.end, norm(w.word)) for s in seg for w in s.words if norm(w.word)]
    ref, zei = [], []
    for i, t in enumerate(stapel["texte"]):
        for w in t.split():
            if norm(w):
                ref.append(norm(w)); zei.append(i)
    hyp = [w[2] for w in worte]
    sm = difflib.SequenceMatcher(a=ref, b=hyp, autojunk=False)
    zuord = {}  # ref-index -> hyp-index
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            zuord[blk.a + k] = blk.b + k
    n = len(stapel["texte"])
    # Für jede Zeile erstes und letztes zugeordnetes Wort
    grenzen = []
    for i in range(n):
        idx = [zuord[j] for j in range(len(ref)) if zei[j] == i and j in zuord]
        grenzen.append((min(idx), max(idx)) if idx else None)
    # Fehlende Zeilen interpolieren ist unsicher -> abbrechen
    if any(g is None for g in grenzen):
        fehl = [stapel["nummern"][i] for i, g in enumerate(grenzen) if g is None]
        print("FEHLT", fehl, flush=True)
    # Schnittpunkte: leisester Punkt zwischen Ende Zeile i und Anfang Zeile i+1
    fen = int(0.01 * sr)
    env = np.sqrt(np.convolve(a ** 2, np.ones(fen) / fen, mode="same"))
    schnitte = [0]
    for i in range(n - 1):
        g1, g2 = grenzen[i], grenzen[i + 1]
        if g1 is None or g2 is None:
            schnitte.append(None); continue
        e = int(worte[g1[1]][1] * sr)
        s = int(worte[g2[0]][0] * sr)
        if s <= e:
            s, e = max(s, e) + 1, min(s, e)
        teil = env[e:s]
        schnitte.append(e + int(np.argmin(teil)) if len(teil) else e)
    schnitte.append(len(a))
    kap = stapel["kapitel"] if isinstance(stapel["kapitel"], list) else [stapel["kapitel"]] * n
    ergebnis = []
    for i in range(n):
        if schnitte[i] is None or schnitte[i + 1] is None:
            ergebnis.append((f"{kap[i]:02d}/{stapel['nummern'][i]:03d}", 0.0)); continue
        stueck = a[schnitte[i]:schnitte[i + 1]]
        # Qualität: Wörter dieser Zeile, die gefunden wurden
        r_i = [j for j in range(len(ref)) if zei[j] == i]
        gef = sum(1 for j in r_i if j in zuord) / max(1, len(r_i))
        out = os.path.join(HIER, "stimmen", f"{kap[i]:02d}")
        os.makedirs(out, exist_ok=True)
        wf.write(os.path.join(out, f"{stapel['nummern'][i]:03d}.wav"), sr, (stueck * 32767).astype(np.int16))
        ergebnis.append((f"{kap[i]:02d}/{stapel['nummern'][i]:03d}", round(gef, 2)))
    return ergebnis


if __name__ == "__main__":
    args = sys.argv[1:]
    for j, w in zip(args[0::2], args[1::2]):
        st = json.load(open(j))
        for nr, q in zerlegen(st, w):
            print(os.path.basename(j), nr, q, flush=True)

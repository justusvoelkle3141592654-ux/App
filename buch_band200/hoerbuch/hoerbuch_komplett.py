"""Komplettes Hörbuch, Stimme exakt wie Piper-Probe 1 (de_DE-thorsten-high).

Einstellungen wie in stimmproben_piper.py: length_scale 1.08, noise 0.6, noise_w 0.8,
absatzweise Synthese, 1,2 s Pause nach dem Titel, 0,7 s zwischen Absätzen,
loudnorm I=-16 / TP=-1.5, 44,1 kHz, 192 kbit/s MP3. Keine Effekte.

Englische Namen/Wörter werden über eine Lautschrift-Liste ([[ ... ]]) englisch gesprochen.
Aufruf: python3 hoerbuch_komplett.py [kapitelnummern ...]   (ohne Argument: alles)
"""
import io, os, re, sys, wave, subprocess
from num2words import num2words
from piper import PiperVoice, SynthesisConfig

HIER = os.path.dirname(os.path.abspath(__file__))
KAP = os.path.join(HIER, "..", "kapitel")
OUT = os.path.join(HIER, "komplett")
VOICE = "/tmp/claude-0/voices/de_DE-thorsten-high.onnx"

# ---------------------------------------------------------------- Aussprache
# Mehrwortausdrücke zuerst (Reihenfolge = Priorität)
LAUTE = [
    ("Pelican Point Resort", "pˈɛlɪkən pˈɔʏnt rɪzˈɔːɾt"),
    ("Malone Development Group", "məlˈoːn dɪvˈɛləpmənt ɡrˈuːp"),
    ("Development Group", "dɪvˈɛləpmənt ɡrˈuːp"),
    ("Rocky Beach", "rˈɔkiː bˈiːtʃ"),
    ("Los Angeles", "lɔs ˈɛndʒələs"),
    ("Santa Monica", "sˈɛntə mˈɔnɪkə"),
    ("San Francisco", "sˈɛn frɛnsˈɪskoː"),
    ("Port Hueneme", "pˈɔɾt vaɪnˈiːmiː"),
    ("Columbia Star", "kolˈambiːa stˈaːɾ"),
    ("Black Marlin", "blˈɛk mˈaːɾlɪn"),
    ("Sky-Bar", "skˈaɪbaːɾ"),
    ("Pick-up", "pˈɪkap"),
    ("T-Shirt", "tˈiːʃœɾt"),
    ("Hotelprojekts", "hotˈɛlproːjˌɛkts"),
    ("Hotelprojekt", "hotˈɛlproːjˌɛkt"),
    ("Hotelplan", "hotˈɛlplaːn"),
    ("Hotels", "hotˈɛls"),
    ("Hotel", "hotˈɛl"),
    ("Plastikclip", "plˈastɪkklɪp"),
    ("Mrs.", "mˈɪsɪs"),
    ("Mr.", "mˈɪstɜ"),
    # Einzelwörter (optional mit Genitiv-s oder Apostroph)
    ("Shaw", "ʃˈoː"),
    ("Andrews", "ˈɛndruːs"),
    ("Price", "prˈaɪs"),
    ("Reynolds", "rˈɛnəlts"),
    ("Dorsey", "dˈɔɾsiː"),
    ("Malone", "məlˈoːn"),
    ("Hollister", "hˈɔlɪstɜ"),
    ("Leonard", "lˈɛnɜt"),
    ("Lawson", "lˈɔːsən"),
    ("Henderson", "hˈɛndɜsən"),
    ("Victor", "vˈɪktɜ"),
    ("Ezra", "ˈɛsra"),
    ("Bob", "bˈɔp"),
    ("Sandoval", "sandovˈal"),
    ("Ortega", "ɔrtˈeːɡa"),
    ("Guanajuato", "ɡvanaxvˈaːto"),
    ("Mazatlán", "masatlˈan"),
    ("Rocky", "rˈɔkiː"),
    ("Beach", "bˈiːtʃ"),
    ("Pelican", "pˈɛlɪkən"),
    ("Point", "pˈɔʏnt"),
    ("Resort", "rɪzˈɔːɾt"),
    ("Bakersfield", "bˈeːkɜsfiːlt"),
    ("Chicago", "ʃɪkˈaːɡoː"),
    ("Westwood", "vˈɛstvʊt"),
    ("Gazette", "ɡəzˈɛt"),
    ("Officer", "ˈɔfɪsɜ"),
    ("Okay", "oːkˈeː"),
    ("okay", "oːkˈeː"),
    ("Wow", "vˈaʊ"),
    ("Laptop", "lˈɛptɔp"),
    ("Display", "dɪsplˈeː"),
    ("Fresnel", "freːnˈɛl"),
    ("Clip", "klˈɪp"),
    ("Dollar", "dˈɔlaɾ"),
]

ZAHLEN_FEST = [
    ("T. Jonas", "Te Jonas"),
    ("14. März", "vierzehnter März"),
    ("15. März", "fünfzehnter März"),
    ("vom 17. auf den 18. Oktober", "vom siebzehnten auf den achtzehnten Oktober"),
    ("2. Stock", "zweiter Stock"),
    ("18:40 Uhr", "achtzehn Uhr vierzig"),
    ("6:20 Uhr", "sechs Uhr zwanzig"),
    ("23:38", "dreiundzwanzig Uhr achtunddreißig"),
    ("23:41", "dreiundzwanzig Uhr einundvierzig"),
    ("0,4", "null Komma vier"),
    ("6 V", "sechs Volt"),
    ("4RK", "vier R K"),
    ("S-A-M-S-T-A-G", "S, A, M, S, T, A, G"),
]


def vorbereiten(t):
    for a, b in ZAHLEN_FEST:
        t = t.replace(a, b)
    # Jahreszahlen
    t = re.sub(r"\b(1[6-9]\d\d|20\d\d)\b", lambda m: num2words(int(m.group(1)), lang="de", to="year"), t)
    # übrige Zahlen
    t = re.sub(r"\b\d+\b", lambda m: num2words(int(m.group(0)), lang="de"), t)
    # GROSSSCHRIFT-Wörter (ab 3 Buchstaben) normal schreiben, damit nicht buchstabiert wird
    t = re.sub(r"\b[A-ZÄÖÜÁ]{3,}\b", lambda m: m.group(0).capitalize(), t)
    t = t.replace("Mazatlán", "Mazatlán")
    # Lautschrift einsetzen
    for wort, ipa in LAUTE:
        if " " in wort or "." in wort or "-" in wort:
            t = re.sub(r"(?<![\wÄÖÜäöü])" + re.escape(wort) + r"(?![\wÄÖÜäöü])", f" [[ {ipa} ]] ", t)
        else:
            def rep(m, ipa=ipa):
                suf = m.group(1) or ""
                return f" [[ {ipa}{'s' if suf == 's' else ''} ]] "
            t = re.sub(r"(?<![\wÄÖÜäöü])" + re.escape(wort) + r"(s|'|’)?(?![\wÄÖÜäöü])", rep, t)
    t = re.sub(r"[ \t]+", " ", t).strip()
    return t


def kapitel_lesen(n):
    roh = open(os.path.join(KAP, f"{n:02d}.txt"), encoding="utf-8").read()
    zeilen = roh.split("\n")
    titel = zeilen[0].lstrip("#").strip()
    absaetze = []
    for block in re.split(r"\n\s*\n", "\n".join(zeilen[1:])):
        block = "\n".join(z for z in block.split("\n") if not z.strip().startswith("[[BILD"))
        block = " ".join(block.split())
        if block:
            absaetze.append(block)
    return titel, absaetze


voice = None
SR = None
CFG = SynthesisConfig(speaker_id=None, length_scale=1.08, noise_scale=0.6, noise_w_scale=0.8)


def synth(text):
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        voice.synthesize_wav(text, w, syn_config=CFG)
    buf.seek(0)
    with wave.open(buf) as w:
        return w.readframes(w.getnframes())


def track(texte, name):
    """texte[0] = Titel (1,2 s Pause), danach Absätze (0,7 s)."""
    pcm = b""
    for i, t in enumerate(texte):
        pcm += synth(vorbereiten(t))
        pcm += b"\x00\x00" * int(SR * (1.2 if i == 0 else 0.7))
    wav = os.path.join(OUT, name + ".wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm)
    mp3 = os.path.join(OUT, name + ".mp3")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-af", "loudnorm=I=-16:TP=-1.5",
                    "-ar", "44100", "-b:a", "192k", mp3], check=True)
    os.remove(wav)
    print("fertig", name, flush=True)


def main():
    global voice, SR
    os.makedirs(OUT, exist_ok=True)
    voice = PiperVoice.load(VOICE)
    SR = voice.config.sample_rate
    wahl = [int(a) for a in sys.argv[1:]] or list(range(0, 16))
    for n in wahl:
        if n == 0:
            track(["Die drei Fragezeichen Kids. Band zweihundert.",
                   "Das Licht der Pelikanspitze.",
                   "Ein inoffizielles Fanprojekt."], "00_Titel")
            continue
        titel, absaetze = kapitel_lesen(n)
        kopf = f"Kapitel {num2words(n, lang='de')}. {titel}."
        track([kopf] + absaetze, f"{n:02d}_Kapitel_{n:02d}")


if __name__ == "__main__":
    main()

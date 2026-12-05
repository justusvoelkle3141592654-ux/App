"""Wandelt ein Buchkapitel in ein Hörspiel-Skript um (Entwurf).
Wörtliche Rede -> Figurenzeilen, Rest -> ERZÄHLER. Sprecherangaben wie "sagte Peter" fallen weg.
Unsichere Sprecherzuordnungen werden mit "#?" markiert und von Hand geprüft.
Aufruf: python3 umwandeln.py 2 3 ...   (schreibt skript/NN_entwurf.txt)
"""
import os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__))
KAP = os.path.join(HIER, "..", "kapitel")

# Name im Text -> Rolle (längere Namen zuerst)
NAMEN = [
    ("Kommissar Reynolds", "REYNOLDS"), ("Officer Brenner", "BRENNER"), ("Onkel Titus", "TITUS"),
    ("Tante Mathilda", "MATHILDA"), ("Hank Dorsey", "DORSEY"), ("Mr. Dorsey", "DORSEY"), ("Mr. Price", "PRICE"),
    ("Mr. Malone", "MALONE"), ("Victor Malone", "MALONE"), ("Mr. Sandoval", "SANDOVAL"), ("Mrs. Ortega", "ORTEGA"),
    ("Mrs. Lawson", "LAWSON"), ("Mrs. Henderson", "HENDERSON"), ("Miss Hollister", "NICHTE"),
    ("Justus Jonas", "JUSTUS"), ("Peter Shaw", "PETER"), ("Bob Andrews", "BOB"), ("Mr. Jonas", "TITUS"),
    ("der Kommissar", "REYNOLDS"), ("Justus", "JUSTUS"), ("Peter", "PETER"), ("Bob", "BOB"), ("Titus", "TITUS"),
    ("Mathilda", "MATHILDA"), ("Price", "PRICE"), ("Gloria", "GLORIA"), ("Dorsey", "DORSEY"), ("Hank", "DORSEY"),
    ("Reynolds", "REYNOLDS"), ("Sandoval", "SANDOVAL"), ("Malone", "MALONE"), ("Brenner", "BRENNER"),
    ("Leonard", "LEONARD"), ("die Nichte", "NICHTE"),
]
WEIBLICH = {"MATHILDA", "GLORIA", "ORTEGA", "LAWSON", "HENDERSON", "NICHTE"}
NAME_RE = "|".join(re.escape(n) for n, _ in NAMEN)
ROLLE = dict(NAMEN)

VERBEN = ("sagte|meinte|rief|fragte|flüsterte|murmelte|antwortete|erklärte|knurrte|stöhnte|seufzte|brummte|"
          "lachte|schrie|zischte|wiederholte|unterbrach|keuchte|schnaubte|protestierte|erwiderte|ergänzte|"
          "bemerkte|überlegte|versprach|befahl|bat|staunte|jammerte|verkündete|stammelte|beharrte|widersprach|"
          "drängte|gestand|brüllte|japste|hauchte|grummelte|kicherte|sagt|fragt|las|rief|mahnte|warnte|"
          "fluchte|log|schimpfte|stellte fest|fuhr fort|gab zu|fügte hinzu|setzte hinzu|platzte heraus|"
          "begann|schloss|wandte ein|räumte ein|bestätigte|entgegnete|zählte|meldete|freute sich|staunte|"
          "stellte|bot|gab|fügte|setzte|fuhr|wandte|räumte|platzte|warf|schlug|rief|sprach|flehte|ächzte|"
          "grinste|nickte|lächelte|strahlte|murrte|maulte|knurrte|quiekte|wisperte|tuschelte|sinnierte|"
          "folgerte|schätzte|vermutete|zitierte|buchstabierte|übersetzte|korrigierte|beruhigte|tröstete|lobte")
VERB_RE = rf"(?:{VERBEN})"
ATTRIB = re.compile(rf"^[\s,–-]*[a-zäöüß]+(?:\s+(?:ihn|ihm|ihr|uns|euch|mich|sie|es|noch|nur|dann|jetzt|leise|laut))*\s+"
                    rf"(?P<wer>{NAME_RE}|er|sie|der Mann|die Frau|der Fischer|der Junge)\b(?P<rest>[^.!?]*)(?P<end>[.!?]|$)")


def rolle_von(name, letzte, vorletzte):
    if name in ("er", "sie"):
        return None
    return ROLLE.get(name)


def subjekt(text):
    """Erster Figurenname am Satzanfang eines Erzähltexts."""
    m = re.search(rf"(?:^|[.!?]\s+)({NAME_RE})\b", text.strip())
    return ROLLE[m.group(1)] if m else None


def satz_mit_name(rest_satz, rolle_name):
    return rest_satz


def bearbeite_absatz(absatz, zustand):
    """Gibt Liste von (rolle, text, sicher) zurück."""
    teile = re.split(r"(„[^“]*“)", absatz)
    zeilen = []
    zitate = [i for i, t in enumerate(teile) if t.startswith("„")]
    if not zitate:
        return [("ERZÄHLER", absatz.strip(), True)]
    # Sprecher bestimmen: Zuschreibung nach dem Zitat, sonst Subjekt im Absatz
    sprecher = {}
    for i in zitate:
        nach = teile[i + 1] if i + 1 < len(teile) else ""
        vor = teile[i - 1] if i > 0 else ""
        m = ATTRIB.match(nach)
        r = None
        if m and m.group("wer") in ROLLE:
            r = ROLLE[m.group("wer")]
        elif m:
            r = zustand.get("subjekt_absatz")
        if r is None:
            m2 = re.search(rf"({NAME_RE})\s+{VERB_RE}[^.!?„]*:?\s*$", vor)
            if m2:
                r = ROLLE[m2.group(1)]
        sprecher[i] = r
    # Subjekt im Erzähltext dieses Absatzes
    erz = " ".join(t for i, t in enumerate(teile) if i not in zitate)
    sub = subjekt(erz)
    bekannt = [r for r in sprecher.values() if r]
    for i in zitate:
        if sprecher[i] is None:
            sprecher[i] = bekannt[0] if bekannt else sub
    sicher = all(sprecher[i] for i in zitate) and (bekannt or sub)
    if not any(sprecher.values()):
        # Abwechseln: der vorletzte Sprecher antwortet
        r = zustand.get("vorletzte") or "???"
        for i in zitate:
            sprecher[i] = r
        sicher = False
    # Zeilen bauen
    for i, t in enumerate(teile):
        t2 = t.strip()
        if not t2:
            continue
        if i in zitate:
            text = t2.strip("„“").strip()
            text = re.sub(r",$", ".", text)
            if text and text[-1] not in ".!?…":
                text += "."
            rolle = sprecher[i]
            if zeilen and zeilen[-1][0] == rolle:
                vor = zeilen[-1][1]
                if text[:1].islower() and vor.endswith("."):
                    vor = vor[:-1] + ","
                zeilen[-1] = (rolle, vor + " " + text, zeilen[-1][2])
            else:
                zeilen.append((rolle, text, bool(sicher)))
        else:
            # Sprecherangabe entfernen
            vorher_zitat = i > 0 and (i - 1) in zitate
            if vorher_zitat:
                m = ATTRIB.match(t2)
                if m:
                    wer = sprecher[i - 1]
                    rest = m.group("rest").strip()
                    t2 = t2[m.end():].strip()
                    if rest.startswith("und "):
                        name = name_fuer(wer)
                        satz = name + " " + rest[4:].strip() + "."
                        t2 = (satz + " " + t2).strip()
                    elif rest and not rest.startswith(","):
                        pass  # Adverb ("leise") – entfällt
                    elif rest.startswith(","):
                        nebensatz = rest[1:].strip()
                        if nebensatz and not re.match(r"(und|als|während|ohne|wobei|obwohl|weil)\b", nebensatz):
                            pass
                        elif nebensatz:
                            t2 = (name_fuer(wer) + " sprach, " + nebensatz + ". " + t2).strip()
                    # "Er ..." am Anfang durch Namen ersetzen
                    t2 = re.sub(r"^(Er|Sie)\b", lambda _: name_fuer(wer), t2)
            t2 = t2.strip(" ,–-")
            t2 = re.sub(r":$", ".", t2)
            if t2 and t2[0].islower():
                # Rest einer Sprecherangabe ohne erkennbaren Namen
                if len(t2.split()) <= 6:
                    continue
                t2 = t2[0].upper() + t2[1:] + "   #!"
            if re.search(r"[\wäöüß]", t2):
                if t2[-1] not in ".!?…":
                    t2 += "."
                if zeilen and zeilen[-1][0] == "ERZÄHLER":
                    zeilen[-1] = ("ERZÄHLER", zeilen[-1][1] + " " + t2, True)
                else:
                    zeilen.append(("ERZÄHLER", t2, True))
    figuren = [z[0] for z in zeilen if z[0] != "ERZÄHLER"]
    if figuren:
        if figuren[-1] != zustand.get("letzte"):
            zustand["vorletzte"] = zustand.get("letzte")
            zustand["letzte"] = figuren[-1]
    return zeilen


NAME_TEXT = {"JUSTUS": "Justus", "PETER": "Peter", "BOB": "Bob", "TITUS": "Onkel Titus", "MATHILDA": "Tante Mathilda",
             "PRICE": "Mr. Price", "GLORIA": "Gloria", "DORSEY": "Hank Dorsey", "REYNOLDS": "Kommissar Reynolds",
             "SANDOVAL": "Sandoval", "MALONE": "Malone", "ORTEGA": "Mrs. Ortega", "BRENNER": "Officer Brenner",
             "LAWSON": "Mrs. Lawson", "HENDERSON": "Mrs. Henderson", "NICHTE": "Miss Hollister", "LEONARD": "Leonard"}


def name_fuer(rolle):
    return NAME_TEXT.get(rolle, "Er")


def umwandeln(n):
    roh = open(os.path.join(KAP, f"{n:02d}.txt"), encoding="utf-8").read().split("\n")
    titel = roh[0].lstrip("#").strip()
    absaetze = []
    for block in re.split(r"\n\s*\n", "\n".join(roh[1:])):
        block = "\n".join(z for z in block.split("\n") if not z.strip().startswith("[[BILD"))
        block = " ".join(block.split())
        if block:
            absaetze.append(block)
    zustand = {}
    out = []
    for a in absaetze:
        if re.fullmatch(r"[\*\s·•–-]+", a):
            out.append(("SZENE", "", True))
            continue
        out += bearbeite_absatz(a, zustand)
    return titel, out


if __name__ == "__main__":
    for a in sys.argv[1:]:
        n = int(a)
        titel, zeilen = umwandeln(n)
        with open(os.path.join(HIER, "skript", f"{n:02d}_entwurf.txt"), "w", encoding="utf-8") as f:
            f.write(f"# {titel}\n")
            for r, t, s in zeilen:
                if r == "SZENE":
                    f.write("SZENE\n")
                else:
                    f.write(f"{r}: {t}{'' if s else '   #?'}\n")
        unsicher = sum(1 for r, t, s in zeilen if not s)
        fig = sum(1 for r, t, s in zeilen if r not in ("ERZÄHLER", "SZENE"))
        print(n, titel, "Figurenzeilen", fig, "unsicher", unsicher)

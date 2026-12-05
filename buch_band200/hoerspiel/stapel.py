"""Figurenzeilen der Skripte in Stapel pro Rolle zusammenfassen (für Speko) und Text sprechbar machen."""
import os, re, sys, json
from num2words import num2words
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hoerbuch"))
from hoerbuch_komplett import ZAHLEN_FEST

HIER = os.path.dirname(os.path.abspath(__file__))
FIGUREN = ("JUSTUS", "PETER", "BOB", "TITUS", "MATHILDA", "PRICE", "GLORIA", "DORSEY", "REYNOLDS", "SANDOVAL",
           "MALONE", "ORTEGA", "BRENNER", "LAWSON", "SEKRETAERIN", "RADIO")


def sprechbar(t):
    for a, b in ZAHLEN_FEST:
        t = t.replace(a, b)
    t = t.replace("Mrs.", "Missis").replace("Mr.", "Mister").replace("‚", "").replace("‘", "")
    t = re.sub(r"\b(\d{1,2}):(\d\d)\b", lambda m: f"{num2words(int(m.group(1)), lang='de')} Uhr {num2words(int(m.group(2)), lang='de')}", t)
    t = re.sub(r"\b(1[6-9]\d\d|20\d\d)\b", lambda m: num2words(int(m.group(1)), lang="de", to="year"), t)
    MON = "Januar|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember"
    t = re.sub(rf"\b(am|vom|zum|dem|den|bis zum)? ?\b(\d+)\.(?= (?:{MON})\b)",
               lambda m: (m.group(1) + " " if m.group(1) else "") + num2words(int(m.group(2)), lang="de", to="ordinal")
               + ("n" if m.group(1) else "r"), t)
    t = re.sub(r"\b\d+\b", lambda m: re.sub(r"^einhundert", "hundert", num2words(int(m.group(0)), lang="de")), t)
    t = re.sub(r"\b[A-ZÄÖÜ]{3,}\b", lambda m: m.group(0).capitalize(), t)
    t = t.replace(" ...", "…").replace("...", "…").strip()
    return t[:1].upper() + t[1:]


def zeilen(n):
    """Figurenzeilen eines Kapitels in Skriptreihenfolge: [(nr, rolle, text)]"""
    out = []
    for z in open(os.path.join(HIER, "skript", f"{n:02d}.txt"), encoding="utf-8"):
        k, _, t = z.strip().partition(":")
        if k in FIGUREN:
            out.append((len(out) + 1, k, sprechbar(t.strip())))
    return out


if __name__ == "__main__":
    n = int(sys.argv[1])
    for nr, r, t in zeilen(n):
        print(nr, r, t)

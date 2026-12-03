"""Fuegt neue Absaetze hinter einen eindeutig bestimmten Absatz eines Kapitels ein.
Aufruf: python3 einfuegen.py NN datei.txt
datei.txt: Bloecke getrennt durch Zeilen '=== <Ankertext>'; danach folgen die neuen Absaetze."""
import re
import sys

nr, src = sys.argv[1], sys.argv[2]
path = f"kapitel/{int(nr):02d}.txt"
paras = re.split(r"\n\s*\n", open(path, encoding="utf-8").read().strip())
spec = open(src, encoding="utf-8").read()
parts = re.split(r"^=== (.*)$", spec, flags=re.M)[1:]
for anchor, text in zip(parts[0::2], parts[1::2]):
    anchor = anchor.strip()
    hits = [i for i, p in enumerate(paras) if anchor in p]
    if len(hits) != 1:
        sys.exit(f"Anker {anchor!r}: {len(hits)} Treffer")
    neu = [p.strip() for p in re.split(r"\n\s*\n", text.strip()) if p.strip()]
    paras[hits[0] + 1:hits[0] + 1] = neu
open(path, "w", encoding="utf-8").write("\n\n".join(paras) + "\n")
print(path, "ok")

"""Plant Stapelaufrufe: alle Figurenzeilen gleicher Stimme (Kapitel 2-15) in Pakete bis MAX Zeichen."""
import os, json, sys
import stapel
STIMME = {"JUSTUS": "reinhard", "PETER": "dylan", "BOB": "ethan", "TITUS": "leo", "DORSEY": "leo",
          "MATHILDA": "nele", "PRICE": "henrik", "SANDOVAL": "henrik", "BRENNER": "henrik",
          "REYNOLDS": "max", "MALONE": "max", "GLORIA": "alina", "SEKRETAERIN": "alina", "RADIO": "alina",
          "ORTEGA": "annika", "LAWSON": "annika"}
MAX = int(sys.argv[1]) if len(sys.argv) > 1 else 1900
OUT = "/tmp/claude-0/hs/stapel"
os.makedirs(OUT, exist_ok=True)
pakete = {}
for k in range(2, 16):
    for nr, r, t in stapel.zeilen(k):
        if k == 2 and r == "BOB":
            continue  # schon erledigt
        pakete.setdefault(STIMME[r], []).append((k, nr, r, t))
for st, z in pakete.items():
    teil, laenge, i = [], 0, 0
    def raus():
        global i
        json.dump({"kapitel": [a[0] for a in teil], "nummern": [a[1] for a in teil], "rollen": [a[2] for a in teil],
                   "texte": [a[3] for a in teil]}, open(f"{OUT}/{st}_{i:02d}.json", "w"), ensure_ascii=False)
        open(f"{OUT}/{st}_{i:02d}.txt", "w").write("\n\n".join(a[3] for a in teil))
        i += 1
    for a in z:
        if teil and laenge + len(a[3]) > MAX:
            raus(); teil, laenge = [], 0
        teil.append(a); laenge += len(a[3]) + 2
    raus()
    print(st, i)

"""Baut aus skript/NN_entwurf.txt + korrekturen.py das fertige Hörspiel-Skript skript/NN.txt
mit Musik, Atmosphäre und Geräuschen (Stichwort-Regeln).
Aufruf: python3 bauen.py 2 3 ...
"""
import os, re, sys
from num2words import num2words
import korrekturen as K

HIER = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(HIER, "skript")

# Geräusche nach Stichwort im Erzähltext (erstes Muster gewinnt, höchstens eins pro Zeile)
SFX_REGELN = [
    (r"\b(läutete|läuten|zog .*Seil|Glocke .*(erklang|schwang)|Ton erklang|Bong)", "glocke"),
    (r"\bklingelte\b(?!.*Telefon)", "tuer_klingel"),
    (r"\bTelefon\b.*\b(klingelte|läutete)|\brief .* an\b|\bangerufen\b", "telefon"),
    (r"\bklopfte\b|\bhämmerte .*Tür", "klopfen_holz"),
    (r"\bDonner\b", "donner_nah"),
    (r"\b(Hund|bellte)\b", "hund"),
    (r"\bMöwe", "moewen_sfx"),
    (r"\b(Schlauchboot|Außenbordmotor|Motorboot|Seeschwalbe .*fuhr|tuckerte|Bootsmotor)", "boot_motor"),
    (r"\b(Kombi|Wagen|Auto|Streifenwagen)\b.*\b(fuhr|bog|rollte|hielt|bremste|kam .*herauf)", "auto_weg"),
    (r"\bFunkgerät .*knackte|\bknackte .*Funkgerät", "funk"),
    (r"\bfotografierte|\bKamera\b", "kamera"),
    (r"\bGitter\b.*\b(rüttelte|klirrte|schnappte)|\brüttelte .*Stäben", "gitter"),
    (r"\b(Schloss|Vorhängeschloss|Riegel|Schlüssel)\b.*\b(knack|schnapp|klick|dreht|sprang)", "metall_klicken"),
    (r"\bSprosse|\bkletterten\b|\bkletterte .*(Schacht|Leiter)", "leiter"),
    (r"\b(Schwall|Welle|Wasser) .*(brach|schoss|rauschte|gurgelte|schwappte)", "welle"),
    (r"\bTür\b.*\b(öffnete|schwang|ging auf|aufgerissen|Quietschen)", "tuer_auf"),
    (r"\b(zugeschlagen|zuschlagen|knallte .*zu)", "tuer_zu"),
    (r"\bFahrr(ad|äder)\b.*\b(schoben|radelten|fuhren|stiegen)|\bradelten\b|\bin die Pedale", "fahrrad"),
    (r"\bblätterte|\bschlug .* auf\b|\bSeite um Seite", "papier_blaettern"),
    (r"\bschrieb\b|\bnotierte", "schreiben"),
    (r"\bTreppe\b.*\b(hinunter|hinauf|stiegen)|\bWendeltreppe .*stiegen", "schritte_treppe"),
    (r"\brannte\b|\brannten\b|\bliefen\b.*\bschnell", "rennen"),
    (r"\bGeschirr|\bTablett\b|\bTasse\b.*\b(zerbr|klirr)", "geschirr"),
    (r"\bTaschenlampe\b.*\b(ein|an)\b|\bknipste", "lampe_klick"),
    (r"\bschlich|\bschlichen|\bhuschten", "schleichen"),
    (r"\bstolperte", "stolpern"),
    (r"\bSchritte\b", "kies_schritte"),
]

# Atmosphäre nach Schauplatz (Stichwörter), mit Mindestabstand gegen ständiges Wechseln
ATMO_REGELN = [
    (r"\b(Höhle|Pelikanmaul|Kammer|Schacht)\b", "hoehle"),
    (r"\bNebel", "nebel"),
    (r"\b(Grillen|Kojote|Sterne|Mondlicht|Mitternacht|nachts|Nacht)\b", "nacht_grillen"),
    (r"\b(Bucht|Brandung|Klippe|Klippen|Landzunge|Meer|Strand|Felsen|Steg)\b", "meer"),
    (r"\b(Museum|Bibliothek|Büro|Zentrale|Küche|Wohnzimmer|Revier|Strandhaus|Zimmer)\b", "innen"),
    (r"\b(Hof|Schrottplatz|Werkstatt|Straße|Küstenstraße|Promenade)\b", "hof_wind"),
]

MUSIK_SPANNUNG = re.compile(r"\b(erstarrt|hielten den Atem|plötzlich|Gestalt|unheimlich|Dunkelheit|gefangen|eingesperrt|Stirnlampe)", re.I)
MUSIK_VERFOLGUNG = re.compile(r"\b(rannte los|packte|Hinterher|stürzten|bekam .* zu fassen|Flut\. Sie kommt|Hinauf!)", re.I)

NAMEN_KAPITEL = {n: num2words(n, lang="de") for n in range(1, 16)}


def bauen(n):
    zeilen = open(os.path.join(SK, f"{n:02d}_entwurf.txt"), encoding="utf-8").read().splitlines()
    titel = zeilen[0].lstrip("#").strip()
    korr = K.SPRECHER.get(n, {})
    texte = K.TEXT.get(n, {})
    out = [f"# {titel}", "MUSIK: uebergang", f"ERZÄHLER: Kapitel {NAMEN_KAPITEL[n]}. {titel}.", "PAUSE: 0.6"]
    atmo, seit_atmo, seit_musik = None, 99, 99
    for nr, z in enumerate(zeilen[1:], start=2):
        if z.strip() == "SZENE":
            out.append("MUSIK: uebergang")
            continue
        rolle, _, text = z.partition(":")
        text = re.sub(r"\s+#[?!]\s*$", "", text).strip()
        rolle = korr.get(nr, rolle.strip())
        if nr in texte:
            text = texte[nr]
        text = text.replace("“", "").replace("„", "").strip()
        if not text:
            continue
        if rolle != "ERZÄHLER" and text[0].islower():
            text = text[0].upper() + text[1:]
        if rolle == "???":
            raise ValueError(f"Kapitel {n} Zeile {nr}: Sprecher unbekannt")
        seit_atmo += 1
        seit_musik += 1
        if rolle == "ERZÄHLER":
            # Atmosphäre
            for muster, key in ATMO_REGELN:
                if re.search(muster, text) and key != atmo and (seit_atmo > 6 or atmo is None):
                    out.append(f"ATMO: {key}")
                    atmo, seit_atmo = key, 0
                    break
            # Musikbett
            if seit_musik > 14:
                if MUSIK_VERFOLGUNG.search(text):
                    out.append("MUSIK: verfolgung"); seit_musik = 0
                elif MUSIK_SPANNUNG.search(text):
                    out.append("MUSIK: spannung"); seit_musik = 0
            out.append(f"ERZÄHLER: {text}")
            for muster, key in SFX_REGELN:
                if re.search(muster, text):
                    out.append(f"SFX: {key}")
                    break
        else:
            out.append(f"{rolle}: {text}")
    out += ["ATMO: aus", "MUSIK: ende" if n == 15 else "MUSIK: uebergang"]
    open(os.path.join(SK, f"{n:02d}.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    return out


if __name__ == "__main__":
    for a in sys.argv[1:]:
        out = bauen(int(a))
        fig = sum(1 for z in out if z.split(":")[0] not in ("ERZÄHLER", "MUSIK", "ATMO", "SFX", "PAUSE") and not z.startswith("#"))
        print(a, "Zeilen", len(out), "Figuren", fig,
              "SFX", sum(z.startswith("SFX") for z in out), "ATMO", sum(z.startswith("ATMO") for z in out))

"""Alle Illustrationen des Buches. Jede Funktion erzeugt eine Skizze."""
import math
import os
import sys

from sketch import Sk

SZENEN = {}


def szene(name, w=1600, h=1000):
    def deco(fn):
        SZENEN[name] = (fn, w, h)
        return fn
    return deco


def junk_stack(s, x, y, kind, sc=1.0):
    if kind == "tires":
        for i in range(4):
            s.fill_ell(x, y - 30 * sc - i * 55 * sc, 80 * sc, 28 * sc, 120)
            s.ell(x, y - 30 * sc - i * 55 * sc, 80 * sc, 28 * sc, w=4)
            s.ell(x, y - 30 * sc - i * 55 * sc, 35 * sc, 12 * sc, w=2)
    elif kind == "frames":
        for i in range(5):
            s.rect(x + i * 14 * sc, y - 260 * sc + i * 6 * sc, 120 * sc, 260 * sc - i * 6 * sc, w=3)
            s.line(x + i * 14 * sc + 60 * sc, y - 260 * sc + i * 6 * sc, x + i * 14 * sc + 60 * sc, y, w=2, passes=1)
    elif kind == "chairs":
        for i in range(3):
            yy = y - i * 90 * sc
            s.line(x, yy, x + 10 * sc, yy - 90 * sc, w=3)
            s.line(x + 90 * sc, yy, x + 80 * sc, yy - 90 * sc, w=3)
            s.line(x - 5 * sc, yy - 90 * sc, x + 95 * sc, yy - 90 * sc, w=4)
            s.line(x + 80 * sc, yy - 90 * sc, x + 95 * sc, yy - 170 * sc, w=3)
    elif kind == "doors":
        for i in range(3):
            s.fill([(x + i * 25 * sc, y), (x + 140 * sc + i * 25 * sc, y), (x + 120 * sc + i * 25 * sc, y - 280 * sc), (x - 20 * sc + i * 25 * sc, y - 280 * sc)], 240 - i * 15)
            s.poly([(x + i * 25 * sc, y), (x + 140 * sc + i * 25 * sc, y), (x + 120 * sc + i * 25 * sc, y - 280 * sc), (x - 20 * sc + i * 25 * sc, y - 280 * sc)], closed=True, w=3)


# ======================================================================= Cover
@szene("cover", 1200, 1350)
def cover(s):
    s.hatch_rect(0, 0, 1200, 900, spacing=18, angle=30, gray=205)
    s.moon(930, 230, 85)
    s.fill_ell(930, 230, 84, 84, 255)
    s.circle(930, 230, 85, w=3)
    s.cliff([(0, 1000), (180, 960), (380, 900), (900, 880), (1200, 900)], bottom=1350)
    lx, ly = s.lighthouse(600, 890, 760)
    s.beams(lx, ly, length=900, spread=7, dirs=(-12, 192), gray=248)
    s.lighthouse(600, 890, 760)
    s.house(820, 890, 230, 140, windows=1)
    s.bellframe(330, 895, 0.75)
    s.fog(900, 1350, n=40, ink=150)
    s.waves_big(0, 1200, 1300, amp=25, n=7)
    for i, (px, ph) in enumerate(((120, 210), (190, 240), (255, 195))):
        p = [s.justus, s.peter, s.bob][i]
        p(px, 1150, ph, body_gray=60)
    s.frame()


# ======================================================================= Kapitel 1
@szene("01-1")
def k01_1(s):
    s.palm(1420, 760, 380)
    s.line(0, 760, 1600, 760, w=3)
    s.car_side(380, 860, 1.6, kind="truck", gray=200)
    # Ladung
    bx = 380 + 150 * 1.6
    s.poly([(bx, 860 - 110 * 1.6), (bx + 60, 380), (bx + 230, 330), (bx + 420, 380), (380 + 420 * 1.6, 860 - 110 * 1.6)], w=4)
    s.hatch([(bx, 860 - 110 * 1.6), (bx + 60, 380), (bx + 230, 330), (bx + 420, 380), (380 + 420 * 1.6, 860 - 110 * 1.6)], spacing=26, angle=70, gray=170)
    s.circle(bx + 160, 360, 70, w=5)
    for a in range(0, 360, 45):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        s.line(bx + 160, 360, bx + 160 + ca * 95, 360 + sa * 95, w=4)
    s.line(bx + 330, 390, bx + 360, 270, w=4)
    s.line(bx + 380, 390, bx + 400, 280, w=4)
    s.line(bx + 340, 280, bx + 410, 285, w=4)
    s.titus(230, 900, 420, arms=(105, -60), face=1)
    s.grass(0, 1600, 760, n=40)
    s.frame()


@szene("01-2")
def k01_2(s):
    s.line(0, 820, 1600, 820, w=3)
    s.hatch_rect(0, 820, 1600, 180, spacing=22, angle=10, gray=200)
    s.chest(450, 820, 700, 380)
    s.line(1250, 820, 1250, 380, w=5)
    s.line(1350, 820, 1350, 380, w=5)
    s.line(1220, 380, 1380, 380, w=6)
    s.frame()


@szene("01-3")
def k01_3(s):
    s.hatch_rect(0, 0, 1600, 1000, spacing=16, angle=60, gray=190)
    s.fill([(250, 80), (1350, 80), (1350, 700), (250, 700)], 240)
    s.rain(160, ink=150)
    s.cliff([(250, 560), (800, 520), (1100, 470), (1350, 480)], bottom=700)
    lx, ly = s.lighthouse(1100, 475, 240, door=False)
    for i, a in enumerate((-30, 0, 30, 160, 200)):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        L = 60 if i % 2 else 30
        s.line(lx + ca * 25, ly + sa * 25, lx + ca * (25 + L), ly + sa * (25 + L), w=4)
    s.cloud(500, 160, 1.2, dark=True)
    s.rect(250, 80, 1100, 620, w=8)
    s.line(800, 80, 800, 700, w=8)
    s.line(250, 390, 1350, 390, w=8)
    s.fill([(200, 700), (1400, 700), (1400, 740), (200, 740)], 150)
    s.rect(200, 700, 1200, 40, w=4)
    for x, ph, fn in ((560, 520, s.justus), (820, 560, s.peter), (1080, 500, s.bob)):
        fn(x, 1250, ph, body_gray=90)
    s.frame()


@szene("01-4")
def k01_4(s):
    s.hatch_rect(0, 0, 1600, 1000, spacing=14, angle=60, gray=175)
    s.beams(-50, 620, length=1500, spread=8, dirs=(-6,), gray=245)
    junk_stack(s, 120, 880, "tires", 1.2)
    junk_stack(s, 1250, 900, "frames", 1.4)
    junk_stack(s, 420, 900, "chairs", 1.0)
    s.person(900, 900, 520, hat="fedora", coat=True, body_gray=80, arms=(160, 20), legs=(70, 60), face=1)
    s.rain(150, ink=120)
    s.line(0, 900, 1600, 900, w=3)
    s.frame()


@szene("01-5")
def k01_5(s):
    s.fill_ell(800, 560, 620, 330, 240)
    s.ell(800, 560, 620, 330, w=3, ink=90)
    for i in range(6):
        y = 380 + i * 70
        s.line(260 + i * 30, y, 560 + i * 25, y + 5, w=2, ink=150, passes=1)
    s.glove(820, 560, 2.2, angle=60)
    s.rain(60, ink=170)
    s.frame()


# ======================================================================= Kapitel 2
@szene("02-1")
def k02_1(s):
    s.chest(250, 900, 900, 420, label="E. HOLLISTER")
    # Bolzenschneider
    s.line(700, 470, 1250, 200, w=10)
    s.line(700, 470, 1300, 330, w=10)
    s.poly([(650, 470), (700, 440), (720, 500)], closed=True, w=5)
    s.titus(1360, 900, 680, arms=(200, 210), face=-1)
    for a in (200, 230, 260, 290):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        s.line(640 + ca * 50, 470 + sa * 50, 640 + ca * 110, 470 + sa * 110, w=3, passes=1)
    s.frame()


@szene("02-2")
def k02_2(s):
    s.fill([(200, 200), (1400, 200), (1400, 850), (200, 850)], 200)
    s.rect(200, 200, 1200, 650, w=6)
    s.rect(240, 240, 1120, 570, w=3)
    s.hatch_rect(240, 240, 1120, 570, spacing=10, angle=20, gray=165)
    s.fill([(240, 240), (1360, 240), (1360, 810), (240, 810)], 215)
    s.key(560, 320, 1.6, angle=-75)
    s.coin(1060, 520, 170)
    s.frame()


@szene("02-3")
def k02_3(s):
    s.line(0, 860, 1600, 860, w=3)
    junk_stack(s, 60, 860, "doors", 1.1)
    junk_stack(s, 1300, 860, "frames", 1.2)
    junk_stack(s, 1150, 860, "tires", 0.9)
    # Wohnwagen
    body = [(420, 790), (420, 420), (480, 360), (1080, 360), (1120, 420), (1120, 790)]
    s.fill(body, 245)
    s.poly(body, closed=True, w=5)
    s.line(420, 600, 1120, 600, w=3, ink=110)
    s.rect(500, 450, 220, 120, w=4)
    s.line(610, 450, 610, 570, w=2)
    s.rect(820, 430, 140, 330, w=4)
    s.circle(940, 600, 8, w=3)
    s.fill_ell(560, 815, 55, 55, 50)
    s.fill_ell(980, 815, 55, 55, 50)
    s.line(1120, 760, 1220, 800, w=5)
    s.grass(0, 1600, 860, n=50)
    s.text(800, 940, "Zentrale", size=44, italic=True, anchor="mm")
    s.frame()


@szene("02-4")
def k02_4(s):
    s.book_open(800, 120, 1300, 740, scribble=False)
    lines_l = ["14. März 1962 – Feuer gezündet.", "Wind NW 4. Sicht gut.", "", "Neumond.", "Der Pelikan schläft.", "", "Springebbe 0,3 Fuß.", "Der Weg ist offen."]
    lines_r = ["Sieben Schritte nach Norden,", "dann das Herz.", "", "Er kommt jetzt jede Woche.", "Er ist freundlich.", "Zu freundlich.", "Ich traue ihm nicht."]
    y = 200
    for ln in lines_l:
        s.text(200, y, ln, size=40, italic=True)
        y += 75
    y = 200
    for ln in lines_r:
        s.text(850, y, ln, size=40, italic=True)
        y += 75
    s.frame()


@szene("02-5")
def k02_5(s):
    s.fill([(350, 80), (1250, 80), (1250, 1000), (350, 1000)], 215)
    s.rect(350, 80, 900, 950, w=6)
    for i in range(1, 6):
        s.line(350 + i * 150, 80, 350 + i * 150, 1000, w=2, ink=150, passes=1)
    s.paper(480, 300, 640, 420, gray=250)
    s.text(800, 420, "LASST DIE FINGER", size=54, italic=True, anchor="mm")
    s.text(800, 500, "VOM LEUCHTTURM.", size=54, italic=True, anchor="mm")
    s.text(800, 600, "Das ist kein Spiel für Kinder.", size=40, italic=True, anchor="mm")
    s.fill_ell(800, 320, 16, 16, 40)
    s.circle(1180, 560, 14, w=4)
    s.frame()


# ======================================================================= Kapitel 3
@szene("03-1")
def k03_1(s):
    s.sea(560, x0=0, x1=1600)
    s.cliff([(0, 640), (500, 600), (900, 620), (1600, 600)], bottom=1000)
    s.lighthouse(1400, 600, 260)
    # Schild
    s.line(380, 640, 380, 330, w=6)
    s.line(780, 640, 780, 330, w=6)
    s.fill([(300, 120), (860, 120), (860, 360), (300, 360)], 250)
    s.rect(300, 120, 560, 240, w=5)
    s.text(580, 165, "HIER ENTSTEHT DAS", size=34, bold=True, anchor="mm")
    s.text(580, 215, "PELICAN POINT RESORT", size=40, bold=True, anchor="mm")
    s.rect(400, 250, 360, 90, w=3)
    s.rect(470, 270, 90, 70, w=2)
    s.rect(580, 260, 110, 80, w=2)
    s.bike(880, 900, 1.3)
    s.justus(1000, 900, 300, arms=(110, 30))
    s.bike(1150, 930, 1.3)
    s.peter(1270, 930, 330, arms=(110, 160))
    s.bob(1450, 920, 280, arms=(200, 60), face=-1)
    s.frame()


@szene("03-2")
def k03_2(s):
    s.cliff([(0, 300), (300, 250), (450, 380), (520, 640)], bottom=640)
    s.cliff([(1200, 640), (1300, 350), (1600, 260)], bottom=640)
    s.sea(640, x0=0, x1=1600)
    # Steg
    s.fill([(400, 600), (900, 600), (900, 630), (400, 630)], 200)
    s.rect(400, 600, 500, 30, w=4)
    for x in range(420, 900, 80):
        s.line(x, 630, x, 760, w=5)
    s.boat_fishing(700, 700, 1.1)
    s.hank(980, 600, 230, arms=(120, 60))
    s.dog(1100, 595, 0.6)
    s.justus(250, 255, 120)
    s.peter(300, 248, 130)
    s.bob(345, 255, 110)
    s.frame()


@szene("03-3")
def k03_3(s):
    s.sea(780)
    s.cliff([(0, 820), (200, 760), (500, 720), (1600, 730)], bottom=1000)
    s.lighthouse(760, 730, 680)
    s.house(1020, 735, 360, 190, windows=2, boarded=True)
    s.bellframe(520, 735, 0.75)
    s.cloud(300, 180, 0.9)
    s.grass(0, 1600, 760, n=30)
    s.frame()


@szene("03-4")
def k03_4(s):
    s.line(250, 60, 1350, 60, w=10)
    s.line(300, 60, 300, 1000, w=10)
    s.line(1300, 60, 1300, 1000, w=10)
    s.bell(800, 160, 420, dark=True)
    sp = [(940, 700), (1060, 690), (1080, 730), (930, 742)]
    s.fill(sp, 252)
    for i in range(4):
        s.line(950 + i * 30, 705, 945 + i * 30, 735, w=2, ink=170, passes=1)
    # Hand
    s.poly([(1550, 900), (1250, 820), (1120, 760), (1080, 740), (1100, 720), (1180, 740), (1240, 760)], w=5)
    s.poly([(1550, 980), (1260, 880), (1150, 800), (1120, 790)], w=5)
    s.text(1250, 580, "glänzt hell!", size=44, italic=True)
    s.frame()


@szene("03-5", 1300, 1000)
def k03_5(s):
    s.hatch_rect(0, 0, 1300, 1000, spacing=20, angle=80, gray=215)
    s.fill_ell(650, 500, 520, 470, 250)
    s.spiral_stairs(650, 950, 80, r=500, turns=4)
    s.circle(650, 110, 60, w=3)
    s.rect(1080, 300, 40, 90, w=3)
    s.rect(160, 600, 40, 90, w=3)
    s.frame()


# ======================================================================= Kapitel 4
@szene("04-1")
def k04_1(s):
    s.fill([(700, 0), (1300, 0), (1350, 1000), (650, 1000)], 245)
    s.poly([(700, 0), (650, 1000)], w=5)
    s.poly([(1300, 0), (1350, 1000)], w=5)
    s.rect(880, 160, 220, 300, w=6)
    roof = [(0, 1000), (0, 640), (700, 520), (1600, 520), (1600, 1000)]
    s.fill(roof, 200)
    s.poly(roof[1:4], w=5)
    for i in range(8):
        y = 560 + i * 60
        s.line(0, y + 80, 1600, y, w=2, ink=120, passes=1)
    s.peter(990, 680, 440, arms=(200, -40), legs=(50, 30), face=1)
    s.text(1200, 120, "Vorsicht, Peter!", size=46, italic=True)
    s.frame()


@szene("04-2")
def k04_2(s):
    s.fill([(0, 0), (1600, 0), (1600, 420), (0, 520)], 200)
    s.hatch([(0, 0), (1600, 0), (1600, 420), (0, 520)], spacing=24, angle=-10, gray=150)
    s.rect(0, 500, 1600, 40, w=5)
    s.fill([(0, 540), (1600, 540), (1600, 1000), (0, 1000)], 245)
    s.peter(800, 1110, 560, arms=(-80, -100), legs=(30, 10))
    s.line(0, 1000, 1600, 1000, w=3)
    # Regentonne
    s.fill([(1150, 980), (1390, 980), (1410, 700), (1130, 700)], 220)
    s.poly([(1150, 980), (1390, 980), (1410, 700), (1130, 700)], closed=True, w=5)
    for y in (760, 900):
        s.line(1135, y, 1405, y, w=3)
    s.text(200, 650, "Halt dich fest!", size=48, italic=True)
    s.frame()


@szene("04-3")
def k04_3(s):
    s.sea(0, x0=0, x1=500, waves=True)
    s.cliff([(500, 0), (450, 300), (520, 600), (430, 1000)], bottom=1000, shade=False)
    pts = [(1600, 120), (1100, 220), (900, 420), (1100, 620), (800, 820), (650, 1000)]
    s.poly(pts, w=5)
    s.poly([(x + 90, y) for x, y in pts], w=5)
    s.car_wagon(950, 690, 0.45)
    s.text(1250, 900, "nur ein Bremslicht ...", size=44, italic=True, anchor="mm")
    s.bush(1350, 420, 0.8)
    s.bush(1450, 700, 0.6)
    s.frame()


@szene("04-4")
def k04_4(s):
    s.line(0, 600, 1600, 600, w=3)
    s.fill([(200, 640), (1400, 640), (1500, 940), (100, 940)], 210)
    s.poly([(200, 640), (1400, 640), (1500, 940), (100, 940)], closed=True, w=4)
    # angehobenes Brett
    s.fill([(1050, 610), (1500, 500), (1520, 560), (1070, 670)], 230)
    s.poly([(1050, 610), (1500, 500), (1520, 560), (1070, 670)], closed=True, w=4)
    s.fill([(300, 700), (1000, 680), (1050, 900), (260, 910)], 70)
    s.poly([(300, 700), (1000, 680), (1050, 900), (260, 910)], closed=True, w=4)
    s.signal_lamp(600, 780, 1.1)
    s.circle(900, 840, 50, w=4)
    s.hatch(s.ell_pts(900, 840, 45, 45), spacing=10, gray=150)
    s.line(260, 600, 260, 200, w=7)
    s.line(1340, 600, 1340, 200, w=7)
    s.frame()


@szene("04-5")
def k04_5(s):
    s.line(0, 880, 1600, 880, w=3)
    s.car_side(950, 880, 1.4, kind="suv", gray=225)
    s.malone(700, 900, 600, arms=(105, -10), face=-1)
    s.justus(300, 920, 360, face=1)
    s.peter(160, 920, 390, face=1)
    s.bob(430, 920, 330, face=1)
    s.frame()


# ======================================================================= Kapitel 5
@szene("05-1")
def k05_1(s):
    for col in range(5):
        x = 60 + col * 300
        s.rect(x, 60, 260, 520, w=3)
        for row in range(5):
            y = 60 + row * 104
            s.line(x, y + 104, x + 260, y + 104, w=3)
            bx = x + 10
            while bx < x + 240:
                bw = s.r.uniform(14, 30)
                s.rect(bx, y + 104 - s.r.uniform(60, 90), bw, 0, w=1)
                s.line(bx, y + 104, bx, y + 104 - s.r.uniform(60, 95), w=2, passes=1)
                bx += bw
    s.table(150, 1000, 1200, h=260)
    s.book_open(800, 600, 600, 150)
    s.bob(800, 980, 560, arms=(80, 100))
    s.frame()


@szene("05-2")
def k05_2(s):
    s.line(0, 900, 1600, 900, w=3)
    s.rect(400, 380, 800, 520, w=5)
    s.poly([(360, 380), (800, 200), (1240, 380)], closed=True, w=5)
    s.hatch([(360, 380), (800, 200), (1240, 380)], spacing=16, gray=150)
    s.rect(1050, 160, 120, 220, w=4)
    s.poly([(1030, 160), (1110, 60), (1190, 160)], closed=True, w=4)
    s.line(1110, 60, 1110, 10, w=3)
    s.poly([(1110, 25), (1170, 35), (1110, 45)], w=3)
    s.rect(380, 640, 840, 30, w=4)
    for x in range(420, 1200, 120):
        s.line(x, 670, x, 900, w=5)
    for x in (470, 690, 950):
        s.rect(x, 440, 130, 160, w=4)
        s.ell(x + 65, 460, 65, 30, 180, 360, w=2)
    s.rect(750, 720, 100, 180, w=4)
    s.rect(930, 760, 180, 60, w=3)
    s.text(1020, 790, "MUSEUM", size=28, bold=True, anchor="mm")
    s.palm(250, 900, 420)
    s.frame()


@szene("05-3")
def k05_3(s):
    s.fill([(150, 80), (1450, 80), (1450, 920), (150, 920)], 160)
    s.fill([(210, 140), (1390, 140), (1390, 860), (210, 860)], 240)
    s.rect(150, 80, 1300, 840, w=8)
    s.rect(210, 140, 1180, 720, w=4)
    s.cloud(450, 260, 1.1, dark=True)
    s.cloud(1100, 230, 1.0, dark=True)
    s.waves_big(210, 1390, 780, amp=50, n=6)
    hull = [(560, 640), (1040, 600), (980, 700), (620, 720)]
    s.fill(hull, 90)
    s.poly(hull, closed=True, w=5)
    for mx, mh in ((650, 330), (800, 380), (940, 300)):
        s.line(mx, 650, mx + 30, 650 - mh, w=5)
        s.poly([(mx + 25, 650 - mh + 30), (mx + 110, 650 - mh + 90), (mx + 15, 650 - mh + 170)], closed=True, w=3)
    s.rocks(1150, 780, 1.2)
    s.rain(90, ink=150)
    s.fill([(650, 935), (950, 935), (950, 985), (650, 985)], 230)
    s.rect(650, 935, 300, 50, w=3)
    s.text(800, 960, "ESPERANZA, um 1870", size=26, italic=True, anchor="mm")


@szene("05-4")
def k05_4(s):
    s.fill([(150, 300), (1450, 300), (1450, 800), (150, 800)], 230)
    s.rect(150, 300, 1300, 500, w=6)
    s.line(150, 300, 300, 150, w=4)
    s.line(1450, 300, 1300, 150, w=4)
    s.line(300, 150, 1300, 150, w=4)
    s.line(150, 800, 150, 1000, w=6)
    s.line(1450, 800, 1450, 1000, w=6)
    # Sextant
    s.poly([(320, 680), (500, 380), (680, 680)], closed=True, w=4)
    s.ell(500, 680, 180, 60, 180, 360, w=4)
    s.line(500, 380, 600, 640, w=4)
    s.circle(500, 400, 18, w=3)
    s.fill_ell(500, 400, 7, 7, 255)
    # Laterne
    s.lantern(850, 700, 1.6, lit=False)
    s.fill_ell(1170, 650, 70, 70, 80)
    s.circle(1170, 650, 70, w=4)
    for x, t in ((420, "Sextant"), (850, "Laterne"), (1170, "Kugel")):
        s.paper(x - 70, 725, 140, 55, gray=252)
        s.text(x, 752, t, size=26, italic=True, ink=80, anchor="mm")
    for i in range(5):
        s.line(200 + i * 260, 330, 260 + i * 260, 280, w=2, ink=190, passes=1)
    s.frame()


@szene("05-5")
def k05_5(s):
    s.price(650, 1300, 1150, arms=(-30, -60), face=1)
    s.magnifier(1050, 380, 1.4)
    s.coin(1050, 380, 55)
    s.glove(860, 560, 0.7, angle=-40)
    s.frame()


# ======================================================================= Kapitel 6
@szene("06-1")
def k06_1(s):
    s.sea(820, x0=1200, x1=1600)
    s.curve((0, 860), (600, 780), (1600, 830), w=3)
    s.house(300, 820, 800, 380, roof=0.45, windows=2)
    s.fill([(260, 820), (1140, 820), (1140, 850), (260, 850)], 200)
    s.rect(260, 820, 880, 30, w=4)
    s.rect(240, 600, 920, 20, w=4)
    for x in (260, 560, 840, 1140):
        s.line(x, 620, x, 820, w=4)
    for i in range(5):
        s.line(420 + i * 18, 620, 420 + i * 18, 680 + (i % 2) * 20, w=2)
        s.ell(420 + i * 18, 690 + (i % 2) * 20, 8, 10, w=2, passes=1)
    s.grass(0, 1600, 860, n=60, h=50)
    s.palm(1350, 860, 420)
    s.frame()


@szene("06-2")
def k06_2(s):
    s.line(0, 820, 1600, 820, w=3)
    s.rect(150, 300, 450, 520, w=5)
    for i in range(4):
        y = 330 + i * 120
        s.rect(170, y, 410, 100, w=3)
    s.fill([(170, 450), (580, 450), (640, 510), (230, 510)], 200)
    s.poly([(170, 450), (580, 450), (640, 510), (230, 510)], closed=True, w=3)
    s.fill([(170, 690), (580, 690), (660, 760), (250, 760)], 200)
    s.poly([(170, 690), (580, 690), (660, 760), (250, 760)], closed=True, w=3)
    for cx, cy in ((800, 880), (1000, 920), (1300, 860)):
        s.ell(cx, cy, 110, 45, w=4)
    for i in range(10):
        x = s.r.uniform(700, 1500)
        y = s.r.uniform(600, 960)
        a = s.r.uniform(-30, 30)
        pts = [(x, y), (x + 120, y + a), (x + 120 + a * 0.2, y + 80 + a), (x + a * 0.2, y + 80)]
        s.fill(pts, 252)
        s.poly(pts, closed=True, w=3)
    s.table(800, 700, 600, h=200)
    s.frame()


@szene("06-3")
def k06_3(s):
    lines = ["Liebe Gloria,", "wenn Du diesen Brief liest,", "bin ich nicht mehr da ...", "", "Wer das Licht versteht,", "wird es finden.", "",
             "Traue keinem, der zu", "freundlich fragt.", "", "Wenn Nebel kommt, ruft sie.", "            Dein Onkel Ezra"]
    s.paper(330, 40, 940, 920, lines=lines, size=46)
    s.fill_ell(1180, 140, 55, 55, 90)
    s.circle(1180, 140, 55, w=4)
    s.text(1180, 140, "EH", size=36, bold=True, ink=230, anchor="mm")


@szene("06-4")
def k06_4(s):
    s.fill([(150, 60), (1450, 60), (1450, 940), (150, 940)], 140)
    s.fill([(210, 120), (1390, 120), (1390, 880), (210, 880)], 228)
    s.rect(150, 60, 1300, 880, w=8)
    s.rect(210, 120, 1180, 760, w=4)
    s.fog(140, 600, n=18, ink=190)
    s.lighthouse(1150, 780, 560)
    s.bellframe(720, 790, 0.95, rope=False)
    s.line(720, 640, 640, 760, w=2)
    s.person(450, 860, 600, hat="captain", beard=True, arms=(110, 40))
    s.person(640, 860, 300, hair="bun", skirt=True, arms=(-60, -100))
    s.line(210, 860, 1390, 860, w=3)


@szene("06-5")
def k06_5(s):
    s.sea(560, x0=0, x1=1600)
    s.cliff([(1150, 560), (1300, 480), (1600, 470)], bottom=560, shade=False)
    s.lighthouse(1450, 475, 180)
    s.fill([(0, 700), (1600, 700), (1600, 1000), (0, 1000)], 235)
    s.line(0, 700, 1600, 700, w=4)
    for x in range(0, 1600, 200):
        s.line(x, 700, x - 60, 1000, w=2, ink=150, passes=1)
    s.bike(150, 940, 1.2)
    s.justus(420, 950, 340, arms=(200, 70), face=-1)
    s.bike(560, 960, 1.2)
    s.peter(830, 960, 370, arms=(200, 70), face=-1)
    s.bike(960, 950, 1.2)
    s.bob(1230, 950, 310, arms=(200, -60), face=-1)
    s.palm(1480, 700, 300)
    s.frame()


# ======================================================================= Kapitel 7
@szene("07-1")
def k07_1(s):
    s.hatch_rect(0, 0, 1600, 650, spacing=16, angle=20, gray=185)
    s.fill_ell(1300, 150, 70, 70, 255)
    s.circle(1300, 150, 70, w=3)
    s.stars(25, y1=500)
    s.sea(520, x0=900, x1=1600)
    s.cliff([(900, 520), (1100, 470), (1300, 460), (1450, 520)], bottom=650, shade=False)
    s.lighthouse(1250, 465, 220)
    hill = [(0, 1000), (0, 620), (500, 560), (900, 620), (1600, 760), (1600, 1000)]
    s.fill(hill, 230)
    s.poly(hill[1:5], w=4)
    s.grass(0, 1600, 760, n=60, h=60)
    for i, x in enumerate((200, 480, 760)):
        s.fill_ell(x, 700, 130, 40, 120)
        s.ell(x, 700, 130, 40, w=3)
        s.fill_ell(x + 130, 670, 42, 42, 252)
        s.circle(x + 130, 670, 42, w=3)
        if i == 0:
            s.rect(x + 165, 650, 50, 30, w=4)
            s.rect(x + 165, 685, 50, 30, w=4)
        if i == 2:
            s.circle(x + 142, 664, 12, w=2, passes=1)
    s.rocks(1000, 760, 1.4, n=2)
    s.frame()


@szene("07-2", 1200, 1200)
def k07_2(s):
    s.hatch_rect(0, 0, 1200, 1200, spacing=14, angle=25, gray=150)
    s.cliff([(0, 1050), (300, 980), (900, 970), (1200, 1000)], bottom=1200, shade=False)
    lx, ly = s.lighthouse(600, 980, 820)
    s.fill_ell(lx, ly, 70, 50, 255)
    for a in range(0, 360, 30):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        s.line(lx + ca * 80, ly + sa * 60, lx + ca * 190, ly + sa * 150, w=5)
    s.lighthouse(600, 980, 820)
    s.fill([(700, 85), (1180, 85), (1180, 160), (700, 160)], 250)
    s.text(940, 122, "kurz, kurz, kurz ...", size=44, italic=True, ink=30, anchor="mm")
    s.frame()


@szene("07-3")
def k07_3(s):
    s.paper(200, 80, 1200, 840, gray=252)
    for i in range(1, 9):
        s.line(220, 80 + i * 95, 1380, 80 + i * 95, w=1, ink=200, passes=1)
    s.text(260, 140, "23:41 Uhr – Signal vom Turm:", size=42, italic=True)
    code = [("S", "...") , ("A", ".-"), ("M", "--"), ("S", "..."), ("T", "-"), ("A", ".-"), ("G", "--.")]
    x = 260
    for letter, c in code:
        cx = x
        for ch in c:
            if ch == ".":
                s.fill_ell(cx + 10, 320, 12, 12, 30)
                cx += 40
            else:
                s.line(cx, 320, cx + 55, 320, w=10)
                cx += 75
        s.text(x + 30, 420, letter, size=70, bold=True)
        x += 160
    s.text(260, 560, "Antwort vom Meer:  ---  -.-  =  O K", size=44, italic=True)
    s.text(260, 680, "Boot ohne Lichter, dunkler Rumpf", size=40, italic=True)
    s.pen = 6
    s.line(1200, 800, 1450, 560, w=10)
    s.poly([(1195, 805), (1215, 770), (1235, 790)], closed=True, w=4)
    s.frame()


@szene("07-4")
def k07_4(s):
    s.hatch_rect(0, 0, 1600, 1000, spacing=14, angle=20, gray=150)
    s.fill_ell(1350, 160, 70, 70, 255)
    s.circle(1350, 160, 70, w=3)
    s.fill([(0, 520), (1600, 520), (1600, 1000), (0, 1000)], 120)
    s.line(0, 520, 1600, 520, w=4)
    for i in range(14):
        y = 540 + i * 32
        w = 40 + i * 25
        s.line(1350 - w, y, 1350 + w, y, w=4, ink=240, passes=1)
    s.motorboat(350, 600, 1.2)
    s.fill_ell(560, 440, 22, 22, 255)
    for a in range(0, 360, 45):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        s.line(560 + ca * 30, 440 + sa * 30, 560 + ca * 60, 440 + sa * 60, w=3, ink=250, passes=1)
    s.frame()


@szene("07-5")
def k07_5(s):
    edge = [(0, 420), (600, 400), (700, 460), (1600, 430)]
    s.fill([(0, 0), (1600, 0)] + edge[::-1], 245)
    s.fill(edge + [(1600, 1000), (0, 1000)], 210)
    s.hatch(edge + [(1600, 1000), (0, 1000)], spacing=20, angle=80, gray=160)
    s.poly(edge, w=5)
    s.grass(0, 1600, 410, n=40, h=40)
    # Justus liegt flach
    s.fill_ell(830, 380, 200, 40, 120)
    s.ell(830, 380, 200, 40, w=4)
    s.fill_ell(630, 380, 45, 45, 252)
    s.circle(630, 380, 45, w=4)
    s.line(600, 400, 560, 560, w=6)
    # Bob haelt Beine
    s.fill_ell(1130, 360, 120, 35, 140)
    s.ell(1130, 360, 120, 35, w=3)
    s.circle(1260, 340, 38, w=4)
    s.circle(1250, 335, 10, w=2, passes=1)
    # Peter haengt
    s.peter(560, 1050, 520, arms=(-95, -60), legs=(20, -10))
    s.curve((300, 470), (330, 560), (290, 650), w=5)
    for i in range(6):
        s.circle(s.r.uniform(350, 800), s.r.uniform(700, 980), s.r.uniform(8, 20), w=3, passes=1)
    s.frame()


# ======================================================================= Kapitel 8
@szene("08-1")
def k08_1(s):
    s.fill([(0, 650), (1600, 600), (1600, 1000), (0, 1000)], 225)
    for i in range(10):
        s.line(0, 680 + i * 35, 1600, 630 + i * 38, w=2, ink=140, passes=1)
    for i, x in enumerate((150, 430, 710, 990)):
        y = 680 - i * 8
        box = [(x, y), (x + 240, y - 10), (x + 240, y - 200), (x, y - 190)]
        s.fill(box, 245)
        s.poly(box, closed=True, w=4)
        s.hatch(box, spacing=20, angle=0, gray=130)
        s.hatch(box, spacing=20, angle=90, gray=130)
        s.ell(x + 120, y - 100, 40, 30, w=3)
        s.curve((x + 30, y - 190), (x + 60, y - 150), (x + 40, y - 120), w=3, ink=90)
    s.dog(1350, 640, 1.2)
    s.frame()


@szene("08-2")
def k08_2(s):
    s.sea(520, x0=600, x1=1600)
    s.rocks(900, 540, 1.6, n=4)
    s.fill([(0, 600), (700, 600), (700, 640), (0, 640)], 200)
    s.rect(0, 600, 700, 40, w=4)
    for x in range(40, 700, 110):
        s.line(x, 640, x, 1000, w=6)
    s.hank(450, 600, 500, arms=(105, -30), face=1)
    s.justus(150, 610, 330, face=1)
    s.text(1250, 300, "das Pelikanmaul", size=48, italic=True, anchor="mm")
    s.line(1200, 330, 1100, 450, w=3)
    s.poly([(1090, 455), (1095, 420), (1120, 440)], closed=True, w=3)
    s.frame()


@szene("08-3")
def k08_3(s):
    s.fill([(0, 0), (1600, 0), (1600, 1000), (0, 1000)], 235)
    for _ in range(300):
        x, y = s.r.uniform(0, 1600), s.r.uniform(0, 1000)
        s.d.point((x, y), fill=160)
    s.curve((150, 750), (500, 760), (700, 600), w=8, ink=80)
    s.curve((700, 600), (900, 420), (1250, 380), w=8, ink=80)
    s.curve((1250, 380), (1350, 420), (1200, 470), w=8, ink=80)
    s.curve((1200, 470), (900, 520), (850, 750), w=8, ink=80)
    s.circle(1180, 410, 25, w=6, ink=80)
    s.line(1170, 520, 1230, 580, w=10, ink=60)
    s.line(1230, 520, 1170, 580, w=10, ink=60)
    s.text(1300, 620, "Pelikanmaul", size=44, italic=True, ink=60)
    s.text(450, 860, "Bucht", size=40, italic=True, ink=60)
    s.line(1350, 120, 1250, 560, w=12)
    s.poly([(1360, 80), (1450, 50), (1600, 150), (1500, 260), (1370, 180)], w=6)
    s.frame()


@szene("08-4")
def k08_4(s):
    s.table(100, 1000, 1300, h=330)
    s.book_open(700, 560, 700, 120)
    s.price(1150, 1000, 760, arms=(200, -150), face=-1)
    s.camera(900, 380, 1.1)
    s.glove(560, 600, 0.6, angle=80)
    for i in range(3):
        a = 210 + i * 30
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        s.line(820 + ca * 90, 380 + sa * 90, 820 + ca * 150, 380 + sa * 150, w=3, passes=1)
    s.text(300, 150, "klick ... klick ...", size=48, italic=True)
    s.frame()


@szene("08-5")
def k08_5(s):
    s.line(0, 880, 1600, 880, w=3)
    for x0 in (0, 1150):
        for i in range(9):
            s.line(x0 + i * 50, 880, x0 + i * 50, 420, w=4)
        s.line(x0, 470, x0 + 450, 470, w=3)
        s.line(x0, 800, x0 + 450, 800, w=3)
    s.line(450, 880, 450, 300, w=10)
    s.line(1150, 880, 1150, 300, w=10)
    s.fill([(300, 260), (1300, 260), (1300, 330), (300, 330)], 245)
    s.rect(300, 260, 1000, 70, w=4)
    s.text(800, 295, "GEBRAUCHTWARENCENTER  T. JONAS", size=40, bold=True, anchor="mm")
    s.price(800, 900, 520, arms=(110, 80), face=0)
    s.rect(860, 620, 110, 80, w=4)
    junk_stack(s, 1250, 880, "tires", 0.7)
    s.frame()


# ======================================================================= Kapitel 9
@szene("09-1")
def k09_1(s):
    s.hatch_rect(0, 0, 1600, 1000, spacing=18, angle=30, gray=200)
    s.fill_ell(800, 560, 650, 330, 250)
    s.table(300, 1000, 1000, h=360)
    s.book_open(820, 560, 500, 70, scribble=True)
    s.line(450, 640, 450, 400, w=5)
    s.poly([(380, 400), (520, 400), (480, 330), (420, 330)], closed=True, w=4)
    s.justus(820, 760, 420, arms=(60, 120))
    s.peter(300, 860, 440, arms=(-20, 40), face=1)
    s.bob(1320, 860, 400, arms=(150, 200), face=-1)
    s.frame()


@szene("09-2")
def k09_2(s):
    s.paper(80, 80, 1440, 840, gray=252)
    s.circle(260, 500, 110, w=5)
    for a in range(0, 360, 30):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        s.line(260 + ca * 130, 500 + sa * 130, 260 + ca * 180, 500 + sa * 180, w=4)
    s.text(260, 720, "Sonne", size=44, italic=True, anchor="mm")
    s.fill_ell(900, 500, 230, 150, 225)
    s.ell(900, 500, 230, 150, w=3, ink=110)
    s.circle(900, 500, 120, w=5)
    s.text(900, 700, "Erde + Wasser", size=40, italic=True, anchor="mm")
    s.circle(1330, 500, 55, w=5)
    s.text(1330, 620, "Mond", size=44, italic=True, anchor="mm")
    s.line(420, 500, 1260, 500, w=2, ink=120)
    s.text(800, 180, "Springtide: alle in einer Linie!", size=50, italic=True, anchor="mm")


@szene("09-3")
def k09_3(s):
    s.paper(200, 60, 1200, 880, gray=252)
    s.text(800, 130, "GEZEITEN – ROCKY BEACH", size=48, bold=True, anchor="mm")
    rows = [("Mi", "21:52", "+0,6"), ("Do", "22:31", "+0,3"), ("Fr", "23:05", "-0,1"), ("Sa", "23:38", "-0,4 *"), ("So", "00:12", "-0,2")]
    for i, (d, t, h) in enumerate(rows):
        y = 280 + i * 120
        s.line(260, y + 50, 1340, y + 50, w=2, ink=150, passes=1)
        s.text(330, y, d, size=50, italic=True)
        s.text(700, y, t, size=50, italic=True)
        s.text(1050, y, h, size=50, italic=True)
    s.ell(800, 650, 560, 70, w=6)
    s.text(800, 900, "* außergewöhnlich niedriger Wasserstand", size=34, italic=True, anchor="mm")


@szene("09-4")
def k09_4(s):
    s.fill([(100, 60), (1500, 60), (1500, 940), (100, 940)], 238)
    s.rect(100, 60, 1400, 880, w=5)
    for x in range(160, 520, 70):
        s.curve((x, 640), (x + 35, 610), (x + 70, 640), w=3, ink=100)
    s.poly([(150, 600), (500, 600), (600, 560), (800, 560)], w=4, ink=100)
    s.poly([(150, 720), (500, 720), (620, 700), (800, 700)], w=4, ink=100)
    for x in range(640, 720, 16):
        s.line(x, 565, x, 698, w=3, ink=100)
    s.ell(1000, 620, 210, 120, w=4, ink=100)
    s.line(1150, 530, 1150, 170, w=3, ink=100)
    s.line(1190, 530, 1190, 170, w=3, ink=100)
    for y in range(520, 180, -30):
        s.line(1150, y, 1190, y, w=2, ink=100, passes=1)
    s.line(1090, 700, 1200, 700, w=3, ink=100)
    s.key(1260, 105, 0.35, angle=0)
    s.text(1300, 130, "7", size=60, bold=True, ink=90)
    s.text(300, 820, "(blasse Bleistiftskizze im Buchdeckel)", size=34, italic=True, ink=110)


@szene("09-5")
def k09_5(s):
    s.fill([(200, 100), (1400, 100), (1400, 700), (200, 700)], 240)
    s.rect(200, 100, 1200, 600, w=5)
    win = [(600, 220), (1000, 200), (1010, 430), (610, 440)]
    s.fill(win, 90)
    s.poly(win, closed=True, w=5)
    s.poly([(1000, 200), (1150, 160), (1160, 380), (1010, 430)], closed=True, w=4)
    s.fill([(0, 700), (1600, 700), (1600, 1000), (0, 1000)], 200)
    s.line(0, 700, 1600, 700, w=4)
    s.flashlight(400, 820, 0.01)
    s.line(250, 860, 450, 800, w=8)
    s.poly([(450, 800), (520, 780), (525, 795), (455, 815)], closed=True, w=4)
    sole = s.ell_pts(950, 860, 85, 150, 0, 360)
    s.fill(sole, 150)
    s.poly(sole, w=4)
    for i in range(7):
        s.line(880, 740 + i * 34, 1020, 740 + i * 34, w=5, ink=60, passes=1)
    s.frame()


# ======================================================================= Kapitel 10
@szene("10-1")
def k10_1(s):
    s.fill([(100, 700), (1500, 700), (1400, 900), (200, 900)], 225)
    s.poly([(100, 700), (1500, 700), (1400, 900), (200, 900)], closed=True, w=4)
    s.rect(350, 330, 600, 370, w=5)
    for i in range(6):
        s.line(350, 380 + i * 55, 950, 380 + i * 55, w=2, ink=120, passes=1)
    for i in range(1, 8):
        s.line(350 + i * 75, 330, 350 + i * 75, 700, w=2, ink=120, passes=1)
    s.fill_ell(700, 790, 200, 50, 160)
    s.ell(700, 790, 200, 50, w=4)
    s.ell(1180, 480, 140, 40, w=4)
    s.line(1040, 480, 1040, 700, w=4)
    s.line(1320, 480, 1320, 700, w=4)
    s.ell(1180, 700, 140, 40, 0, 180, w=4)
    s.text(1180, 400, "Sky-Bar", size=40, italic=True, anchor="mm")
    s.palm(250, 760, 200)
    s.palm(1000, 820, 160)
    s.frame()


@szene("10-2")
def k10_2(s):
    s.fill([(250, 60), (1350, 60), (1350, 940), (250, 940)], 248)
    s.poly([(250, 60), (1350, 60), (1350, 940), (250, 940)], closed=True, w=4)
    s.text(800, 120, "ROCKY BEACH GAZETTE", size=44, bold=True, anchor="mm")
    s.line(290, 160, 1310, 160, w=3)
    s.text(800, 220, "STÜRMISCHE STADTRATSSITZUNG", size=48, bold=True, anchor="mm")
    s.text(800, 280, "ZUM HOTELPROJEKT", size=48, bold=True, anchor="mm")
    s.rect(300, 330, 560, 400, w=4)
    s.malone(580, 720, 330, arms=(200, -20))
    s.rect(500, 560, 160, 160, w=4)
    for x in (360, 780):
        s.line(x, 720, x, 520, w=4)
        s.rect(x - 50, 470, 100, 60, w=3)
    for i in range(14):
        y = 350 + i * 40
        s.line(900, y, 1300, y, w=3, ink=140, passes=1)
    for i in range(4):
        y = 770 + i * 40
        s.line(300, y, 1300, y, w=3, ink=140, passes=1)


@szene("10-3")
def k10_3(s):
    s.rect(900, 100, 600, 450, w=6)
    s.sea(350, x0=905, x1=1495)
    s.line(1200, 100, 1200, 550, w=5)
    s.malone(500, 820, 560, arms=(180, -40), face=1, seated=True)
    s.table(150, 1000, 900, h=320)
    s.paper(700, 600, 250, 60, gray=250)
    s.rect(1000, 700, 260, 300, w=4)
    s.rect(1050, 750, 160, 110, w=3)
    s.frame()


@szene("10-4")
def k10_4(s):
    s.sea(450)
    s.fill([(0, 600), (1600, 580), (1600, 1000), (0, 1000)], 238)
    s.line(0, 600, 1600, 580, w=3)
    s.person(1250, 640, 260, hat="wool", arms=(60, 50))
    s.line(1300, 560, 1420, 640, w=3)
    s.ell(1440, 645, 35, 12, w=3)
    s.fill([(300, 760), (900, 760), (900, 790), (300, 790)], 160)
    s.rect(300, 700, 600, 30, w=4)
    s.rect(300, 760, 600, 30, w=4)
    for x in (340, 860):
        s.line(x, 790, x, 900, w=6)
    s.justus(600, 900, 420, arms=(90, 140), seated=True)
    s.text(700, 300, "?", size=120, bold=True)
    s.text(800, 250, "?", size=80, bold=True)
    s.frame()


@szene("10-5")
def k10_5(s):
    s.line(0, 880, 1600, 880, w=3)
    s.house(80, 700, 300, 380, windows=2)
    s.house(1220, 700, 320, 400, windows=2)
    s.line(0, 700, 1600, 700, w=3)
    for i, x in enumerate((350, 750, 1100)):
        s.bike(x, 960, 1.3)
        fn = [s.justus, s.peter, s.bob][i]
        fn(x + 90, 870, 300, arms=(-10, -20), legs=(-40, 50), face=1)
    for y in (760, 820, 900):
        s.line(80, y, 280, y, w=3, ink=120, passes=1)
    s.frame()


# ======================================================================= Kapitel 11
@szene("11-1")
def k11_1(s):
    s.rect(0, 100, 600, 700, w=4)
    for i in range(10):
        s.line(0, 140 + i * 65, 600, 140 + i * 65, w=2, ink=150, passes=1)
    s.car_wagon(950, 920, 2.2, left_light=False, right_light=False)
    lx = 950 + 300 * 2.2 * 0.43
    s.fill([(lx - 50, 920 - 200 * 2.2 * 0.6), (lx + 50, 920 - 200 * 2.2 * 0.6), (lx + 50, 920 - 200 * 2.2 * 0.6 + 100), (lx - 50, 920 - 200 * 2.2 * 0.6 + 100)], 110)
    s.line(lx - 60, 920 - 200 * 2.2 * 0.6 + 20, lx + 60, 920 - 200 * 2.2 * 0.6 + 80, w=10, ink=80)
    s.text(lx + 150, 520, "Klebeband!", size=40, italic=True)
    s.line(0, 930, 1600, 930, w=3)
    s.frame()


@szene("11-2")
def k11_2(s):
    s.fill([(0, 300), (1600, 300), (1600, 1000), (0, 1000)], 215)
    s.fill([(150, 380), (1450, 380), (1450, 940), (150, 940)], 180)
    s.rect(150, 380, 1300, 560, w=4)
    s.paper(220, 450, 420, 420, gray=250)
    s.paper(240, 430, 420, 420, gray=252)
    s.line(700, 800, 1050, 500, w=12)
    s.poly([(1050, 500), (1110, 450), (1080, 520)], closed=True, w=4)
    bottle = [(1150, 800), (1350, 800), (1350, 600), (1300, 560), (1300, 520), (1200, 520), (1200, 560), (1150, 600)]
    s.fill(bottle, 235)
    s.fill([(1155, 800), (1345, 800), (1345, 660), (1155, 660)], 90)
    s.poly(bottle, closed=True, w=4)
    s.paper(1180, 680, 140, 60, gray=250)
    s.text(1250, 710, "Sepia", size=28, italic=True, anchor="mm")
    s.rect(750, 140, 400, 240, w=4)
    s.text(950, 200, "Handschuhe", size=36, italic=True, anchor="mm")
    s.glove(900, 300, 0.6, angle=90)
    s.glove(1010, 300, 0.6, angle=90)
    s.frame()


@szene("11-3")
def k11_3(s):
    s.fill([(80, 80), (1520, 80), (1520, 920), (80, 920)], 236)
    s.rect(80, 80, 1440, 840, w=5)
    s.text(800, 140, "Pelikanspitze – 1869", size=44, italic=True, anchor="mm")
    land = [(80, 920), (80, 500), (600, 480), (900, 400), (1250, 330), (1330, 380), (1200, 470), (950, 560), (850, 920)]
    s.fill(land, 205)
    s.poly(land, closed=True, w=4)
    s.hatch(land, spacing=20, gray=170)
    for x in range(900, 1500, 90):
        for y in range(600, 900, 90):
            s.curve((x, y), (x + 20, y - 10), (x + 40, y), w=2, ink=130, passes=1)
    s.circle(1230, 360, 15, w=4)
    s.ell(1230, 300, 160, 80, w=4, ink=60)
    s.text(1240, 200, "Pelikanmaul – nur bei Springebbe", size=34, italic=True, ink=60, anchor="mm")
    s.text(1240, 245, "7 Schritte N ?", size=34, italic=True, ink=60, anchor="mm")
    s.line(1100, 600, 1220, 380, w=4, ink=60)


@szene("11-4")
def k11_4(s):
    s.hatch_rect(0, 0, 1600, 1000, spacing=18, angle=30, gray=190)
    s.line(0, 900, 1600, 900, w=3)
    s.crate(80, 900, 420, 300, "RESTAURIERUNG", size=32)
    s.crate(120, 600, 360, 230, "RESTAURIERUNG", size=28)
    s.crate(1100, 900, 420, 320, "RESTAURIERUNG", size=32)
    box = [(560, 900), (1040, 900), (1040, 620), (560, 620)]
    s.fill(box, 228)
    s.poly(box, closed=True, w=4)
    s.poly([(560, 620), (610, 560), (1090, 560), (1040, 620)], closed=True, w=4)
    s.poly([(620, 680), (800, 450), (980, 680)], closed=True, w=4)
    s.ell(800, 680, 180, 50, 180, 360, w=4)
    s.circle(800, 470, 16, w=4)
    s.fill_ell(800, 470, 7, 7, 60)
    s.paper(1180, 520, 240, 60, gray=252)
    s.text(1300, 550, "Galerie, L.A.", size=28, italic=True, anchor="mm")
    s.frame()


@szene("11-5")
def k11_5(s):
    s.rect(900, 120, 600, 520, w=5)
    s.fill([(1000, 230), (1400, 230), (1400, 520), (1000, 520)], 150)
    for x in range(1000, 1410, 80):
        s.line(x, 230, x, 520, w=5)
    s.person(1200, 640, 420, hair="bald", beard=True, glasses=True, arms=(250, 80), body_gray=100)
    s.fill([(1000, 520), (1400, 520), (1400, 640), (1000, 640)], 245)
    s.rect(1000, 230, 400, 290, w=5)
    s.fill([(0, 450), (850, 450), (850, 1000), (0, 1000)], 220)
    for x in range(0, 860, 120):
        s.rect(x, 450, 120, 550, w=4)
    for x, fn, h in ((160, s.peter, 460), (380, s.justus, 420), (600, s.bob, 380)):
        s.fill_ell(x, 470 - 0, 50, 50, 252)
        s.circle(x, 470, 50, w=4)
        s.circle(x + 55, 470, 14, w=3)
    s.text(1200, 80, "„Morgen Abend. Halb elf ...“", size=40, italic=True, anchor="mm")
    s.frame()


# ======================================================================= Kapitel 12
@szene("12-1")
def k12_1(s):
    s.rect(1150, 100, 350, 300, w=4)
    s.text(1325, 250, "POLIZEI", size=50, bold=True, anchor="mm")
    s.reynolds(800, 820, 560, arms=(80, 100), seated=False)
    s.table(200, 1000, 1200, h=330)
    for i, (x, a) in enumerate(((400, -8), (620, 5), (840, -3), (1050, 8))):
        pts = [(x, 640), (x + 180, 640 + a), (x + 180 + a * 0.2, 760 + a), (x + a * 0.2, 760)]
        s.fill(pts, 250)
        s.poly(pts, closed=True, w=3)
        s.rect(x + 20, 655, 140, 90, w=2, ink=120)
    s.frame()


@szene("12-2")
def k12_2(s):
    s.sea(650)
    s.cliff([(700, 650), (900, 560), (1200, 540), (1600, 560)], bottom=1000)
    s.lighthouse(1200, 545, 380)
    pts = []
    for i in range(12):
        pts.append((i * 90, 380 + s.r.uniform(-40, 40)))
    pts += [(1000, 520), (1000, 1000), (0, 1000)]
    s.fill(pts, 228)
    for i in range(10):
        s.cloud(80 + i * 100, 400 + s.r.uniform(-30, 30), 0.6)
    s.fog(380, 1000, n=50, ink=170)
    s.text(1300, 120, "Nebel zieht auf", size=44, italic=True, anchor="mm")
    s.frame()


@szene("12-3")
def k12_3(s):
    s.fill([(150, 500), (1450, 500), (1450, 760), (150, 760)], 225)
    s.rect(150, 500, 1300, 260, w=5)
    s.line(150, 760, 150, 900, w=6)
    s.line(1450, 760, 1450, 900, w=6)
    s.rect(130, 300, 60, 600, w=5)
    s.fill_ell(400, 470, 220, 70, 250)
    s.ell(400, 470, 220, 70, w=4)
    s.paper(500, 400, 260, 140, gray=252)
    s.text(630, 470, "Liebe Tante ...", size=30, italic=True, anchor="mm")
    s.curve((700, 520), (1100, 380), (1450, 500), w=4)
    for k in range(4):
        s.ell(1200, 900, 160 - k * 30, 50 - k * 10, w=4)
    s.text(1200, 980, "das Seil", size=30, italic=True, anchor="mm")
    s.frame()


@szene("12-4")
def k12_4(s):
    s.fog(0, 300, n=20, ink=190)
    cliffp = [(0, 0), (1600, 0), (1600, 650), (1200, 640), (1000, 700), (600, 690), (0, 640)]
    s.fill(cliffp, 200)
    s.hatch(cliffp, spacing=22, angle=75, gray=150)
    mouth = [(560, 700), (640, 380), (760, 270), (880, 380), (980, 700)]
    s.fill(mouth, 30)
    s.poly(mouth, w=6)
    s.poly([(520, 700), (560, 640), (640, 690)], closed=True, w=4)
    s.poly([(1020, 700), (980, 640), (900, 690)], closed=True, w=4)
    s.fill_ell(770, 560, 50, 70, 200)
    s.fill([(0, 700), (1600, 700), (1600, 1000), (0, 1000)], 238)
    s.line(0, 700, 1600, 700, w=4)
    s.rocks(150, 820, 1.2, n=3)
    s.rocks(1150, 840, 1.0, n=3)
    for cx, cy in ((500, 900), (1000, 930)):
        s.ell(cx, cy, 120, 30, w=3)
    s.dinghy(650, 820, 1.2)
    s.frame()


@szene("12-5")
def k12_5(s):
    mouth = [(300, 1000), (450, 300), (700, 120), (950, 300), (1100, 1000)]
    s.fill([(0, 0), (1600, 0), (1600, 1000)] + mouth[::-1] + [(0, 1000)], 210)
    s.fill(mouth, 50)
    s.poly(mouth, w=6)
    s.sandoval(820, 960, 640, arms=(200, 0), face=-1, headlamp=True)
    s.peter(470, 960, 430, arms=(220, -60), legs=(60, 10), face=1)
    s.line(560, 520, 600, 560, w=5)
    s.text(1350, 180, "„He!“", size=70, italic=True, anchor="mm")
    s.frame()


# ======================================================================= Kapitel 13
@szene("13-1")
def k13_1(s):
    s.fill([(0, 0), (1600, 0), (1600, 1000), (0, 1000)], 200)
    s.hatch_rect(0, 0, 1600, 1000, spacing=22, angle=70, gray=160)
    mouth = [(800, 1000), (900, 300), (1150, 150), (1400, 300), (1500, 1000)]
    s.fill(mouth, 40)
    s.poly(mouth, w=6)
    s.fill_ell(1150, 550, 300, 300, 235)
    s.price(1150, 960, 600, arms=(-60, 90), face=-1, hat="wool")
    s.lantern(1020, 440, 0.9, lit=True)
    s.justus(250, 960, 400, face=1)
    s.peter(430, 960, 440, face=1)
    s.bob(600, 960, 360, face=1)
    s.frame()


@szene("13-2")
def k13_2(s):
    s.fill([(0, 0), (1600, 0), (1600, 1000), (0, 1000)], 120)
    tunnel = [(150, 1000), (250, 250), (800, 120), (1350, 250), (1450, 1000)]
    s.fill(tunnel, 210)
    s.poly(tunnel, w=5)
    for i in range(30):
        x, y = s.r.uniform(160, 1440), s.r.uniform(150, 900)
        s.ell(x, y, 14, 8, w=2, ink=90, passes=1)
    s.grate(380, 950, 840, 700, n=9)
    for k in range(5):
        s.ell(560 + k * 26, 960 + (k % 2) * 6, 16, 10, w=3, passes=1)
    s.line(700, 975, 900, 940, w=10)
    s.line(700, 975, 905, 990, w=10)
    s.poly([(640, 970), (700, 950), (705, 995)], closed=True, w=4)
    s.frame()


@szene("13-3")
def k13_3(s):
    s.fill([(0, 0), (1600, 0), (1600, 1000), (0, 1000)], 170)
    box = [(350, 900), (1150, 900), (1150, 520), (350, 520)]
    s.fill(box, 120)
    s.poly(box, closed=True, w=5)
    s.fill([(360, 520), (1140, 520), (1100, 560), (400, 560)], 70)
    lid = [(350, 520), (1150, 520), (1250, 220), (450, 220)]
    s.fill(lid, 150)
    s.poly(lid, closed=True, w=5)
    s.poly([(780, 300), (740, 270), (720, 320), (780, 400), (840, 320), (820, 270)], closed=True, w=4)
    s.text(780, 340, "E.H.", size=28, bold=True, anchor="mm")
    for i in range(14):
        x, y = s.r.uniform(420, 1080), s.r.uniform(570, 650)
        s.fill_ell(x, y, 40, 26, 210)
        s.ell(x, y, 40, 26, w=3)
    for i in range(5):
        x, y = s.r.uniform(150, 1500), s.r.uniform(920, 980)
        s.fill_ell(x, y, 35, 22, 210)
        s.ell(x, y, 35, 22, w=3)
    s.paper(1150, 560, 380, 300, gray=250, lines=["Wer aus Gier", "hierherkommt,", "der findet", "Steine."], size=40)
    s.frame()


@szene("13-4")
def k13_4(s):
    s.fill([(0, 0), (1600, 0), (1600, 1000), (0, 1000)], 90)
    s.fill_ell(1250, 500, 380, 420, 220)
    s.justus(250, 960, 400, face=1, arms=(-70, -60))
    s.peter(470, 960, 440, face=1, arms=(-80, -40))
    s.bob(680, 960, 360, face=1)
    s.grate(130, 980, 800, 780, n=9, chain=True)
    s.price(1150, 960, 600, arms=(160, 80), face=-1, hat="wool")
    s.lantern(1380, 700, 0.9, lit=True)
    s.frame()


@szene("13-5")
def k13_5(s):
    s.fill([(0, 0), (1600, 0), (1600, 1000), (0, 1000)], 45)
    s.fill_ell(800, 600, 260, 200, 150)
    s.fill_ell(800, 600, 120, 90, 230)
    s.grate(400, 800, 800, 520, n=8)
    for i in range(6):
        y = 820 + i * 30
        x = 300 + (i % 2) * 40
        while x < 1300:
            s.curve((x, y), (x + 40, y - 18), (x + 80, y), w=4, ink=230, passes=1)
            x += 110
    s.fill_ell(800, 600, 10, 10, 255)
    s.text(800, 120, "Die Flut kommt!", size=56, italic=True, ink=240, anchor="mm")
    s.frame()


# ======================================================================= Kapitel 14
@szene("14-1")
def k14_1(s):
    s.fill([(0, 0), (1600, 0), (1600, 1000), (0, 1000)], 60)
    s.fill_ell(900, 500, 520, 430, 200)
    s.fill([(600, 1000), (600, 0), (900, 0), (900, 1000)], 30)
    s.ladder_rungs(750, 600, 30, w=120, gap=80)
    ledge = [(380, 620), (1250, 620), (1250, 680), (380, 680)]
    s.fill(ledge, 160)
    s.poly(ledge, closed=True, w=5)
    s.peter(750, 620, 440, arms=(-80, -100))
    s.justus(1150, 1000, 380, arms=(-70, 60), face=-1)
    s.fill_ell(1180, 755, 12, 12, 255)
    s.beams(1180, 755, length=400, spread=12, dirs=(225,), gray=235)
    s.fill([(0, 900), (1600, 900), (1600, 1000), (0, 1000)], 120)
    for x in range(0, 1600, 120):
        s.curve((x, 910), (x + 40, 895), (x + 80, 910), w=3, ink=220, passes=1)
    s.frame()


@szene("14-2", 1000, 1300)
def k14_2(s):
    s.fill([(0, 0), (1000, 0), (1000, 1300), (0, 1300)], 70)
    s.fill([(300, 0), (700, 0), (720, 1300), (280, 1300)], 200)
    s.poly([(300, 0), (280, 1300)], w=5)
    s.poly([(700, 0), (720, 1300)], w=5)
    s.ladder_rungs(500, 1280, 0, w=200, gap=70)
    s.peter(500, 450, 380, arms=(-60, -110))
    s.bob(500, 830, 340, arms=(-70, -110))
    s.justus(500, 1260, 360, arms=(-70, -110))
    s.curve((470, 140), (420, 400), (500, 520), w=4, ink=230)
    s.fill([(280, 1230), (720, 1230), (720, 1300), (280, 1300)], 140)
    for x in range(290, 720, 70):
        s.curve((x, 1240), (x + 30, 1225), (x + 60, 1240), w=3, ink=230, passes=1)
    s.frame()


@szene("14-3")
def k14_3(s):
    s.fill([(0, 0), (1600, 0), (1600, 1000), (0, 1000)], 70)
    s.fill_ell(800, 420, 560, 330, 160)
    s.ell(800, 420, 560, 330, w=6)
    for a in range(0, 360, 20):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        s.circle(800 + ca * 520, 420 + sa * 300, 10, w=3, passes=1)
    s.fill_ell(800, 420, 60, 60, 230)
    s.circle(800, 420, 60, w=5)
    s.fill([(790, 390), (810, 390), (815, 460), (785, 460)], 30)
    s.fill_ell(800, 395, 18, 18, 30)
    s.line(800, 250, 800, 330, w=5)
    s.line(770, 275, 830, 275, w=5)
    s.curve((760, 310), (800, 340), (840, 310), w=5)
    s.text(950, 400, "7", size=90, bold=True)
    s.key(800, 560, 1.1, angle=180)
    s.poly([(700, 1000), (760, 860), (790, 830)], w=6, ink=230)
    s.poly([(900, 1000), (840, 860), (810, 830)], w=6, ink=230)
    s.frame()


@szene("14-4")
def k14_4(s):
    s.fill([(0, 0), (1600, 0), (1600, 1000), (0, 1000)], 215)
    floor = [(0, 650), (1600, 650), (1600, 1000), (0, 1000)]
    s.fill(floor, 235)
    s.line(0, 650, 1600, 650, w=4)
    for i in range(5):
        s.line(0, 700 + i * 60, 1600, 700 + i * 60, w=2, ink=170, passes=1)
    s.fill_ell(800, 800, 260, 80, 40)
    s.ell(800, 800, 260, 80, w=5)
    lid = [(1060, 800), (1200, 500), (1380, 520), (1300, 830)]
    s.fill(lid, 150)
    s.poly(lid, closed=True, w=5)
    s.peter(800, 870, 470, arms=(-120, -40))
    s.fill(s.ell_pts(800, 800, 258, 78, 0, 180), 40)
    s.ell(800, 800, 260, 80, 0, 180, w=5)
    s.crate(1350, 960, 200, 120)
    s.poly([(150, 900), (300, 840), (420, 930), (230, 980)], closed=True, w=4)
    for i in range(8):
        s.line(s.r.uniform(100, 600), s.r.uniform(860, 990), s.r.uniform(100, 600), s.r.uniform(860, 990), w=3, passes=1)
    s.spiral_stairs(300, 640, 50, r=200, turns=2)
    s.frame()


@szene("14-5")
def k14_5(s):
    s.fill([(0, 0), (1600, 0), (1600, 1000), (0, 1000)], 225)
    s.lighthouse(1350, 950, 900)
    s.bellframe(700, 900, 1.7)
    s.peter(520, 950, 440, arms=(-45, -75), face=1)
    s.justus(950, 960, 400, face=-1)
    s.bob(1120, 960, 360, face=-1)
    for k in range(4):
        s.ell(700, 500, 360 + k * 110, 280 + k * 90, -70, -20, w=4, ink=60)
        s.ell(700, 500, 360 + k * 110, 280 + k * 90, 200, 250, w=4, ink=60)
    s.fog(0, 1000, n=60, ink=170)
    s.text(350, 120, "S – O – S", size=70, bold=True, anchor="mm")
    s.frame()


# ======================================================================= Kapitel 15
@szene("15-1")
def k15_1(s):
    s.fill([(0, 0), (1600, 0), (1600, 1000), (0, 1000)], 215)
    s.fog(0, 1000, n=40, ink=180)
    s.car_side(850, 860, 1.5, kind="wagon", gray=245)
    s.rect(1150, 590, 120, 40, w=4)
    s.fill([(1170, 560), (1250, 560), (1250, 590), (1170, 590)], 90)
    for a in (-150, -120, -90, -60, -30):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        s.line(1210 + ca * 60, 560 + sa * 60, 1210 + ca * 120, 560 + sa * 120, w=4)
    s.text(1110, 790, "POLIZEI", size=40, bold=True, anchor="mm")
    for x, fn, h in ((180, s.justus, 380), (360, s.peter, 420), (540, s.bob, 340)):
        fn(x, 940, h)
        hh = h * 0.79
        s.fill([(x - 90, 940 - hh), (x + 90, 940 - hh), (x + 110, 940 - 60), (x - 110, 940 - 60)], 165)
        s.poly([(x - 90, 940 - hh), (x + 90, 940 - hh), (x + 110, 940 - 60), (x - 110, 940 - 60)], closed=True, w=4)
        s.hatch([(x - 90, 940 - hh), (x + 90, 940 - hh), (x + 110, 940 - 60), (x - 110, 940 - 60)], spacing=24, angle=0, gray=120)
    s.reynolds(720, 950, 560, arms=(160, 80), face=-1)
    s.frame()


@szene("15-2")
def k15_2(s):
    s.hatch_rect(0, 0, 1600, 1000, spacing=14, angle=20, gray=150)
    s.fill([(0, 600), (1600, 600), (1600, 1000), (0, 1000)], 110)
    s.line(0, 600, 1600, 600, w=4)
    s.beams(450, 470, length=900, spread=6, dirs=(-3,), gray=245)
    s.boat_fishing(80, 660, 0.9, name="SEESCHWALBE")
    s.motorboat(1050, 660, 0.9)
    s.text(1250, 480, "Black Marlin", size=36, italic=True, ink=30, anchor="mm")
    s.frame()


@szene("15-3")
def k15_3(s):
    s.line(0, 920, 1600, 920, w=3)
    s.fill([(100, 620), (1500, 620), (1560, 700), (40, 700)], 245)
    s.poly([(100, 620), (1500, 620), (1560, 700), (40, 700)], closed=True, w=5)
    for lx in (80, 1520):
        s.line(lx, 700, lx, 920, w=6)
    figs = [(s.titus, 200, 520), (s.gloria, 390, 480), (s.hank, 600, 520), (s.reynolds, 1000, 540), (s.person, 1200, 480), (s.peter, 1380, 420)]
    for fn, x, h in figs:
        if fn is s.person:
            fn(x, 690, h, hair="bun", skirt=True)
        else:
            fn(x, 690, h)
    s.justus(800, 690, 400, arms=(220, -40))
    for x in (300, 700, 1100):
        s.ell(x, 640, 80, 20, w=3)
        s.poly([(x - 60, 640), (x, 600), (x + 60, 640)], w=3)
    s.bob(250, 1000, 300, face=1)
    s.frame()


@szene("15-4")
def k15_4(s):
    s.line(200, 40, 1400, 40, w=10)
    s.bell(800, 120, 520, dark=True)
    band = [(400, 760), (1200, 760), (1240, 830), (360, 830)]
    s.fill(band, 252)
    s.poly(band, closed=True, w=3)
    s.text(800, 797, "ESPERANZA · MAZATLÁN · 1867", size=40, bold=True, anchor="mm")
    for i in range(6):
        s.line(420 + i * 120, 700, 400 + i * 120, 750, w=2, ink=170, passes=1)
    s.poly([(1550, 950), (1300, 880), (1230, 840)], w=6)
    s.fill([(1200, 820), (1260, 800), (1280, 850), (1220, 870)], 200)
    s.frame()


@szene("15-5")
def k15_5(s):
    s.sea(760)
    for a in range(200, 340, 18):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        s.line(250 + ca * 140, 300 + sa * 140, 250 + ca * 260, 300 + sa * 260, w=4, ink=110)
    s.circle(250, 300, 110, w=4)
    s.cliff([(500, 800), (700, 720), (1100, 700), (1600, 710)], bottom=1000)
    s.lighthouse(1300, 705, 600)
    s.bellframe(900, 710, 0.9)
    s.justus(780, 710, 200)
    s.peter(1010, 710, 220)
    s.bob(1070, 710, 180)
    s.gloria(700, 710, 230)
    s.hank(600, 710, 240)
    s.fog(500, 1000, n=20, ink=200)
    s.frame()


def render(names=None, outdir="bilder"):
    os.makedirs(outdir, exist_ok=True)
    for i, (name, (fn, w, h)) in enumerate(SZENEN.items()):
        if names and name not in names:
            continue
        s = Sk(w, h, seed=1000 + i)
        fn(s)
        s.save(os.path.join(outdir, name + ".png"))
    return len(SZENEN)


if __name__ == "__main__":
    n = render(sys.argv[1:] or None)
    print("Szenen definiert:", n)

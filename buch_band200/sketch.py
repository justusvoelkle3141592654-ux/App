"""Kleine Bibliothek fuer handgezeichnet wirkende Schwarz-Weiss-Skizzen (Pillow)."""
import math
import random

from PIL import Image, ImageDraw, ImageFont

FONT_DIR = "/usr/share/fonts/truetype/liberation/"


def bez(p0, p1, p2, n=20):
    """Quadratische Bezierkurve als Punktliste."""
    out = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        out.append((x, y))
    return out


class Sk:
    def __init__(self, w=1600, h=1000, seed=1):
        self.w, self.h = w, h
        self.img = Image.new("L", (w, h), 255)
        self.d = ImageDraw.Draw(self.img)
        self.r = random.Random(seed)
        self.pen = 4
        self.ink = 35

    # ------------------------------------------------------------ Grundstriche
    def _wobble(self, pts, amp):
        dense = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            L = math.hypot(x1 - x0, y1 - y0)
            n = max(1, int(L / 22))
            for i in range(n):
                t = i / n
                dense.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
        dense.append(pts[-1])
        ox = oy = 0.0
        out = []
        for x, y in dense:
            ox = ox * 0.7 + self.r.uniform(-amp, amp) * 0.55
            oy = oy * 0.7 + self.r.uniform(-amp, amp) * 0.55
            out.append((x + ox, y + oy))
        return out

    def poly(self, pts, closed=False, w=None, ink=None, amp=2.2, passes=2):
        pts = [tuple(p) for p in pts]
        if closed:
            pts = pts + [pts[0]]
        w = w or self.pen
        ink = self.ink if ink is None else ink
        for k in range(passes):
            q = self._wobble(pts, amp * (1 + 0.4 * k))
            # Strich etwas ueberstehen lassen (Skizzencharakter)
            if len(q) > 1 and k == 0:
                (ax, ay), (bx, by) = q[0], q[1]
                q.insert(0, (ax - (bx - ax) * 0.25, ay - (by - ay) * 0.25))
            self.d.line(q, fill=min(255, ink + 45 * k), width=max(1, w - k), joint="curve")

    def line(self, x0, y0, x1, y1, **kw):
        self.poly([(x0, y0), (x1, y1)], **kw)

    def curve(self, p0, p1, p2, **kw):
        self.poly(bez(p0, p1, p2), **kw)

    def rect(self, x, y, rw, rh, **kw):
        self.poly([(x, y), (x + rw, y), (x + rw, y + rh), (x, y + rh)], closed=True, **kw)

    def ell_pts(self, cx, cy, rx, ry, a0=0, a1=360, n=None):
        n = n or max(16, int((rx + ry) / 6))
        pts = []
        for i in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n)
            pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
        return pts

    def ell(self, cx, cy, rx, ry, a0=0, a1=360, **kw):
        self.poly(self.ell_pts(cx, cy, rx, ry, a0, a1), **kw)

    def circle(self, cx, cy, r, **kw):
        self.ell(cx, cy, r, r, **kw)

    # ------------------------------------------------------------ Flaechen
    def fill(self, pts, gray=225):
        self.d.polygon([tuple(p) for p in pts], fill=gray)

    def fill_ell(self, cx, cy, rx, ry, gray=225):
        self.d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=gray)

    def hatch(self, pts, spacing=14, angle=45, gray=110, w=2):
        """Schraffur innerhalb eines Polygons."""
        mask = Image.new("L", (self.w, self.h), 0)
        ImageDraw.Draw(mask).polygon([tuple(p) for p in pts], fill=255)
        layer = Image.new("L", (self.w, self.h), 255)
        ld = ImageDraw.Draw(layer)
        a = math.radians(angle)
        dx, dy = math.cos(a), math.sin(a)
        nx, ny = -dy, dx
        diag = math.hypot(self.w, self.h)
        cx, cy = self.w / 2, self.h / 2
        t = -diag
        while t < diag:
            px, py = cx + nx * t, cy + ny * t
            p0 = (px - dx * diag, py - dy * diag)
            p1 = (px + dx * diag, py + dy * diag)
            j = self.r.uniform(-2, 2)
            ld.line([(p0[0] + j, p0[1]), (p1[0] - j, p1[1])], fill=gray, width=w)
            t += spacing * self.r.uniform(0.85, 1.15)
        self.img.paste(layer, (0, 0), mask)

    def hatch_rect(self, x, y, w, h, **kw):
        self.hatch([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], **kw)

    def scribble(self, cx, cy, rx, ry, n=10, ink=60, w=2):
        """Kritzel-Schattierung."""
        pts = []
        for _ in range(n):
            pts.append((cx + self.r.uniform(-rx, rx), cy + self.r.uniform(-ry, ry)))
        self.poly(pts, w=w, ink=ink, passes=1)

    def text(self, x, y, s, size=40, italic=False, bold=False, ink=30, anchor="la"):
        name = "LiberationSerif-" + ("BoldItalic" if bold and italic else "Bold" if bold else "Italic" if italic else "Regular") + ".ttf"
        f = ImageFont.truetype(FONT_DIR + name, size)
        self.d.text((x, y), s, fill=ink, font=f, anchor=anchor)

    def frame(self):
        """Lockerer Skizzenrahmen."""
        m = 10
        self.rect(m, m, self.w - 2 * m, self.h - 2 * m, w=3, ink=70, amp=3, passes=1)

    def save(self, path):
        self.img.save(path, optimize=True)

    # ============================================================ Motive
    def sea(self, y, x0=0, x1=None, waves=True, gray=None):
        x1 = self.w if x1 is None else x1
        if gray:
            self.fill([(x0, y), (x1, y), (x1, self.h), (x0, self.h)], gray)
        self.line(x0, y, x1, y, w=3)
        if waves:
            for row in range(1, 6):
                yy = y + row * (self.h - y) / 6
                x = x0 + self.r.uniform(0, 80)
                while x < x1 - 60:
                    L = self.r.uniform(40, 90)
                    self.curve((x, yy), (x + L / 2, yy - 10), (x + L, yy), w=2, ink=90, passes=1)
                    x += L + self.r.uniform(40, 140)

    def waves_big(self, x0, x1, y, amp=40, n=5):
        step = (x1 - x0) / n
        for i in range(n):
            a = x0 + i * step
            self.curve((a, y), (a + step * 0.45, y - amp * 2), (a + step * 0.7, y - amp * 0.6), w=4)
            self.curve((a + step * 0.7, y - amp * 0.6), (a + step * 0.85, y + amp * 0.2), (a + step, y), w=4)

    def rain(self, n=120, ink=150, slant=0.3):
        for _ in range(n):
            x = self.r.uniform(0, self.w)
            y = self.r.uniform(0, self.h)
            L = self.r.uniform(25, 50)
            self.d.line([(x, y), (x - L * slant, y + L)], fill=ink, width=2)

    def fog(self, y0=0, y1=None, n=40, ink=200):
        y1 = self.h if y1 is None else y1
        for _ in range(n):
            x = self.r.uniform(-100, self.w)
            y = self.r.uniform(y0, y1)
            L = self.r.uniform(150, 450)
            self.curve((x, y), (x + L / 2, y - self.r.uniform(-12, 12)), (x + L, y), w=3, ink=ink, passes=1, amp=4)

    def stars(self, n=30, y1=None):
        y1 = y1 or self.h * 0.4
        for _ in range(n):
            x, y = self.r.uniform(20, self.w - 20), self.r.uniform(20, y1)
            s = self.r.uniform(4, 9)
            self.line(x - s, y, x + s, y, w=2, passes=1)
            self.line(x, y - s, x, y + s, w=2, passes=1)

    def moon(self, cx, cy, r, full=True):
        self.circle(cx, cy, r, w=3)
        if not full:
            self.hatch(self.ell_pts(cx + r * 0.45, cy, r * 0.8, r * 0.95), spacing=10, gray=170)

    def cloud(self, cx, cy, s=1.0, dark=False):
        pts = []
        for i in range(9):
            a = i / 9 * 360
            rr = s * self.r.uniform(55, 85)
            pts += self.ell_pts(cx + math.cos(math.radians(a)) * 80 * s, cy + math.sin(math.radians(a)) * 30 * s, rr, rr * 0.7, a - 90, a + 90, n=10)
        if dark:
            self.fill([(cx - 150 * s, cy - 20 * s), (cx + 150 * s, cy - 20 * s), (cx + 150 * s, cy + 30 * s), (cx - 150 * s, cy + 30 * s)], 170)
        self.ell(cx, cy, 150 * s, 55 * s, w=3)
        self.ell(cx - 60 * s, cy - 35 * s, 70 * s, 45 * s, 180, 360, w=3)
        self.ell(cx + 50 * s, cy - 45 * s, 80 * s, 55 * s, 180, 360, w=3)

    def palm(self, x, y, h=300):
        top = (x + h * 0.15, y - h)
        self.curve((x, y), (x - h * 0.05, y - h * 0.5), top, w=6)
        self.curve((x + 12, y), (x + 8, y - h * 0.5), (top[0] + 12, top[1]), w=3)
        for a in (-160, -120, -60, -20, 20, 200):
            ex = top[0] + math.cos(math.radians(a)) * h * 0.45
            ey = top[1] + math.sin(math.radians(a)) * h * 0.25 + h * 0.12
            mx = (top[0] + ex) / 2
            my = min(top[1], ey) - h * 0.12
            self.curve(top, (mx, my), (ex, ey), w=4)

    def bush(self, x, y, s=1.0):
        for i in range(5):
            self.ell(x + (i - 2) * 35 * s, y - 25 * s - (20 * s if i in (1, 3) else 0), 40 * s, 32 * s, 180, 360, w=3)
        self.line(x - 110 * s, y, x + 110 * s, y, w=3)

    def grass(self, x0, x1, y, n=30, h=30):
        for _ in range(n):
            x = self.r.uniform(x0, x1)
            hh = self.r.uniform(h * 0.5, h)
            self.line(x, y, x + self.r.uniform(-10, 10), y - hh, w=2, passes=1, ink=70)

    def rocks(self, x, y, s=1.0, n=3):
        for i in range(n):
            cx = x + i * 90 * s + self.r.uniform(-20, 20)
            w = self.r.uniform(60, 110) * s
            h = self.r.uniform(40, 80) * s
            pts = [(cx - w / 2, y), (cx - w * 0.4, y - h * 0.7), (cx - w * 0.1, y - h), (cx + w * 0.3, y - h * 0.8), (cx + w / 2, y)]
            self.fill(pts, 215)
            self.poly(pts, w=3)
            self.hatch(pts[2:] + [(cx, y)], spacing=12, gray=140)

    def cliff(self, pts_top, bottom=None, shade=True):
        bottom = bottom or self.h
        poly = list(pts_top) + [(pts_top[-1][0], bottom), (pts_top[0][0], bottom)]
        self.fill(poly, 222)
        self.poly(pts_top, w=4)
        if shade:
            for i in range(len(pts_top) - 1):
                (x0, y0), (x1, y1) = pts_top[i], pts_top[i + 1]
                for k in range(3):
                    yy = max(y0, y1) + 40 + k * 70
                    if yy < bottom - 20:
                        self.line(x0 + 20, yy, x1 - 20, yy + self.r.uniform(-15, 15), w=2, ink=110, passes=1)

    def lighthouse(self, x, y, h, light=False, band=True, door=True):
        """Leuchtturm, x = Mitte, y = Fuss."""
        wb = h * 0.17
        wt = h * 0.11
        top = y - h * 0.78
        body = [(x - wb, y), (x - wt, top), (x + wt, top), (x + wb, y)]
        self.fill(body, 250)
        self.poly(body, closed=True, w=4)
        if band:
            b0, b1 = y - h * 0.48, y - h * 0.36
            def wx(yy):
                t = (y - yy) / (y - top)
                return wb + (wt - wb) * t
            bp = [(x - wx(b1), b1), (x + wx(b1), b1), (x + wx(b0), b0), (x - wx(b0), b0)]
            self.fill(bp, 70)
            self.poly(bp, closed=True, w=3)
        # Galerie
        gy = top
        self.rect(x - wt * 1.35, gy - h * 0.03, wt * 2.7, h * 0.03, w=3)
        for i in range(7):
            xx = x - wt * 1.3 + i * wt * 2.6 / 6
            self.line(xx, gy - h * 0.03, xx, gy - h * 0.07, w=2, passes=1)
        self.line(x - wt * 1.35, gy - h * 0.07, x + wt * 1.35, gy - h * 0.07, w=3)
        # Laterne
        ly0, ly1 = gy - h * 0.03, gy - h * 0.15
        self.rect(x - wt * 0.75, ly1, wt * 1.5, ly0 - ly1, w=3)
        self.line(x, ly1, x, ly0, w=2)
        self.poly([(x - wt * 0.95, ly1), (x, ly1 - h * 0.07), (x + wt * 0.95, ly1)], closed=True, w=3)
        self.line(x, ly1 - h * 0.07, x, ly1 - h * 0.1, w=3)
        if door:
            dw = wb * 0.45
            self.poly([(x - dw / 2, y), (x - dw / 2, y - h * 0.11), (x + dw / 2, y - h * 0.11), (x + dw / 2, y)], w=3)
        for k in (0.62, 0.25):
            self.rect(x - wt * 0.25, y - h * k, wt * 0.5, h * 0.05, w=2)
        return (x, (ly0 + ly1) / 2)

    def beams(self, cx, cy, length=600, spread=8, dirs=(-15, 195), gray=235):
        for a in dirs:
            a1, a2 = math.radians(a - spread), math.radians(a + spread)
            pts = [(cx, cy), (cx + math.cos(a1) * length, cy + math.sin(a1) * length), (cx + math.cos(a2) * length, cy + math.sin(a2) * length)]
            self.fill(pts, gray)
            self.poly(pts[:2], w=2, ink=120, passes=1)
            self.poly([pts[0], pts[2]], w=2, ink=120, passes=1)

    def house(self, x, y, w, h, roof=0.5, door=True, windows=2, boarded=False):
        self.fill([(x, y), (x + w, y), (x + w, y - h), (x, y - h)], 248)
        self.rect(x, y - h, w, h, w=4)
        rp = [(x - w * 0.08, y - h), (x + w / 2, y - h - h * roof), (x + w * 1.08, y - h)]
        self.fill(rp, 200)
        self.poly(rp, closed=True, w=4)
        self.hatch(rp, spacing=16, gray=140)
        if door:
            self.rect(x + w * 0.42, y - h * 0.6, w * 0.16, h * 0.6, w=3)
        for i in range(windows):
            wx = x + w * (0.12 if i == 0 else 0.7)
            self.rect(wx, y - h * 0.75, w * 0.18, h * 0.3, w=3)
            if boarded:
                self.line(wx, y - h * 0.75, wx + w * 0.18, y - h * 0.45, w=3)
                self.line(wx + w * 0.18, y - h * 0.75, wx, y - h * 0.45, w=3)
            else:
                self.line(wx + w * 0.09, y - h * 0.75, wx + w * 0.09, y - h * 0.45, w=2)

    def bellframe(self, x, y, s=1.0, rope=True, scratched=False):
        """Glockenstuhl, x Mitte, y Boden."""
        h = 260 * s
        w = 180 * s
        self.line(x - w / 2, y, x - w / 2, y - h, w=5)
        self.line(x + w / 2, y, x + w / 2, y - h, w=5)
        self.line(x - w / 2 - 15 * s, y - h, x + w / 2 + 15 * s, y - h, w=5)
        self.line(x - w / 2, y - h * 0.3, x - w / 2 + 40 * s, y, w=3)
        self.line(x + w / 2, y - h * 0.3, x + w / 2 - 40 * s, y, w=3)
        roof = [(x - w / 2 - 35 * s, y - h), (x, y - h - 60 * s), (x + w / 2 + 35 * s, y - h)]
        self.fill(roof, 190)
        self.poly(roof, closed=True, w=4)
        self.bell(x, y - h + 20 * s, 60 * s, dark=True, scratched=scratched)
        if rope:
            self.curve((x, y - h + 110 * s), (x + 10 * s, y - h * 0.4), (x + 5 * s, y - h * 0.12), w=2)

    def bell(self, x, ytop, s, dark=True, scratched=False, silver=False):
        pts = [(x - s * 0.35, ytop), (x - s * 0.45, ytop + s * 0.5), (x - s * 0.6, ytop + s * 1.1), (x - s * 0.85, ytop + s * 1.4),
               (x + s * 0.85, ytop + s * 1.4), (x + s * 0.6, ytop + s * 1.1), (x + s * 0.45, ytop + s * 0.5), (x + s * 0.35, ytop)]
        self.fill(pts, 60 if dark else 245)
        self.poly(pts, closed=True, w=4)
        self.line(x, ytop - s * 0.25, x, ytop, w=4)
        self.circle(x, ytop + s * 1.5, s * 0.12, w=3)
        if scratched:
            sp = [(x + s * 0.2, ytop + s * 1.25), (x + s * 0.6, ytop + s * 1.25), (x + s * 0.65, ytop + s * 1.38), (x + s * 0.15, ytop + s * 1.38)]
            self.fill(sp, 250)
        if silver:
            for i in range(4):
                self.line(x - s * 0.5 + i * s * 0.12, ytop + s * 0.4, x - s * 0.62 + i * s * 0.12, ytop + s * 1.1, w=2, ink=150, passes=1)

    def chest(self, x, y, w=300, h=180, open_=False, label="E. HOLLISTER"):
        """Seemannskiste, x/y links unten."""
        self.fill([(x, y), (x + w, y), (x + w, y - h), (x, y - h)], 200)
        self.rect(x, y - h, w, h, w=4)
        for i in range(1, 4):
            self.line(x, y - h * i / 4, x + w, y - h * i / 4, w=2, ink=110, passes=1)
        for cx in (x, x + w - 30):
            self.rect(cx, y - h, 30, h, w=3)
        if open_:
            lid = [(x, y - h), (x + w, y - h), (x + w + 30, y - h - h * 0.9), (x + 30, y - h - h * 0.9)]
            self.fill(lid, 215)
            self.poly(lid, closed=True, w=4)
        else:
            lid = [(x - 8, y - h), (x + w + 8, y - h), (x + w + 8, y - h - 45), (x - 8, y - h - 45)]
            self.fill(lid, 170)
            self.poly(lid, closed=True, w=4)
            self.rect(x + w / 2 - 18, y - h - 10, 36, 50, w=3)
            self.ell(x + w / 2, y - h + 52, 14, 18, 180, 360, w=3)
            if label:
                self.text(x + w / 2, y - h * 0.5, label, size=int(w / 9), bold=True, ink=245, anchor="mm")

    def key(self, x, y, s=1.0, angle=0):
        """Messingschluessel mit Ankergriff."""
        def P(px, py):
            a = math.radians(angle)
            return (x + (px * math.cos(a) - py * math.sin(a)) * s, y + (px * math.sin(a) + py * math.cos(a)) * s)
        self.poly([P(0, -60), P(0, 60)], w=5)
        self.poly([P(-35, -30), P(35, -30)], w=5)
        self.poly([P(-45, 30), P(-30, 55), P(0, 62), P(30, 55), P(45, 30)], w=5)
        self.circle(*P(0, -75), 16 * s, w=4)
        self.poly([P(0, 62), P(0, 230)], w=7)
        self.poly([P(0, 190), P(30, 190), P(30, 215), P(15, 215), P(15, 230), P(0, 230)], w=4)
        self.text(*P(-14, 130), "7", size=int(36 * s), bold=True)

    def coin(self, x, y, r=90):
        self.fill_ell(x, y, r, r, 215)
        self.circle(x, y, r, w=4)
        self.circle(x, y, r * 0.82, w=2)
        self.line(x, y - r * 0.5, x, y + r * 0.5, w=5)
        self.line(x - r * 0.3, y - r * 0.15, x + r * 0.3, y - r * 0.15, w=5)
        self.text(x, y + r * 0.62, "1866", size=int(r * 0.28), anchor="mm")

    def paper(self, x, y, w, h, lines=None, size=34, ink=40, gray=250, rot_lines=True):
        self.fill([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], gray)
        self.rect(x, y, w, h, w=3)
        if lines:
            yy = y + size * 1.2
            for ln in lines:
                self.text(x + 30, yy, ln, size=size, italic=True, ink=ink)
                yy += size * 1.45

    def book_open(self, x, y, w, h, scribble=True):
        """Aufgeschlagenes Buch, x/y = Mitte oben."""
        L = [(x, y), (x - w / 2, y + 15), (x - w / 2, y + h + 15), (x, y + h)]
        R = [(x, y), (x + w / 2, y + 15), (x + w / 2, y + h + 15), (x, y + h)]
        for p in (L, R):
            self.fill(p, 250)
            self.poly(p, closed=True, w=4)
        self.line(x - w / 2 + 6, y + h + 26, x + w / 2 - 6, y + h + 26, w=3)
        if scribble:
            for side in (-1, 1):
                for i in range(9):
                    yy = y + 50 + i * (h - 80) / 9
                    x0 = x + side * 30
                    x1 = x + side * (w / 2 - 30) * self.r.uniform(0.6, 1.0)
                    self.line(min(x0, x1), yy, max(x0, x1), yy, w=2, ink=110, passes=1, amp=3)

    def glove(self, x, y, s=1.0, angle=0):
        def P(px, py):
            a = math.radians(angle)
            return (x + (px * math.cos(a) - py * math.sin(a)) * s, y + (px * math.sin(a) + py * math.cos(a)) * s)
        pts = [P(-60, 120), P(-65, 20), P(-95, -20), P(-80, -35), P(-50, -10), P(-48, -110), P(-30, -115), P(-25, -40),
               P(-15, -135), P(5, -135), P(8, -40), P(18, -125), P(38, -120), P(34, -35), P(45, -100), P(62, -95), P(55, 20), P(60, 120)]
        self.fill(pts, 252)
        self.poly(pts, closed=True, w=4)
        self.line(*P(-60, 95), *P(60, 95), w=2, ink=110)

    def lantern(self, x, y, s=1.0, lit=True):
        self.rect(x - 35 * s, y - 120 * s, 70 * s, 100 * s, w=3)
        self.poly([(x - 45 * s, y - 120 * s), (x, y - 160 * s), (x + 45 * s, y - 120 * s)], closed=True, w=3)
        self.circle(x, y - 172 * s, 12 * s, w=3)
        self.rect(x - 45 * s, y - 20 * s, 90 * s, 20 * s, w=3)
        if lit:
            self.ell(x, y - 70 * s, 14 * s, 22 * s, w=2)
            for a in range(0, 360, 45):
                ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
                self.line(x + ca * 70 * s, y - 70 * s + sa * 70 * s, x + ca * 100 * s, y - 70 * s + sa * 100 * s, w=2, ink=120, passes=1)

    def signal_lamp(self, x, y, s=1.0):
        self.fill_ell(x + 90 * s, y, 60 * s, 75 * s, 235)
        self.ell(x + 90 * s, y, 60 * s, 75 * s, w=4)
        self.ell(x + 90 * s, y, 40 * s, 52 * s, w=2)
        self.poly([(x - 80 * s, y - 50 * s), (x + 90 * s, y - 70 * s), (x + 90 * s, y + 70 * s), (x - 80 * s, y + 40 * s)], closed=True, w=4)
        self.poly([(x - 40 * s, y + 42 * s), (x - 60 * s, y + 150 * s), (x - 20 * s, y + 150 * s), (x + 10 * s, y + 45 * s)], closed=True, w=4)
        self.line(x - 70 * s, y - 50 * s, x + 40 * s, y - 120 * s, w=3)
        self.line(x + 40 * s, y - 120 * s, x + 80 * s, y - 68 * s, w=3)

    def flashlight(self, x, y, s=1.0, angle=0, beam=0):
        def P(px, py):
            a = math.radians(angle)
            return (x + (px * math.cos(a) - py * math.sin(a)) * s, y + (px * math.sin(a) + py * math.cos(a)) * s)
        if beam:
            self.fill([P(70, -22), P(70 + beam, -beam * 0.3), P(70 + beam, beam * 0.3), P(70, 22)], 238)
            self.poly([P(70, -22), P(70 + beam, -beam * 0.3)], w=2, ink=150, passes=1)
            self.poly([P(70, 22), P(70 + beam, beam * 0.3)], w=2, ink=150, passes=1)
        self.poly([P(-70, -14), P(40, -14), P(70, -24), P(70, 24), P(40, 14), P(-70, 14)], closed=True, w=4)

    def car_wagon(self, x, y, s=1.0, left_light=True, right_light=False, rear=True, dark=False):
        """Alter Kombi von hinten, x Mitte, y Boden."""
        w, h = 300 * s, 200 * s
        body = [(x - w / 2, y - 30 * s), (x - w / 2, y - h * 0.65), (x - w * 0.42, y - h), (x + w * 0.42, y - h), (x + w / 2, y - h * 0.65), (x + w / 2, y - 30 * s)]
        self.fill(body, 120 if dark else 160)
        self.poly(body, closed=True, w=4)
        win = [(x - w * 0.38, y - h * 0.68), (x - w * 0.34, y - h * 0.93), (x + w * 0.34, y - h * 0.93), (x + w * 0.38, y - h * 0.68)]
        self.fill(win, 230)
        self.poly(win, closed=True, w=3)
        for cx in (x - w * 0.36, x + w * 0.36):
            self.fill([(cx - 25 * s, y - 30 * s), (cx + 25 * s, y - 30 * s), (cx + 25 * s, y + 10 * s), (cx - 25 * s, y + 10 * s)], 40)
        self.rect(x - w / 2 - 6, y - 50 * s, w + 12, 22 * s, w=3)
        plate = (x - 55 * s, y - h * 0.5, 110 * s, 38 * s)
        self.fill([(plate[0], plate[1]), (plate[0] + plate[2], plate[1]), (plate[0] + plate[2], plate[1] + plate[3]), (plate[0], plate[1] + plate[3])], 250)
        self.rect(*plate, w=3)
        self.text(x, plate[1] + plate[3] / 2, "4RK·", size=int(26 * s), bold=True, anchor="mm")
        for side, on in ((-1, left_light), (1, right_light)):
            lx = x + side * w * 0.43
            self.rect(lx - 18 * s, y - h * 0.6, 36 * s, 45 * s, w=3)
            if on:
                self.fill_ell(lx, y - h * 0.6 + 22 * s, 13 * s, 18 * s, 60)
                for a in range(0, 360, 40):
                    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
                    self.line(lx + ca * 35 * s, y - h * 0.6 + 22 * s + sa * 35 * s, lx + ca * 55 * s, y - h * 0.6 + 22 * s + sa * 55 * s, w=2, ink=110, passes=1)
            else:
                self.line(lx - 18 * s, y - h * 0.6, lx + 18 * s, y - h * 0.6 + 45 * s, w=2)
                self.line(lx + 18 * s, y - h * 0.6, lx - 18 * s, y - h * 0.6 + 45 * s, w=2)

    def car_side(self, x, y, s=1.0, kind="wagon", gray=170, lights=False):
        """Auto von der Seite, x links, y Boden."""
        w = 420 * s
        if kind == "wagon":
            pts = [(x, y - 40 * s), (x, y - 95 * s), (x + 60 * s, y - 100 * s), (x + 110 * s, y - 160 * s), (x + w - 20 * s, y - 160 * s), (x + w, y - 100 * s), (x + w, y - 40 * s)]
        elif kind == "suv":
            pts = [(x, y - 45 * s), (x, y - 110 * s), (x + 70 * s, y - 115 * s), (x + 120 * s, y - 185 * s), (x + w - 40 * s, y - 185 * s), (x + w, y - 120 * s), (x + w, y - 45 * s)]
        else:  # truck
            pts = [(x, y - 40 * s), (x, y - 170 * s), (x + 110 * s, y - 170 * s), (x + 140 * s, y - 110 * s), (x + w, y - 110 * s), (x + w, y - 40 * s)]
        self.fill(pts, gray)
        self.poly(pts, closed=True, w=4)
        if kind in ("wagon", "suv"):
            top = pts[3][1]
            self.fill([(pts[3][0] + 10 * s, top + 12 * s), (x + w - 50 * s, top + 12 * s), (x + w - 50 * s, y - 105 * s), (pts[3][0] - 30 * s, y - 105 * s)], 235)
            self.line(x + w * 0.55, top + 10, x + w * 0.55, y - 105 * s, w=3)
        else:
            self.fill([(x + 15 * s, y - 155 * s), (x + 95 * s, y - 155 * s), (x + 120 * s, y - 115 * s), (x + 15 * s, y - 115 * s)], 235)
        for wx in (x + 80 * s, x + w - 80 * s):
            self.fill_ell(wx, y - 35 * s, 38 * s, 38 * s, 50)
            self.fill_ell(wx, y - 35 * s, 14 * s, 14 * s, 220)
        if lights:
            self.beams(x + w, y - 80 * s, length=300 * s, spread=10, dirs=(0,), gray=238)

    def bike(self, x, y, s=1.0):
        r = 55 * s
        self.circle(x, y - r, r, w=3)
        self.circle(x + 170 * s, y - r, r, w=3)
        p = [(x, y - r), (x + 60 * s, y - r - 80 * s), (x + 140 * s, y - r - 80 * s), (x + 170 * s, y - r)]
        self.poly(p, w=4)
        self.poly([(x, y - r), (x + 80 * s, y - r), (x + 60 * s, y - r - 80 * s)], w=3)
        self.line(x + 80 * s, y - r, x + 140 * s, y - r - 80 * s, w=3)
        self.line(x + 55 * s, y - r - 95 * s, x + 75 * s, y - r - 95 * s, w=4)
        self.line(x + 140 * s, y - r - 80 * s, x + 150 * s, y - r - 115 * s, w=3)
        self.line(x + 135 * s, y - r - 118 * s, x + 170 * s, y - r - 112 * s, w=4)

    def boat_fishing(self, x, y, s=1.0, name="SEESCHWALBE", light=False):
        """Fischerboot, x links, y Wasserlinie."""
        w = 500 * s
        hull = [(x, y - 70 * s), (x + w, y - 90 * s), (x + w - 50 * s, y + 10 * s), (x + 50 * s, y + 10 * s)]
        self.fill(hull, 245)
        self.poly(hull, closed=True, w=4)
        self.line(x + 10 * s, y - 50 * s, x + w - 10 * s, y - 68 * s, w=5, ink=90)
        self.rect(x + 120 * s, y - 170 * s, 140 * s, 95 * s, w=4)
        self.rect(x + 140 * s, y - 155 * s, 40 * s, 35 * s, w=2)
        self.line(x + 190 * s, y - 170 * s, x + 190 * s, y - 300 * s, w=4)
        self.line(x + 190 * s, y - 290 * s, x + 380 * s, y - 85 * s, w=2)
        if light:
            self.fill([(x + 182 * s, y - 158 * s), (x + 178 * s, y - 120 * s), (x + 182 * s, y - 120 * s)], 60)
        if name:
            self.text(x + w * 0.62, y - 30 * s, name, size=int(26 * s), italic=True, anchor="mm")

    def motorboat(self, x, y, s=1.0, dark=True):
        w = 520 * s
        hull = [(x, y - 55 * s), (x + w * 0.75, y - 70 * s), (x + w, y - 100 * s), (x + w * 0.85, y + 5 * s), (x + 30 * s, y + 5 * s)]
        self.fill(hull, 55 if dark else 220)
        self.poly(hull, closed=True, w=4)
        cab = [(x + 120 * s, y - 60 * s), (x + 160 * s, y - 130 * s), (x + 360 * s, y - 130 * s), (x + 410 * s, y - 66 * s)]
        self.fill(cab, 90 if dark else 240)
        self.poly(cab, closed=True, w=4)
        self.fill([(x + 175 * s, y - 120 * s), (x + 345 * s, y - 120 * s), (x + 380 * s, y - 75 * s), (x + 160 * s, y - 72 * s)], 150)

    def dinghy(self, x, y, s=1.0):
        w = 300 * s
        self.fill_ell(x + w / 2, y - 25 * s, w / 2, 32 * s, 170)
        self.ell(x + w / 2, y - 25 * s, w / 2, 32 * s, w=4)
        self.ell(x + w / 2, y - 30 * s, w / 2 - 25 * s, 18 * s, w=2)
        self.rect(x - 30 * s, y - 95 * s, 45 * s, 60 * s, w=4)
        self.line(x - 8 * s, y - 35 * s, x - 8 * s, y + 25 * s, w=4)
        self.line(x + 15 * s, y - 70 * s, x + 70 * s, y - 60 * s, w=3)

    def crate(self, x, y, w, h, label=None, size=28):
        self.fill([(x, y), (x + w, y), (x + w, y - h), (x, y - h)], 228)
        self.rect(x, y - h, w, h, w=4)
        for i in range(1, 3):
            self.line(x, y - h * i / 3, x + w, y - h * i / 3, w=2, ink=120, passes=1)
        self.line(x, y, x + w, y - h, w=2, ink=120, passes=1)
        if label:
            self.fill([(x + w * 0.15, y - h * 0.62), (x + w * 0.85, y - h * 0.62), (x + w * 0.85, y - h * 0.38), (x + w * 0.15, y - h * 0.38)], 250)
            self.rect(x + w * 0.15, y - h * 0.62, w * 0.7, h * 0.24, w=2)
            self.text(x + w / 2, y - h * 0.5, label, size=size, italic=True, anchor="mm")

    def table(self, x, y, w, h=170):
        self.fill([(x, y - h), (x + w, y - h), (x + w + 40, y - h - 50), (x + 40, y - h - 50)], 230)
        self.poly([(x, y - h), (x + w, y - h), (x + w + 40, y - h - 50), (x + 40, y - h - 50)], closed=True, w=4)
        for lx in (x + 20, x + w - 20):
            self.line(lx, y - h, lx, y, w=5)

    def grate(self, x, y, w, h, n=8, open_door=False, chain=False):
        self.line(x, y - h, x + w, y - h, w=6)
        self.line(x, y - h * 0.5, x + w, y - h * 0.5, w=4)
        for i in range(n + 1):
            xx = x + i * w / n
            self.line(xx, y, xx, y - h, w=6)
        if chain:
            cx = x + w * 0.5
            for k in range(6):
                self.ell(cx + (k - 3) * 22, y - h * 0.5 + (k % 2) * 8, 14, 9, w=3, passes=1)
            self.rect(cx - 18, y - h * 0.5 + 15, 36, 40, w=4)
            self.ell(cx, y - h * 0.5 + 15, 13, 16, 180, 360, w=3)

    def ladder_rungs(self, x, y0, y1, w=60, gap=55):
        y = y0
        while y > y1:
            self.line(x - w / 2, y, x + w / 2, y, w=5)
            self.line(x - w / 2, y, x - w / 2, y + 12, w=3, passes=1)
            self.line(x + w / 2, y, x + w / 2, y + 12, w=3, passes=1)
            y -= gap

    def spiral_stairs(self, cx, y0, y1, r=260, turns=3):
        steps = int(turns * 16)
        for i in range(steps):
            a = i / 16 * 2 * math.pi
            t = i / steps
            y = y0 + (y1 - y0) * t
            rr = r * (1 - 0.65 * t)
            x = cx + math.cos(a) * rr
            yy = y + math.sin(a) * rr * 0.25
            self.line(cx + math.cos(a) * rr * 0.15, yy, x, yy, w=3, passes=1)
        pts = []
        for i in range(steps + 1):
            a = i / 16 * 2 * math.pi
            t = i / steps
            y = y0 + (y1 - y0) * t
            rr = r * (1 - 0.65 * t)
            pts.append((cx + math.cos(a) * rr, y + math.sin(a) * rr * 0.25 - 45 * (1 - 0.6 * t)))
        self.poly(pts, w=3)
        self.line(cx, y0 + 30, cx, y1, w=8)

    def magnifier(self, x, y, s=1.0):
        self.circle(x, y, 60 * s, w=5)
        self.circle(x, y, 50 * s, w=2, ink=150)
        self.line(x + 43 * s, y + 43 * s, x + 130 * s, y + 130 * s, w=10)

    def camera(self, x, y, s=1.0):
        self.fill([(x - 90 * s, y - 50 * s), (x + 90 * s, y - 50 * s), (x + 90 * s, y + 55 * s), (x - 90 * s, y + 55 * s)], 120)
        self.rect(x - 90 * s, y - 50 * s, 180 * s, 105 * s, w=4)
        self.rect(x - 60 * s, y - 72 * s, 50 * s, 22 * s, w=3)
        self.fill_ell(x + 10 * s, y + 5 * s, 38 * s, 38 * s, 230)
        self.circle(x + 10 * s, y + 5 * s, 38 * s, w=4)
        self.circle(x + 10 * s, y + 5 * s, 20 * s, w=3)

    # --------------------------------------------------------- Figuren
    def person(self, x, y, h=420, kind="boy", glasses=False, hat=None, beard=False, cap=False, hair="short",
               arms=(105, 75), legs=(8, 8), wide=1.0, skirt=False, bow=False, tie=False, coat=False,
               face=0, headlamp=False, sunglasses=False, mustache=False, body_gray=None, seated=False):
        """Einfache Skizzenfigur. x Mitte, y Fuesse. arms: Winkel (Grad, 0 = rechts, 90 = unten)."""
        hr = h * 0.105
        hy = y - h + hr
        neck = hy + hr
        hip = y - h * 0.45
        sw = h * 0.13 * wide
        hw = h * 0.10 * wide
        if coat:
            body = [(x - sw, neck + 8), (x + sw, neck + 8), (x + hw * 1.6, y - h * 0.18), (x - hw * 1.6, y - h * 0.18)]
        else:
            body = [(x - sw, neck + 8), (x + sw, neck + 8), (x + hw, hip), (x - hw, hip)]
        if skirt:
            body = [(x - sw, neck + 8), (x + sw, neck + 8), (x + hw * 1.7, y - h * 0.2), (x - hw * 1.7, y - h * 0.2)]
        if body_gray is not None:
            self.fill(body, body_gray)
        self.poly(body, closed=True, w=4)
        if tie:
            self.poly([(x, neck + 10), (x - 8, neck + 60), (x, neck + 90), (x + 8, neck + 60)], closed=True, w=2)
        if bow:
            self.poly([(x, neck + 14), (x - 22, neck + 4), (x - 22, neck + 26)], closed=True, w=3)
            self.poly([(x, neck + 14), (x + 22, neck + 4), (x + 22, neck + 26)], closed=True, w=3)
        # Beine
        lb = y - h * 0.2 if (coat or skirt) else hip
        if seated:
            self.poly([(x - hw * 0.6, lb), (x + h * 0.22, lb + 5), (x + h * 0.25, y)], w=5)
            self.poly([(x + hw * 0.6, lb), (x + h * 0.3, lb + 5), (x + h * 0.33, y)], w=5)
        else:
            self.poly([(x - hw * 0.5, lb), (x - hw * 0.5 - legs[0], y)], w=6)
            self.poly([(x + hw * 0.5, lb), (x + hw * 0.5 + legs[1], y)], w=6)
            self.line(x - hw * 0.5 - legs[0] - 22, y, x - hw * 0.5 - legs[0] + 8, y, w=6)
            self.line(x + hw * 0.5 + legs[1] - 8, y, x + hw * 0.5 + legs[1] + 22, y, w=6)
        # Arme
        al = h * 0.36
        for side, ang in ((-1, arms[0]), (1, arms[1])):
            sx = x + side * sw * 0.95
            sy = neck + 18
            a = math.radians(ang)
            ex = sx + math.cos(a) * al * 0.5
            ey = sy + math.sin(a) * al * 0.5
            hx = sx + math.cos(a) * al
            hy2 = sy + math.sin(a) * al
            self.poly([(sx, sy), (ex, ey), (hx, hy2)], w=5)
            self.circle(hx, hy2, h * 0.022, w=3, passes=1)
        # Kopf
        self.fill_ell(x, hy, hr, hr, 252)
        self.circle(x, hy, hr, w=4)
        ex1 = x - hr * 0.35 + face * hr * 0.3
        ex2 = x + hr * 0.35 + face * hr * 0.3
        if sunglasses:
            self.fill_ell(ex1, hy - hr * 0.1, hr * 0.28, hr * 0.18, 40)
            self.fill_ell(ex2, hy - hr * 0.1, hr * 0.28, hr * 0.18, 40)
            self.line(ex1, hy - hr * 0.1, ex2, hy - hr * 0.1, w=3)
        else:
            self.fill_ell(ex1, hy - hr * 0.1, hr * 0.07, hr * 0.09, 30)
            self.fill_ell(ex2, hy - hr * 0.1, hr * 0.07, hr * 0.09, 30)
        if glasses:
            self.circle(ex1, hy - hr * 0.1, hr * 0.24, w=3, passes=1)
            self.circle(ex2, hy - hr * 0.1, hr * 0.24, w=3, passes=1)
            self.line(ex1 + hr * 0.24, hy - hr * 0.1, ex2 - hr * 0.24, hy - hr * 0.1, w=2, passes=1)
        self.curve((x - hr * 0.3 + face * hr * 0.3, hy + hr * 0.45), (x + face * hr * 0.3, hy + hr * 0.55), (x + hr * 0.3 + face * hr * 0.3, hy + hr * 0.45), w=3, passes=1)
        if mustache:
            self.curve((x - hr * 0.4, hy + hr * 0.32), (x, hy + hr * 0.15), (x + hr * 0.4, hy + hr * 0.32), w=6, passes=1)
        if beard:
            bp = self.ell_pts(x, hy + hr * 0.2, hr * 1.0, hr * 1.05, 10, 170)
            self.fill(bp + [(x + hr, hy + hr * 0.2)], 150)
            self.poly(bp, w=3)
        # Haare / Kopfbedeckung
        if hat == "fedora":
            self.fill([(x - hr * 1.6, hy - hr * 0.6), (x + hr * 1.6, hy - hr * 0.6), (x + hr * 1.6, hy - hr * 0.45), (x - hr * 1.6, hy - hr * 0.45)], 60)
            crown = [(x - hr * 0.9, hy - hr * 0.55), (x - hr * 0.8, hy - hr * 1.5), (x + hr * 0.8, hy - hr * 1.5), (x + hr * 0.9, hy - hr * 0.55)]
            self.fill(crown, 60)
            self.poly(crown, closed=True, w=4)
        elif hat == "wool" or cap:
            cp = self.ell_pts(x, hy - hr * 0.35, hr * 1.02, hr * 0.85, 180, 360) + [(x + hr * 1.02, hy - hr * 0.25), (x - hr * 1.02, hy - hr * 0.25)]
            self.fill(cp, 110)
            self.poly(cp, closed=True, w=3)
            if headlamp:
                self.rect(x - hr * 0.25, hy - hr * 0.6, hr * 0.5, hr * 0.3, w=3)
                self.beams(x + hr * 0.2, hy - hr * 0.45, length=h * 0.9, spread=9, dirs=(15 if face >= 0 else 165,), gray=240)
        elif hat == "captain":
            cp = [(x - hr, hy - hr * 0.5), (x - hr * 0.9, hy - hr * 1.1), (x + hr * 0.9, hy - hr * 1.1), (x + hr, hy - hr * 0.5)]
            self.fill(cp, 230)
            self.poly(cp, closed=True, w=3)
            self.fill([(x - hr * 1.0, hy - hr * 0.5), (x + hr * 1.3, hy - hr * 0.5), (x + hr * 1.2, hy - hr * 0.35), (x - hr * 0.9, hy - hr * 0.4)], 50)
        else:
            if hair == "short":
                for i in range(9):
                    a = math.radians(200 + i * 17)
                    self.line(x + math.cos(a) * hr * 0.95, hy + math.sin(a) * hr * 0.95, x + math.cos(a) * hr * 1.2, hy + math.sin(a) * hr * 1.15, w=3, passes=1)
            elif hair == "curly":
                for i in range(8):
                    a = 195 + i * 21
                    self.circle(x + math.cos(math.radians(a)) * hr * 0.98, hy + math.sin(math.radians(a)) * hr * 0.98, hr * 0.22, w=3, passes=1)
            elif hair == "flat":
                hp = self.ell_pts(x, hy - hr * 0.1, hr * 1.04, hr * 1.0, 185, 355)
                self.fill(hp + [(x + hr * 0.8, hy - hr * 0.5), (x - hr * 0.8, hy - hr * 0.5)], 90)
                self.poly(hp, w=3)
            elif hair == "bob":
                hp = self.ell_pts(x, hy, hr * 1.12, hr * 1.1, 150, 390)
                self.fill(hp, 70)
                self.fill_ell(x + face * hr * 0.1, hy + hr * 0.15, hr * 0.8, hr * 0.78, 252)
                self.poly(hp, w=3)
                self.fill_ell(ex1, hy - hr * 0.1, hr * 0.07, hr * 0.09, 30)
                self.fill_ell(ex2, hy - hr * 0.1, hr * 0.07, hr * 0.09, 30)
                self.curve((x - hr * 0.3, hy + hr * 0.45), (x, hy + hr * 0.55), (x + hr * 0.3, hy + hr * 0.45), w=3, passes=1)
            elif hair == "bun":
                self.circle(x, hy - hr * 1.15, hr * 0.35, w=3)
                self.curve((x - hr, hy - hr * 0.1), (x, hy - hr * 1.5), (x + hr, hy - hr * 0.1), w=3)
            elif hair == "bald":
                self.curve((x - hr * 0.95, hy - hr * 0.1), (x - hr * 1.15, hy - hr * 0.5), (x - hr * 0.8, hy - hr * 0.7), w=3, passes=1)
                self.curve((x + hr * 0.95, hy - hr * 0.1), (x + hr * 1.15, hy - hr * 0.5), (x + hr * 0.8, hy - hr * 0.7), w=3, passes=1)
        return {"head": (x, hy), "hr": hr, "neck": neck, "lhand": None}

    # Die drei Detektive
    def justus(self, x, y, h=400, **kw):
        kw.setdefault("hair", "flat")
        kw.setdefault("wide", 1.25)
        return self.person(x, y, h, **kw)

    def peter(self, x, y, h=440, **kw):
        kw.setdefault("hair", "curly")
        kw.setdefault("wide", 0.95)
        return self.person(x, y, h, **kw)

    def bob(self, x, y, h=380, **kw):
        kw.setdefault("hair", "short")
        kw.setdefault("glasses", True)
        return self.person(x, y, h, **kw)

    def price(self, x, y, h=520, **kw):
        kw.setdefault("hair", "bald")
        kw.setdefault("glasses", True)
        kw.setdefault("beard", True)
        kw.setdefault("bow", True)
        return self.person(x, y, h, **kw)

    def hank(self, x, y, h=520, **kw):
        kw.setdefault("hat", "wool")
        kw.setdefault("beard", True)
        kw.setdefault("wide", 1.5)
        return self.person(x, y, h, **kw)

    def malone(self, x, y, h=540, **kw):
        kw.setdefault("hair", "flat")
        kw.setdefault("sunglasses", True)
        kw.setdefault("tie", True)
        kw.setdefault("body_gray", 200)
        return self.person(x, y, h, **kw)

    def gloria(self, x, y, h=500, **kw):
        kw.setdefault("hair", "bob")
        return self.person(x, y, h, **kw)

    def reynolds(self, x, y, h=540, **kw):
        kw.setdefault("hair", "short")
        kw.setdefault("tie", True)
        kw.setdefault("body_gray", 215)
        return self.person(x, y, h, **kw)

    def titus(self, x, y, h=500, **kw):
        kw.setdefault("hair", "bald")
        kw.setdefault("mustache", True)
        kw.setdefault("wide", 1.3)
        return self.person(x, y, h, **kw)

    def sandoval(self, x, y, h=560, **kw):
        kw.setdefault("hat", "wool")
        kw.setdefault("beard", True)
        kw.setdefault("wide", 1.45)
        kw.setdefault("body_gray", 60)
        return self.person(x, y, h, **kw)

    def dog(self, x, y, s=1.0, lying=True):
        if lying:
            self.fill_ell(x, y - 30 * s, 90 * s, 32 * s, 70)
            self.ell(x, y - 30 * s, 90 * s, 32 * s, w=3)
            self.fill_ell(x + 95 * s, y - 50 * s, 32 * s, 28 * s, 70)
            self.circle(x + 95 * s, y - 50 * s, 30 * s, w=3)
            self.poly([(x + 80 * s, y - 72 * s), (x + 75 * s, y - 100 * s), (x + 95 * s, y - 78 * s)], w=3)
            self.curve((x - 90 * s, y - 35 * s), (x - 130 * s, y - 60 * s), (x - 140 * s, y - 30 * s), w=4)
        else:
            self.fill_ell(x, y - 80 * s, 80 * s, 35 * s, 70)
            self.ell(x, y - 80 * s, 80 * s, 35 * s, w=3)
            for lx in (x - 55 * s, x - 35 * s, x + 40 * s, x + 60 * s):
                self.line(lx, y - 60 * s, lx, y, w=5)
            self.circle(x + 90 * s, y - 115 * s, 30 * s, w=3)

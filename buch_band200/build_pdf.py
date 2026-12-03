"""Setzt das Buch als DIN-A5-PDF (schwarz-weiss) mit ReportLab zusammen."""
import os
import re

from PIL import Image as PILImage
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A5
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, Image, KeepTogether, NextPageTemplate, PageBreak,
                                PageTemplate, Paragraph, Spacer)
from reportlab.platypus.tableofcontents import TableOfContents

BASE = os.path.dirname(os.path.abspath(__file__))
FD = "/usr/share/fonts/truetype/liberation/"
pdfmetrics.registerFont(TTFont("Serif", FD + "LiberationSerif-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Serif-Bold", FD + "LiberationSerif-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Serif-Italic", FD + "LiberationSerif-Italic.ttf"))
pdfmetrics.registerFont(TTFont("Serif-BoldItalic", FD + "LiberationSerif-BoldItalic.ttf"))
from reportlab import rl_config  # noqa: E402
rl_config.canvas_basefontname = "Serif"
pdfmetrics.registerFontFamily("Serif", normal="Serif", bold="Serif-Bold", italic="Serif-Italic", boldItalic="Serif-BoldItalic")

ParagraphStyle.defaults["fontName"] = "Serif"
ParagraphStyle.defaults["bulletFontName"] = "Serif"

TITEL = "Die drei ??? Kids"
BAND = "Band 200"
UNTERTITEL = "Das Licht der Pelikanspitze"

PW, PH = A5
ML = MR = 17 * mm
MT = 18 * mm
MB = 20 * mm
TW = PW - ML - MR
TH = PH - MT - MB

body = ParagraphStyle("body", fontName="Serif", fontSize=10.5, leading=14, alignment=TA_JUSTIFY,
                      firstLineIndent=4.5 * mm, hyphenationLang="de_DE", embeddedHyphenation=1, uriWasteReduce=0.3,
                      allowWidows=0, allowOrphans=0)
body_first = ParagraphStyle("body_first", parent=body, firstLineIndent=0)
kap_nr = ParagraphStyle("kap_nr", fontName="Serif", fontSize=12, leading=16, alignment=TA_CENTER, spaceBefore=18 * mm)
kap_titel = ParagraphStyle("kap_titel", fontName="Serif-Bold", fontSize=19, leading=24, alignment=TA_CENTER, spaceBefore=3 * mm, spaceAfter=10 * mm)
caption = ParagraphStyle("caption", fontName="Serif-Italic", fontSize=9, leading=11.5, alignment=TA_CENTER, spaceBefore=1.5 * mm)
center = ParagraphStyle("center", fontName="Serif", fontSize=10.5, leading=15, alignment=TA_CENTER)
small = ParagraphStyle("small", fontName="Serif", fontSize=9, leading=12.5, alignment=TA_CENTER)
toc_head = ParagraphStyle("toc_head", fontName="Serif-Bold", fontSize=17, leading=22, alignment=TA_CENTER, spaceBefore=12 * mm, spaceAfter=10 * mm)
toc1 = ParagraphStyle("toc1", fontName="Serif", fontSize=10.5, leading=17, leftIndent=0, rightIndent=8 * mm)

STATS = {"bilder": 0, "bilder_kapitel": {}}


class FloatGroup(KeepTogether):
    """Bildgruppe, die hinter nachfolgenden Text ausweichen darf."""
    deferred = 0
    alle = []

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        FloatGroup.alle.append(self)

    def need(self, aW):
        h = 0
        for f in self._content:
            h += f.wrap(aW, 1e6)[1] + f.getSpaceBefore() + f.getSpaceAfter()
        return h


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class BookDoc(BaseDocTemplate):
    def __init__(self, fn, **kw):
        super().__init__(fn, pagesize=A5, leftMargin=ML, rightMargin=MR, topMargin=MT, bottomMargin=MB,
                         title=f"{TITEL} – {BAND}: {UNTERTITEL}", author="Inoffizielles Fanprojekt",
                         subject="Inoffizielles Fanprojekt, nicht autorisiert", initialFontName="Serif", **kw)
        fr = Frame(ML, MB, TW, TH, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        frc = Frame(0, 0, PW, PH, id="c", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([
            PageTemplate("cover", [frc], onPage=self.cover_page),
            PageTemplate("plain", [fr]),
            PageTemplate("book", [fr], onPageEnd=self.book_page),
        ])
        self.current_chapter = ""

    def cover_page(self, c, doc):
        c.saveState()
        c.setFillGray(1)
        c.rect(0, 0, PW, PH, fill=1, stroke=0)
        c.setStrokeGray(0)
        c.setLineWidth(1.2)
        c.rect(7 * mm, 7 * mm, PW - 14 * mm, PH - 14 * mm, stroke=1, fill=0)
        c.setLineWidth(0.4)
        c.rect(8.6 * mm, 8.6 * mm, PW - 17.2 * mm, PH - 17.2 * mm, stroke=1, fill=0)
        c.setFillGray(0)
        c.setFont("Serif-Bold", 30)
        c.drawCentredString(PW / 2, PH - 30 * mm, "DIE DREI ???")
        c.setFont("Serif-Bold", 20)
        c.drawCentredString(PW / 2, PH - 40 * mm, "KIDS")
        c.setLineWidth(0.8)
        c.line(40 * mm, PH - 45 * mm, PW - 40 * mm, PH - 45 * mm)
        c.setFont("Serif-Italic", 15)
        c.drawCentredString(PW / 2, PH - 53 * mm, UNTERTITEL)
        c.setFont("Serif", 10.5)
        c.drawCentredString(PW / 2, PH - 60 * mm, "Band 200")
        img = os.path.join(BASE, "bilder", "cover.png")
        iw = 104 * mm
        ih = iw * 1350 / 1200
        c.drawImage(img, (PW - iw) / 2, 22 * mm, iw, ih)
        c.setFont("Serif", 8.5)
        c.drawCentredString(PW / 2, 14 * mm, "Inoffizielles Fanprojekt · nicht autorisiert · nicht zum Verkauf")
        c.restoreState()

    def book_page(self, c, doc):
        c.saveState()
        c.setFillGray(0)
        c.setFont("Serif", 9)
        c.drawCentredString(PW / 2, 11 * mm, str(doc.page))
        if getattr(self, "chap_page", None) == doc.page:
            c.restoreState()
            return
        c.setFont("Serif-Italic", 8)
        if doc.page % 2 == 0:
            c.drawString(ML, PH - 11 * mm, f"{TITEL} – {UNTERTITEL}")
        else:
            c.drawRightString(PW - MR, PH - 11 * mm, self.current_chapter)
        c.setLineWidth(0.3)
        c.setStrokeGray(0.4)
        c.line(ML, PH - 12.8 * mm, PW - MR, PH - 12.8 * mm)
        c.restoreState()

    def beforeDocument(self):
        for g in FloatGroup.alle:
            g.deferred = 0
        self.current_chapter = ""

    def handle_flowable(self, flowables):
        f = flowables[0] if flowables else None
        if isinstance(f, FloatGroup) and f.deferred < 8 and len(flowables) > 1:
            fr = self.frame
            avail = fr._y - fr._y1p
            nxt = flowables[1]
            if f.need(fr._aW) > avail and isinstance(nxt, Paragraph) and not getattr(nxt, "_toc", None) \
                    and nxt.style.name.startswith("body") and avail > 40:
                f.deferred += 1
                flowables.insert(1, flowables.pop(0))
                return super().handle_flowable(flowables)
        return super().handle_flowable(flowables)

    def afterFlowable(self, f):
        if isinstance(f, Paragraph) and getattr(f, "_toc", None):
            self.notify("TOCEntry", (0, f._toc, self.page))
            self.current_chapter = f._chap
            self.chap_page = self.page


def bild(name, text):
    path = os.path.join(BASE, "bilder", name + ".png")
    w, h = PILImage.open(path).size
    iw = TW * 0.86
    ih = iw * h / w
    maxh = 80 * mm
    if ih > maxh:
        ih = maxh
        iw = ih * w / h
    im = Image(path, width=iw, height=ih)
    STATS["bilder"] += 1
    parts = [Spacer(1, 3 * mm), im]
    if text:
        parts.append(Paragraph(esc(text), caption))
    parts.append(Spacer(1, 3 * mm))
    return FloatGroup(parts)


def kapitel(nr):
    path = os.path.join(BASE, "kapitel", f"{nr:02d}.txt")
    raw = open(path, encoding="utf-8").read().strip()
    blocks = [b.strip() for b in re.split(r"\n\s*\n", raw) if b.strip()]
    titel = blocks[0].lstrip("# ").strip()
    story = [PageBreak()]
    p = Paragraph(f"Kapitel {nr}", kap_nr)
    story.append(p)
    t = Paragraph(esc(titel), kap_titel)
    t._toc = f"{nr}.&nbsp;&nbsp;{esc(titel)}"
    t._chap = f"Kapitel {nr} · {titel}"
    story.append(t)
    first = True
    n_img = 0
    for b in blocks[1:]:
        m = re.match(r"\[\[BILD:([0-9-]+)\|(.*)\]\]$", b)
        if m:
            story.append(bild(m.group(1), m.group(2).strip()))
            n_img += 1
            continue
        b = " ".join(b.split("\n"))
        story.append(Paragraph(esc(b), body_first if first else body))
        first = False
    # letzte zwei Textabsaetze zusammenhalten (keine Einzelzeile am Kapitelende)
    if isinstance(story[-1], Paragraph) and isinstance(story[-2], Paragraph):
        story[-2:] = [KeepTogether(story[-2:])]
    STATS["bilder_kapitel"][nr] = n_img
    return story, titel


def build(out):
    STATS["bilder"] = 0
    doc = BookDoc(out)
    story = [NextPageTemplate("plain"), PageBreak()]
    # Titelei
    story += [Spacer(1, 35 * mm),
              Paragraph("<b>DIE DREI ??? KIDS</b>", ParagraphStyle("t1", parent=center, fontSize=20, leading=26)),
              Spacer(1, 4 * mm),
              Paragraph("Band 200", center),
              Spacer(1, 8 * mm),
              Paragraph(f"<i>{UNTERTITEL}</i>", ParagraphStyle("t2", parent=center, fontSize=15, leading=20)),
              Spacer(1, 50 * mm),
              Paragraph("Ein Detektivroman in 15 Kapiteln<br/>mit Skizzen in Schwarz-Weiß", center),
              PageBreak(),
              Spacer(1, 110 * mm),
              Paragraph("<b>Hinweis</b>", small),
              Spacer(1, 2 * mm),
              Paragraph("Dies ist ein inoffizielles Fanprojekt. Es ist weder von den Rechteinhabern der Reihe "
                        "„Die drei ??? Kids“ autorisiert noch von ihnen veröffentlicht worden und nicht zum Verkauf bestimmt. "
                        "Die Figuren Justus Jonas, Peter Shaw und Bob Andrews werden hier im Rahmen eines Fanprojekts verwendet. "
                        "Die Handlung, alle übrigen Figuren und alle Illustrationen sind frei erfunden und eigens für dieses Heft entstanden. "
                        "Ähnlichkeiten mit realen Personen sind nicht beabsichtigt.", small),
              ]
    # Inhaltsverzeichnis
    toc = TableOfContents(dotsMinLevel=0)
    toc.levelStyles = [toc1]
    from reportlab.platypus import TableStyle
    toc.tableStyle = TableStyle([("FONT", (0, 0), (-1, -1), "Serif"), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                                 ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                                 ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)])
    story += [NextPageTemplate("book"), PageBreak(), Paragraph("Inhalt", toc_head), toc]
    for nr in range(1, 16):
        k, _ = kapitel(nr)
        story += k
    story += [Spacer(1, 20 * mm), Paragraph("– ENDE –", center)]
    doc.multiBuild(story)
    return doc


if __name__ == "__main__":
    out = os.path.join(BASE, "Die_drei_Fragezeichen_Kids_Band_200.pdf")
    doc = build(out)
    print("Bilder im Text (letzter Durchlauf):", STATS["bilder"] // 1)
    print("pro Kapitel:", STATS["bilder_kapitel"])

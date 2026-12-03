"""Setzt das Buch als DIN-A4-PDF (schwarz-weiss) mit ReportLab zusammen."""
import os
import re

from PIL import Image as PILImage
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, Image, KeepTogether, NextPageTemplate, PageBreak,
                                PageTemplate, Paragraph, Spacer, Table, TableStyle, CondPageBreak)
from reportlab.platypus.flowables import ImageAndFlowables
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

PW, PH = A4
ML = MR = 16 * mm
MT = 17 * mm
MB = 17 * mm
TW = PW - ML - MR
TH = PH - MT - MB

body = ParagraphStyle("body", fontName="Serif", fontSize=10, leading=12.8, alignment=TA_JUSTIFY,
                      firstLineIndent=4 * mm, hyphenationLang="de_DE", embeddedHyphenation=1, uriWasteReduce=0.3,
                      allowWidows=0, allowOrphans=0)
body_first = ParagraphStyle("body_first", parent=body, firstLineIndent=0)
kap_nr = ParagraphStyle("kap_nr", fontName="Serif", fontSize=11, leading=14, alignment=TA_CENTER, spaceBefore=6 * mm)
kap_titel = ParagraphStyle("kap_titel", fontName="Serif-Bold", fontSize=17, leading=21, alignment=TA_CENTER, spaceBefore=1 * mm, spaceAfter=5 * mm)
caption = ParagraphStyle("caption", fontName="Serif-Italic", fontSize=9, leading=11.5, alignment=TA_CENTER, spaceBefore=1.5 * mm)
center = ParagraphStyle("center", fontName="Serif", fontSize=10.5, leading=15, alignment=TA_CENTER)
small = ParagraphStyle("small", fontName="Serif", fontSize=9, leading=12.5, alignment=TA_CENTER)
toc_head = ParagraphStyle("toc_head", fontName="Serif-Bold", fontSize=17, leading=22, alignment=TA_CENTER, spaceBefore=12 * mm, spaceAfter=10 * mm)
toc1 = ParagraphStyle("toc1", fontName="Serif", fontSize=12, leading=19, leftIndent=25 * mm, rightIndent=25 * mm)

STATS = {"bilder": 0, "bilder_kapitel": {}}


class Figur(Table):
    """Tabelle aus Bild und Bildunterschrift, nutzbar in ImageAndFlowables."""
    def _restrictSize(self, aW, aH):
        return self.wrap(aW, aH)

    def _unRestrictSize(self):
        pass


def make_wrap(fig, paras, side):
    """Bild mit Bildunterschrift, von den folgenden Textabsaetzen umflossen."""
    pl, pr = (5 * mm, 0) if side == "right" else (0, 5 * mm)
    w = ImageAndFlowables(fig, list(paras), imageLeftPadding=pl, imageRightPadding=pr,
                          imageTopPadding=1 * mm, imageBottomPadding=3 * mm, imageSide=side)
    w._wrap = True
    w._fig = fig
    w._paras = list(paras)
    w._side = side
    return w


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class BookDoc(BaseDocTemplate):
    def __init__(self, fn, **kw):
        super().__init__(fn, pagesize=A4, leftMargin=ML, rightMargin=MR, topMargin=MT, bottomMargin=MB,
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
        c.setFont("Serif-Bold", 44)
        c.drawCentredString(PW / 2, PH - 38 * mm, "DIE DREI ???")
        c.setFont("Serif-Bold", 28)
        c.drawCentredString(PW / 2, PH - 52 * mm, "KIDS")
        c.setLineWidth(0.8)
        c.line(50 * mm, PH - 59 * mm, PW - 50 * mm, PH - 59 * mm)
        c.setFont("Serif-Italic", 22)
        c.drawCentredString(PW / 2, PH - 71 * mm, UNTERTITEL)
        c.setFont("Serif", 14)
        c.drawCentredString(PW / 2, PH - 81 * mm, "Band 200")
        img = os.path.join(BASE, "bilder", "cover.png")
        iw = 162 * mm
        ih = iw * 1350 / 1200
        c.drawImage(img, (PW - iw) / 2, 24 * mm, iw, ih)
        c.setFont("Serif", 10)
        c.drawCentredString(PW / 2, 15 * mm, "Inoffizielles Fanprojekt · nicht autorisiert · nicht zum Verkauf")
        c.restoreState()

    def book_page(self, c, doc):
        c.saveState()
        c.setFillGray(0)
        c.setFont("Serif", 9)
        c.drawCentredString(PW / 2, 11 * mm, str(doc.page))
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
        self.current_chapter = ""

    def handle_flowable(self, flowables):
        f = flowables[0] if flowables else None
        if getattr(f, "_wrap", False) and f._paras:
            fr = self.frame
            avail = fr._y - fr._y1p
            figh = f._fig.wrap(fr._aW, 1e6)[1] + 7 * mm + 3 * body.leading
            if figh > avail and avail > 3 * body.leading:
                first = f._paras[0]
                rest = f._paras[1:]
                if len(flowables) > 1:
                    nxt = flowables[1]
                    if isinstance(nxt, Paragraph) and nxt.style.name.startswith("body") and not getattr(nxt, "_toc", None):
                        rest.append(flowables.pop(1))
                flowables[0:1] = [first, make_wrap(f._fig, rest, f._side)]
        return super().handle_flowable(flowables)

    def afterFlowable(self, f):
        if isinstance(f, Paragraph) and getattr(f, "_toc", None):
            self.notify("TOCEntry", (0, f._toc, self.page))
            self.current_chapter = f._chap


def bild(name, text):
    path = os.path.join(BASE, "bilder", name + ".png")
    w, h = PILImage.open(path).size
    iw = TW * 0.58
    ih = iw * h / w
    maxh = 95 * mm
    if ih > maxh:
        ih = maxh
        iw = ih * w / h
    STATS["bilder"] += 1
    rows = [[Image(path, width=iw, height=ih)]]
    if text:
        rows.append([Paragraph(esc(text), caption)])
    t = Figur(rows, colWidths=[iw])
    t.setStyle(TableStyle([("FONT", (0, 0), (-1, -1), "Serif"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                           ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
                           ("ALIGN", (0, 0), (-1, -1), "CENTER")]))
    return t


WRAP_PARAS = 14


def kapitel(nr):
    path = os.path.join(BASE, "kapitel", f"{nr:02d}.txt")
    raw = open(path, encoding="utf-8").read().strip()
    blocks = [b.strip() for b in re.split(r"\n\s*\n", raw) if b.strip()]
    titel = blocks[0].lstrip("# ").strip()
    story = [CondPageBreak(32 * mm)]
    story.append(Paragraph(f"Kapitel {nr}", kap_nr))
    t = Paragraph(esc(titel), kap_titel)
    t._toc = f"{nr}.&nbsp;&nbsp;{esc(titel)}"
    t._chap = f"Kapitel {nr} · {titel}"
    story.append(t)
    first = True
    n_img = 0
    i = 1
    while i < len(blocks):
        b = blocks[i]
        m = re.match(r"\[\[BILD:([0-9-]+)\|(.*)\]\]$", b)
        if m:
            fig = bild(m.group(1), m.group(2).strip())
            n_img += 1
            paras = []
            j = i + 1
            while j < len(blocks) and len(paras) < WRAP_PARAS and not blocks[j].startswith("[[BILD:"):
                paras.append(Paragraph(esc(" ".join(blocks[j].split("\n"))), body_first if first else body))
                first = False
                j += 1
            side = "right" if (nr + n_img) % 2 else "left"
            story.append(make_wrap(fig, paras, side))
            i = j
            continue
        story.append(Paragraph(esc(" ".join(b.split("\n"))), body_first if first else body))
        first = False
        i += 1
    STATS["bilder_kapitel"][nr] = n_img
    return story, titel


def build(out):
    STATS["bilder"] = 0
    doc = BookDoc(out)
    story = [NextPageTemplate("plain"), PageBreak()]
    # Titelei, Inhaltsverzeichnis und Hinweis auf einer Seite
    toc = TableOfContents(dotsMinLevel=0)
    toc.levelStyles = [toc1]
    toc.tableStyle = TableStyle([("FONT", (0, 0), (-1, -1), "Serif"), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                                 ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                                 ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)])
    story += [Spacer(1, 12 * mm),
              Paragraph("<b>DIE DREI ??? KIDS</b>", ParagraphStyle("t1", parent=center, fontSize=22, leading=28)),
              Spacer(1, 3 * mm),
              Paragraph("Band 200", center),
              Spacer(1, 5 * mm),
              Paragraph(f"<i>{UNTERTITEL}</i>", ParagraphStyle("t2", parent=center, fontSize=16, leading=21)),
              Spacer(1, 3 * mm),
              Paragraph("Ein Detektivroman in 15 Kapiteln mit Skizzen in Schwarz-Weiß", center),
              Paragraph("Inhalt", toc_head), toc,
              Spacer(1, 22 * mm),
              Paragraph("<b>Hinweis</b>", small),
              Spacer(1, 2 * mm),
              Paragraph("Dies ist ein inoffizielles Fanprojekt. Es ist weder von den Rechteinhabern der Reihe "
                        "„Die drei ??? Kids“ autorisiert noch von ihnen veröffentlicht worden und nicht zum Verkauf bestimmt. "
                        "Die Figuren Justus Jonas, Peter Shaw und Bob Andrews werden hier im Rahmen eines Fanprojekts verwendet. "
                        "Die Handlung, alle übrigen Figuren und alle Illustrationen sind frei erfunden und eigens für dieses Heft entstanden. "
                        "Ähnlichkeiten mit realen Personen sind nicht beabsichtigt.", small),
              NextPageTemplate("book"), PageBreak()]
    for nr in range(1, 16):
        k, _ = kapitel(nr)
        story += k
    story += [Spacer(1, 10 * mm), Paragraph("– ENDE –", center)]
    doc.multiBuild(story)
    return doc


if __name__ == "__main__":
    out = os.path.join(BASE, "Die_drei_Fragezeichen_Kids_Band_200.pdf")
    doc = build(out)
    print("Bilder im Text (letzter Durchlauf):", STATS["bilder"] // 1)
    print("pro Kapitel:", STATS["bilder_kapitel"])

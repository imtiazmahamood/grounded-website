"""Builds an A4 print menu (2 pages: Drinks, Food) from the menu data in build.py.
Usage: python3 make_print_menu.py   ->  grounded-menu-A4.pdf
Edit prices/items in build.py, then re-run this script.
"""
import html, pathlib, importlib.util
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

root = pathlib.Path(__file__).parent

spec = importlib.util.spec_from_file_location("site_build", root / "build.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

F = "/usr/share/fonts/truetype/lato/"
for name, f in [("Lato", "Lato-Regular.ttf"), ("Lato-Med", "Lato-Medium.ttf"),
                ("Lato-Bold", "Lato-Bold.ttf"), ("Lato-Light", "Lato-Light.ttf")]:
    pdfmetrics.registerFont(TTFont(name, F + f))

CREAM = (239 / 255, 230 / 255, 212 / 255)
GREEN = (0.102, 0.227, 0.165)
GOLD = (0.784, 0.572, 0.039)
MUTED = (0.30, 0.38, 0.33)

W, H = A4
MX = 42
GAP = 32
COLW = (W - 2 * MX - GAP) / 2
logo = ImageReader(str(root / "public" / "images" / "print-logo.png"))


def clean(s):
    return html.unescape(s) if s else s


def spaced(c, x, y, text, font, size, color, spacing, align="left"):
    w = c.stringWidth(text, font, size) + spacing * (len(text) - 1)
    if align == "center":
        x = x - w / 2
    c.setFillColorRGB(*color)
    t = c.beginText()
    t.setFont(font, size)
    t.setCharSpace(spacing)
    t.setTextOrigin(x, y)
    t.textOut(text)
    t.setCharSpace(0)
    c.drawText(t)


def header(c, title):
    c.setFillColorRGB(*CREAM)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    lw = 230
    lh = lw * 84 / 375
    c.drawImage(logo, (W - lw) / 2, H - 36 - lh, lw, lh)
    spaced(c, W / 2, H - 36 - lh - 34, title, "Lato-Light", 18, GREEN, 5, "center")
    y = H - 36 - lh - 50
    c.setStrokeColorRGB(*GOLD)
    c.setLineWidth(1.2)
    c.line(MX, y, W - MX, y)
    return y - 30


def footer(c):
    y = 62
    c.setStrokeColorRGB(*GREEN)
    c.setLineWidth(0.6)
    c.line(MX, y + 22, W - MX, y + 22)
    c.setFillColorRGB(*GREEN)
    c.setFont("Lato-Bold", 7.5)
    c.drawString(MX, y + 8, "CUP SIZES")
    c.setFont("Lato", 7.5)
    c.drawString(MX, y - 3, "Hot drinks: S 250ml | R 350ml")
    c.drawString(MX, y - 14, "Iced drinks & milkshakes: R 350ml | L 500ml")
    c.drawRightString(W - MX, y + 8, "22 Van Praagh Avenue (Cnr Prince Edward), Milton Park")
    c.drawRightString(W - MX, y - 3, "Instagram @grounded.zw  |  WhatsApp +263 77 929 9630")
    c.drawRightString(W - MX, y - 14, "grounded.co.zw")
    spaced(c, W / 2, 24, "100% HALAAL  ·  CERTIFIED BY JAMIAT HALAAL ZIMBABWE  ·  ALL PRICES IN USD",
           "Lato-Bold", 6.5, GOLD, 1, "center")


def draw_group(c, x, y, group, S):
    title, cols, items = group
    PW = 38 * S ** 0.5
    if title:
        spaced(c, x, y, clean(title).upper(), "Lato-Bold", 13 * S, GREEN, 2)
        y -= 7 * S
        c.setStrokeColorRGB(*GOLD)
        c.setLineWidth(1)
        c.line(x, y, x + COLW, y)
        y -= 14 * S
    else:
        y -= 21 * S
    if cols:
        c.setFont("Lato-Bold", 7.5)
        c.setFillColorRGB(*MUTED)
        for i, col in enumerate(cols):
            c.drawRightString(x + COLW - (len(cols) - 1 - i) * PW, y, col)
        y -= 14
    name_size, desc_size = 10.5 * S, 7.6 * S
    for name, desc, price in items:
        prices = price if isinstance(price, tuple) else (price,)
        n = len(prices)
        name_lines = simpleSplit(clean(name).upper().replace(": ", " – "), "Lato-Bold", name_size, COLW - PW * 2 - 10)
        c.setFillColorRGB(*GREEN)
        c.setFont("Lato-Bold", name_size)
        for i, ln in enumerate(name_lines):
            c.drawString(x, y, ln)
            if i == 0:
                c.setFont("Lato-Med", name_size)
                for k, p in enumerate(prices):
                    if p:
                        c.drawRightString(x + COLW - (n - 1 - k) * PW, y, p)
                c.setFont("Lato-Bold", name_size)
            if i < len(name_lines) - 1:
                y -= name_size + 1
        y -= name_size * 0.95
        if desc:
            c.setFont("Lato", desc_size)
            c.setFillColorRGB(*MUTED)
            for ln in simpleSplit(clean(desc), "Lato", desc_size, COLW - PW * 2 - 6):
                c.drawString(x, y, ln)
                y -= desc_size * 1.22
        y -= 9 * S
    return y - 10 * S


def column(c, x, y, groups, S):
    for g in groups:
        y = draw_group(c, x, y, g, S)
    return y


def build(path):
    c = canvas.Canvas(str(path), pagesize=A4)
    c.setTitle("Grounded Menu")
    c.setAuthor("Grounded, Milton Park, Harare")
    lx, rx = MX, MX + COLW + GAP

    y0 = header(c, "DRINKS MENU")
    column(c, lx, y0, [m.HOT_COFFEE, m.NOT_COFFEE], 1.1)
    column(c, rx, y0, [m.COLD_COFFEE, m.MILKSHAKES, m.FREEZO, m.EXTRAS, m.SPECIAL], 1.1)
    footer(c)
    c.showPage()

    y0 = header(c, "FOOD MENU")
    column(c, lx, y0, [m.SAVOURY_L, m.SWEET], 1.12)
    column(c, rx, y0, [m.SAVOURY_R, m.ADDONS], 1.12)
    footer(c)
    c.showPage()
    c.save()


if __name__ == "__main__":
    out = root / "grounded-menu-A4.pdf"
    build(out)
    print("wrote", out)

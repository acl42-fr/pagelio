"""Icônes dessinées à partir de la police Segoe Fluent Icons / MDL2 de Windows."""
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (QColor, QFont, QFontDatabase, QIcon, QLinearGradient, QPainter, QPainterPath, QPixmap,
                           QPolygonF)

GLYPHS = {
    "open": "", "save": "", "saveas": "", "print": "",
    "zoomin": "", "zoomout": "", "undo": "", "redo": "",
    "edit": "", "highlight": "", "text": "", "image": "",
    "delete": "", "rotate": "", "rotateleft": "", "add": "",
    "search": "", "page": "", "lock": "", "unlock": "",
    "cut": "", "copy": "", "doc": "", "ink": "",
    "rect": "", "circle": "", "line": "", "arrow": "",
    "note": "", "stamp": "", "link": "", "hand": "",
    "select": "", "crop": "", "merge": "", "split": "",
    "bookmark": "", "fitpage": "", "fitwidth": "",
    "check": "", "cross": "", "ocr": "", "convert": "",
    "settings": "", "info": "", "date": "", "eraser": "",
    "whiteout": "", "redact": "", "signature": "",
    "underline": "", "strike": "", "field": "",
    "checkbox": "", "watermark": "", "numbers": "",
    "compress": "", "word": "", "export": "", "import": "",
    "flatten": "", "textselect": "", "prev": "", "next": "",
    "first": "", "last": "", "properties": "", "close": "",
    "duplicate": "", "insert": "", "extract": "",
}

GLYPHS.update({"moon": "\uE708", "contrast": "\uE793", "sync": "\uE895", "folder": "\uE838",
               "history": "\uE81C", "windows": "\uE782", "help": "\uE897"})

_font_family = None
CURRENT = {"color": "#2b2b2b"}   # couleur des icônes selon le thème
_cache = {}


def _family():
    global _font_family
    if _font_family is None:
        fams = set(QFontDatabase.families())
        for f in ("Segoe Fluent Icons", "Segoe MDL2 Assets"):
            if f in fams:
                _font_family = f
                break
        else:
            _font_family = ""
    return _font_family


def icon(name, color=None, size=32):
    color = color or CURRENT["color"]
    key = (name, color, size)
    if key in _cache:
        return _cache[key]
    glyph = GLYPHS.get(name)
    fam = _family()
    if not glyph or not fam:
        ic = QIcon()
    else:
        ic = QIcon()
        for c, mode in ((color, QIcon.Normal), ("#a0a0a0", QIcon.Disabled)):
            pm = QPixmap(size, size)
            pm.fill(Qt.transparent)
            p = QPainter(pm)
            p.setRenderHint(QPainter.TextAntialiasing)
            f = QFont(fam)
            f.setPixelSize(int(size * 0.72))
            p.setFont(f)
            p.setPen(QColor(c))
            p.drawText(QRectF(0, 0, size, size), Qt.AlignCenter, glyph)
            p.end()
            ic.addPixmap(pm, mode)
    _cache[key] = ic
    return ic


def app_icon():
    """Icône de l'application : un « P » découpé dans une feuille au coin plié."""
    ic = QIcon()
    for s in (16, 20, 24, 32, 40, 48, 64, 128, 256):
        ic.addPixmap(_app_pixmap(s))
    return ic


def _app_pixmap(s):
    # dessin sur une grille de 32 ; les petites tailles occupent toute la largeur pour rester lisibles
    pm = QPixmap(s, s)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.scale(s / 32, s / 32)
    p.setPen(Qt.NoPen)
    g = QLinearGradient(0, 0, 32, 32)
    g.setColorAt(0, QColor("#14a89a"))
    g.setColorAt(1, QColor("#0b5f73"))
    p.setBrush(g)
    m = 0 if s < 32 else 1
    p.drawRoundedRect(QRectF(m, m, 32 - 2 * m, 32 - 2 * m), 7, 7)
    leaf = QPainterPath()
    leaf.moveTo(8, 6)
    leaf.lineTo(18, 6)
    leaf.lineTo(24, 12)
    leaf.lineTo(24, 17)
    leaf.quadTo(24, 20, 21, 20)
    leaf.lineTo(14, 20)
    leaf.lineTo(14, 26)
    leaf.lineTo(8, 26)
    leaf.closeSubpath()
    leaf.addRect(QRectF(14, 12, 4, 4))   # creux du P (remplissage pair-impair)
    p.setBrush(QColor("white"))
    p.drawPath(leaf)
    p.setBrush(QColor("#ffb84d"))
    p.drawPolygon(QPolygonF([QPointF(18, 6), QPointF(24, 12), QPointF(18, 12)]))
    p.end()
    return pm

"""Détection des zones à remplir d'un PDF sans formulaire : pointillés, lignes, cases, cellules vides."""
import re
import unicodedata

import cv2
import numpy as np
import pymupdf

from .core import to_pdf_rect
from .i18n import L
from .scantable import DPI, is_scan, ocr_words

K = 72 / DPI                       # pixel -> point
LEADERS = set("._…‥·")
# « signature » dans les langues de l'interface
SIGN = re.compile(r"signature|firma|unterschrift|assinatura", re.I)
BOX_CHARS = set("☐□❏❐❑❒\uf0a8\uf06f\uf071\uf072")


class Found:
    """Zone trouvée : rect en coordonnées affichées, kind = text / check / sig, on = cochée d'office."""

    def __init__(self, kind, rect, name="", on=True, dots=False):
        self.kind, self.rect, self.name, self.on = kind, pymupdf.Rect(rect), name, on
        self.dots = dots           # pointillés à masquer sous la saisie
        self.section = ""


# ------------------------------------------------------------------ texte
def _segments(page):
    """Texte de la page en segments (x0, y0, x1, y1, texte, taille, base, morceaux), et suites de pointillés."""
    m = page.rotation_matrix
    rows = []
    for b in page.get_text("rawdict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                for c in s["chars"]:
                    r = (pymupdf.Rect(c["bbox"]) * m).normalize()
                    base = (pymupdf.Point(c["origin"]) * m).y
                    rows.append((base, r, c["c"], s["size"]))
    rows.sort(key=lambda c: (c[0], c[1].x0))
    lines = []
    for c in rows:
        if lines and abs(c[0] - lines[-1][0][0]) < 2.5:
            lines[-1].append(c)
        else:
            lines.append([c])
    segs, runs, boxes = [], [], []
    for line in lines:
        line.sort(key=lambda c: c[1].x0)
        i = 0
        cur = []

        def flush():
            while cur and cur[-1][2].isspace():
                cur.pop()
            if cur:
                segs.append((cur[0][1].x0, min(c[1].y0 for c in cur), cur[-1][1].x1, max(c[1].y1 for c in cur),
                             "".join(c[2] for c in cur), cur[0][3], line[0][0],
                             [(c[1].x0, c[1].x1, c[2]) for c in cur]))
            cur.clear()
        while i < len(line):
            ch = line[i][2]
            if ch in LEADERS:
                j = last = i
                weight = 0
                while j < len(line) and (line[j][2] in LEADERS or line[j][2].isspace()):
                    if line[j][2] in LEADERS:
                        if line[j][1].x0 - line[last][1].x1 > 12:
                            break
                        weight += 3 if line[j][2] == "…" else 1
                        last = j
                    j += 1
                x0, x1 = line[i][1].x0, line[last][1].x1
                if weight >= 5 and x1 - x0 >= 20:
                    flush()
                    after = "".join(c[2] for c in line[last + 1:]).strip()
                    # « Chapitre 1 ......... 12 » : sommaire, pas une zone à remplir
                    if not re.fullmatch(r"\d{1,4}", after):
                        runs.append((x0, x1, line[i][0], line[i][3]))
                    i = last + 1
                    continue
            if ch in BOX_CHARS:
                flush()
                boxes.append(line[i][1])
                i += 1
                continue
            if ch.isspace():
                if cur:
                    cur.append(line[i])
            else:
                if cur:
                    prev = next(c for c in reversed(cur) if not c[2].isspace())
                    if line[i][1].x0 - prev[1].x1 > 40:
                        flush()
                cur.append(line[i])
            i += 1
        flush()
    return segs, runs, boxes


def _ocr_segments(gray, lang):
    """Même chose pour un scan, à partir de l'OCR ; les pointillés sont cherchés dans l'image."""
    words = []
    for x0, y0, x1, y1, t in ocr_words(gray, lang):
        core = re.sub(r"[._…·\-—|]{2,}.*$", "", t).strip("|_—")
        if not re.search(r"\w", core):
            continue
        # « NOM:....... » lu d'un bloc : on ne garde que la largeur du mot
        words.append((x0 * K, y0 * K, (x0 + (x1 - x0) * len(core) / len(t)) * K, y1 * K, core))
    words.sort(key=lambda w: (w[1] + w[3]) / 2)
    lines = []
    for w in words:
        cy = (w[1] + w[3]) / 2
        if lines and abs(cy - lines[-1][0]) < 5:
            lines[-1][1].append(w)
        else:
            lines.append((cy, [w]))
    segs = []
    for _, ws in lines:
        ws.sort()
        cur = [ws[0]]
        for w in ws[1:] + [None]:
            if w is None or w[0] - cur[-1][2] > 25:
                y0, y1 = min(c[1] for c in cur), max(c[3] for c in cur)
                segs.append((cur[0][0], y0, cur[-1][2], y1, " ".join(c[4] for c in cur), min(12, y1 - y0), y1,
                             [(c[0], c[2], c[4] + " ") for c in cur]))
                cur = []
            if w:
                cur.append(w)
    return segs


# ------------------------------------------------------------------ image
def _dotted(bw):
    """Pointillés dessinés ou scannés : au moins 12 petits points alignés et rapprochés."""
    n, _, st, ce = cv2.connectedComponentsWithStats(bw, connectivity=8)
    pts = sorted((float(ce[i][1]), float(ce[i][0])) for i in range(1, n)
                 if 2 <= st[i][2] <= 14 and 2 <= st[i][3] <= 10)
    rows = []
    for y, x in pts:
        if rows and y - rows[-1][0] < 2:
            rows[-1][1].append((x, y))
            rows[-1][0] = y
        else:
            rows.append([y, [(x, y)]])
    out = []
    for _, r in rows:
        r.sort()
        cur = [r[0]]
        for p in r[1:] + [None]:
            if p is None or p[0] - cur[-1][0] > 28:
                if len(cur) >= 12 and cur[-1][0] - cur[0][0] > 85:
                    out.append((cur[0][0] * K, cur[-1][0] * K, float(np.median([c[1] for c in cur])) * K + 0.5))
                cur = []
            if p:
                cur.append(p)
    return out


def _shapes(bw):
    """Cases à cocher, cellules et lignes horizontales isolées, en points."""
    H, W = bw.shape
    checks = []
    cs, hi = cv2.findContours(bw, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    for c, h in zip(cs, hi[0] if hi is not None else []):
        if h[3] < 0:
            continue               # on veut l'intérieur (trou) du carré
        x, y, w, ht = cv2.boundingRect(c)
        if 20 <= w <= 72 and 20 <= ht <= 72 and 0.8 <= w / ht <= 1.25 and cv2.contourArea(c) >= 0.85 * (w - 1) * (ht - 1):
            if (bw[y + 3:y + ht - 3, x + 3:x + w - 3] > 0).mean() < 0.04:
                checks.append(pymupdf.Rect(x - 1, y - 1, x + w + 1, y + ht + 1) * K)
    hm = cv2.morphologyEx(bw, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (60, 1)))
    vm = cv2.morphologyEx(bw, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, 45)))
    grid = cv2.dilate(cv2.bitwise_or(hm, vm), np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.bitwise_not(grid), connectivity=4)
    cells = []
    for i in range(1, n):
        x, y, w, ht, area = st[i]
        if x <= 2 or y <= 2 or x + w >= W - 2 or y + ht >= H - 2:
            continue
        if w < 100 or ht < 36 or area < 0.9 * w * ht:
            continue
        dark = (bw[y + 2:y + ht - 2, x + 2:x + w - 2] > 0).mean()
        cells.append((pymupdf.Rect(x, y, x + w, y + ht) * K, dark))
    lines = []
    near_v = cv2.dilate(vm, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(hm, np.ones((3, 9), np.uint8)), connectivity=8)
    for i in range(1, n):
        x, y, w, ht, _ = st[i]
        if w >= 150 and ht <= 14 and not near_v[y:y + ht, x:x + w].any():
            lines.append((x * K, (x + w) * K, (y + ht / 2) * K))
    return checks, cells, lines, vm, grid


def _split_at(segs, boxes):
    """Coupe les segments à chaque case à cocher : « CONTRAT : [] oui  [] non »."""
    out = []
    for s in segs:
        xs = sorted((b.x0 + b.x1) / 2 for b in boxes if s[1] - 3 < (b.y0 + b.y1) / 2 < s[3] + 3 and s[0] < b.x0 < s[2])
        for a, b in zip([-1e9] + xs, xs + [1e9]):
            p = [c for c in s[7] if a <= (c[0] + c[1]) / 2 < b]
            while p and not p[-1][2].strip():
                p.pop()
            while p and not p[0][2].strip():
                p.pop(0)
            if p:
                out.append((p[0][0], s[1], p[-1][1], s[3], "".join(c[2] for c in p).strip(), s[5], s[6], p))
    return out


# ------------------------------------------------------------------ noms
def _clean(t):
    # sans parenthèses ni barre oblique inverse : elles ont un sens dans la syntaxe PDF
    t = re.sub(r"\([^()]*\)", " ", t) if re.sub(r"\([^()]*\)", "", t).strip(" :.") else t
    t = re.sub(r"\s+", " ", re.sub(r"[()\\\[\]<>/{}%#]", " ", t)).strip(" :.-–—_•*…,;")
    return t if len(t) <= 60 else t[:60].rsplit(" ", 1)[0].strip(" :.-,;")


def _section(segs, x0, y):
    """Titre de la colonne de gauche (« MONSIEUR », « MADAME ») en face ou au-dessus de la ligne."""
    left = [s for s in segs if s[2] < x0 - 40 and s[6] <= y + 3]
    return _clean(max(left, key=lambda s: s[6])[4]) if left else ""


def _label(segs, x0, y):
    """Texte juste à gauche, sur la même ligne -> (nom, début de la ligne)."""
    same = sorted((s for s in segs if abs(s[6] - y) < 5 and s[2] <= x0 + 4), key=lambda s: s[0])
    if same and x0 - same[-1][2] < 60:
        return _clean(same[-1][4]), same[-1][0]
    return "", x0


# ------------------------------------------------------------------ détection
def detect(page, lang="fra"):
    scan = is_scan(page)
    pix = page.get_pixmap(dpi=DPI, colorspace=pymupdf.csGRAY)
    img = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.stride)[:, :pix.width].copy()
    if scan:
        bw = cv2.adaptiveThreshold(img, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 25, 15)
    else:
        bw = ((img < 190) * 255).astype(np.uint8)
    checks, cells, lines, vm, grid = _shapes(bw)
    dotted = _dotted(bw)
    if scan:
        # sans les traits ni les pointillés, l'OCR lit bien mieux les intitulés
        clean = cv2.medianBlur(img, 3)
        clean[grid > 0] = 255
        for x0, x1, y in dotted:
            clean[int((y - 1.6) / K):int((y + 1.6) / K), int((x0 - 0.5) / K):int((x1 + 1) / K)] = 255
        for b in checks:
            clean[int(b.y0 / K) - 3:int(b.y1 / K) + 4, int(b.x0 / K) - 3:int(b.x1 / K) + 4] = 255
        segs, runs, boxes = _ocr_segments(clean, lang), [], []
    else:
        segs, runs, boxes = _segments(page)
    segs = _split_at(segs, checks + boxes)
    old = [(w.rect * page.rotation_matrix).normalize() for w in page.widgets()]
    out = []

    def free(r, margin=0.3):
        """Vrai si la zone ne recouvre pas déjà un champ."""
        for o in old + [f.rect for f in out]:
            i = pymupdf.Rect(r) & o
            if not i.is_empty and i.get_area() > margin * min(pymupdf.Rect(r).get_area(), o.get_area()):
                return False
        return True

    def wall(x, y0, y1):
        """Bord droit utile : premier trait vertical à droite, sinon la marge."""
        band = vm[int(y0 / K):max(int(y0 / K) + 1, int(y1 / K)), int(x / K):]
        cols = np.where((band > 0).mean(0) > 0.6)[0] if band.size else []
        return x + cols[0] * K - 0.8 if len(cols) else max([s[2] for s in segs] + [page.rect.width - 60])

    # cases à cocher
    row_boxes = []
    for r in checks + [b for b in boxes]:
        if free(r):
            out.append(Found("check", r))
            row_boxes.append(out[-1])
    for f in row_boxes:
        r, cy = f.rect, (f.rect.y0 + f.rect.y1) / 2
        mates = [o.rect for o in row_boxes if abs((o.rect.y0 + o.rect.y1) / 2 - cy) < 4]
        nxt = min((o.x0 for o in mates if o.x0 > r.x1), default=1e9)
        first = min(o.x0 for o in mates)
        row = [s for s in segs if s[1] - 3 < cy < s[3] + 3]
        right = [s for s in row if r.x1 - 2 <= s[0] < min(nxt, r.x1 + 25)]
        txt = _clean(right[0][4]) if right else ""
        left = [s for s in row if s[2] <= first + 2]
        grp = _clean(max(left, key=lambda s: s[2])[4]) if left else ""
        f.name = " - ".join(p for p in ((grp, txt) if len(mates) > 1 or not txt else (txt,)) if p) or L("case")
        f.section = _section(segs, max(left, key=lambda s: s[2])[0] if left else r.x0, cy)

    # pointillés tapés au clavier, puis dessinés ou scannés
    dots = [(x0, x1, y + 2.2, size, True) for x0, x1, y, size in runs]
    for x0, x1, y in dotted:
        if any(0 < t[0] - x1 < 30 and t[1] - 2 < y < t[3] + 4 and re.fullmatch(r"\d{1,4}", t[4].strip()) for t in segs):
            continue               # sommaire
        if any(abs(d[2] - 2 - y) < 5 and d[0] < x1 and d[1] > x0 for d in dots):
            continue               # déjà vus comme caractères
        # le « : » de l'intitulé ressemble à un point : commencer après le texte
        x0 = max([x0] + [t[2] + 1 for t in segs if t[0] < x0 and x0 - 3 < t[2] < x0 + 12 and t[1] < y < t[3] + 4])
        dots.append((x0, x1, y + 2, 10, True))
    # lignes tracées : seulement si rien n'est écrit dessus (sinon c'est un soulignement)
    for x0, x1, y in lines:
        over = sum(max(0, min(x1, s[2]) - max(x0, s[0])) for s in segs if y - 9 < (s[1] + s[3]) / 2 < y + 1)
        if over < 0.1 * (x1 - x0):
            dots.append((x0, x1, y - 0.6, 10, False))
    for x0, x1, y, size, dotted in sorted(dots, key=lambda d: (round(d[2]), d[0])):
        name, start = _label(segs, x0, y - 2)
        h = max(10.5, size * 1.12)
        r = pymupdf.Rect(x0, y - h, min(x1, wall(x0, y - h + 2, y)), y)
        if r.width < 20 or not free(r):
            continue
        f = Found("text", r, name, dots=dotted)
        f.section = _section(segs, start, y)
        if not name:
            # ligne sans intitulé : suite du champ du dessus
            up = next((o for o in reversed(out) if o.kind == "text" and 0 < r.y1 - o.rect.y1 < 2.2 * h
                       and o.rect.x1 > r.x0 and o.rect.x0 < r.x1), None)
            if up:
                f.line = getattr(up, "line", 1) + 1
                f.root = getattr(up, "root", up.name)
                f.name = L("{0} ligne {1}", f.root, f.line)
                f.section = up.section
            else:
                above = [s for s in segs if 0 < r.y0 - s[6] + 6 < 25 and s[0] < r.x1 and s[2] > r.x0]
                f.name = _clean(max(above, key=lambda s: s[6])[4]) if above else L("texte")
        if not dotted and r.width > 0.85 * page.rect.width:
            f.on = False           # trait sur toute la page : souvent une simple séparation
        out.append(f)

    # « Nationalité : » suivi de vide
    texts = [f for f in out if f.kind == "text"]
    for s in segs:
        if not s[4].rstrip().endswith(":") or len(s[4]) > 60:
            continue
        r = pymupdf.Rect(s[2] + 4, s[6] + 2.2 - max(10.5, s[5] * 1.12), 0, s[6] + 2.2)
        r.x1 = wall(s[2] + 1, r.y0 + 2, r.y1)
        busy = [o[0] for o in segs if o[0] > s[2] and o[1] < r.y1 - 2 and o[3] > r.y0 + 2]
        if busy or r.width < 60 or not free(r, 0.05):
            continue
        near = [f for f in texts if f.rect.x1 > s[0] and 0 < abs(f.rect.y1 - r.y1) < 2 * s[5]]
        below = [f for f in near if f.rect.y1 > r.y1]
        if any(getattr(f, "line", 0) or f.rect.x0 < s[0] + 10 for f in below):
            continue               # la zone à remplir est la ligne du dessous
        # sûr seulement au milieu d'une liste de champs ; ailleurs, simple proposition décochée
        sure = bool(below) and len(near) > len(below)
        if not sure and any(abs(o[0] - s[0]) < 8 and 0 < o[6] - s[6] < 1.8 * s[5] for o in segs):
            continue               # titre suivi de son texte juste en dessous
        f = Found("text", r, _clean(s[4]), on=sure)
        f.section = _section(segs, s[0], s[6])
        out.append(f)

    # cellules et cadres vides
    for c, dark in cells:
        if dark > 0.004 or any(c.contains(pymupdf.Point((s[0] + s[2]) / 2, (s[1] + s[3]) / 2)) for s in segs):
            continue
        r = c + (1, 1, -1, -1)
        if not free(r, 0.02) or c.get_area() > 0.5 * page.rect.get_area():
            continue
        cy = (r.y0 + r.y1) / 2
        left = [s for s in segs if s[2] <= r.x0 + 2 and s[1] < cy < s[3] + 4]
        top = [s for s in segs if s[3] <= r.y0 + 2 and s[0] < r.x1 and s[2] > r.x0]
        parts = [_clean(max(left, key=lambda s: s[2])[4]) if left else "",
                 _clean(max(top, key=lambda s: s[3])[4]) if top else ""]
        out.append(Found("text", r, " - ".join(p for p in parts if p) or L("cellule")))

    # signature : place libre sous « Signature … »
    for s in segs:
        if not re.match(r"(date et |date and |fecha y |data e )?(signature|firma|unterschrift|assinatura|signed|unterzeichnet)", _clean(s[4]), re.I) or len(s[4]) > 60:
            continue
        y = s[3]
        for o in sorted(segs, key=lambda o: o[1]):
            if o[1] >= y - 2 and o[1] < y + 6 and o[0] < s[0] + 180 and o[2] > s[0]:
                y = o[3]           # « (précédée de la mention…) » juste en dessous
        r = pymupdf.Rect(s[0], y + 4, min(s[0] + 180, page.rect.width - 20), y + 54)
        if r.y1 < page.rect.height - 10 and free(r, 0.02) and not any(
                o[0] < r.x1 and o[2] > r.x0 and o[1] < r.y1 and o[3] > r.y0 for o in segs):
            out.append(Found("sig", r, _clean(s[4])))
    return sorted(out, key=lambda f: (round(f.rect.y1 / 4), f.rect.x0))


def name_all(found, used=()):
    """Noms uniques dans tout le document : deux champs de même nom partageraient leur valeur."""
    flat = [f for fs in found for f in fs]
    count = {}
    for f in flat:
        count[f.name] = count.get(f.name, 0) + 1
    used = set(used)
    for f in flat:
        # le point sépare des niveaux dans un nom de champ PDF
        base = (f"{f.section} - {f.name}" if f.section and count[f.name] > 1 else f.name).replace(".", " ")
        f.label = base   # affiché en bulle d'aide, avec ses accents
        # PyMuPDF écrit mal les accents dans le nom interne
        base = base.replace("œ", "oe").replace("Œ", "OE").replace("’", "'")
        base = unicodedata.normalize("NFKD", base).encode("ascii", "ignore").decode().strip() or "champ"
        name, k = base, 2
        while name in used:
            name = f"{base} {k}"
            k += 1
        used.add(name)
        f.name = name


def create(doc, found):
    """Ajoute au document les zones cochées ; renvoie le nombre de champs créés par page."""
    done = {}
    for pno, fs in enumerate(found):
        page = doc[pno]
        if page.rotation and any(f.on for f in fs):
            page.remove_rotation()   # même aspect, mais sinon la saisie s'écrirait de travers
        for f in fs:
            if not f.on:
                continue
            w = pymupdf.Widget()
            w.field_name = f.name
            w.field_label = f.label
            w.rect = to_pdf_rect(page, f.rect)
            w.text_font = "Helv"
            if f.kind == "check":
                w.field_type = pymupdf.PDF_WIDGET_TYPE_CHECKBOX
                w.field_value = False
            else:
                # « sig » aussi : un clic propose la signature visuelle, alors qu'un vrai champ signature
                # exige un certificat dans Acrobat et s'imprime avec une étiquette « SIGN »
                w.field_type = pymupdf.PDF_WIDGET_TYPE_TEXT
                w.text_fontsize = max(6, min(11, round(f.rect.height * 0.8)))
                if f.rect.height > 30:
                    w.field_flags |= pymupdf.PDF_TX_FIELD_IS_MULTILINE
                    w.text_fontsize = 10
                if f.dots:
                    # fond blanc et trait bas : la saisie reste lisible au lieu de se mêler aux points
                    w.fill_color = (1, 1, 1)
                    w.border_color = (0.6, 0.6, 0.6)
                    w.border_width = 0.5
                    w.border_style = "U"
            page.add_widget(w)
            done[pno] = done.get(pno, 0) + 1
    return done

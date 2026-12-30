"""Régénère COMPOSANTS.md et le dossier licences\\ : .venv\\Scripts\\python.exe tools_licences.py

À relancer après un changement de version ou l'ajout d'une bibliothèque (liste EMBARQUES)."""
import os
import re
import sys
from importlib.metadata import distribution

# bibliothèques présentes dans l'exe : (paquet, licence, site des sources)
EMBARQUES = [
    ("pymupdf", "AGPL-3.0 (ou licence commerciale Artifex)", "https://github.com/pymupdf/PyMuPDF"),
    ("PySide6_Essentials", "LGPL-3.0", "https://code.qt.io/cgit/pyside/pyside-setup.git/"),
    ("PySide6_Addons", "LGPL-3.0", "https://code.qt.io/cgit/pyside/pyside-setup.git/"),
    ("shiboken6", "LGPL-3.0", "https://code.qt.io/cgit/pyside/pyside-setup.git/"),
    ("pdf2docx", "MIT", "https://github.com/ArtifexSoftware/pdf2docx"),
    ("opencv-python-headless", "Apache-2.0", "https://github.com/opencv/opencv-python"),
    ("numpy", "BSD-3-Clause", "https://github.com/numpy/numpy"),
    ("openpyxl", "MIT", "https://foss.heptapod.net/openpyxl/openpyxl"),
    ("et_xmlfile", "MIT", "https://foss.heptapod.net/openpyxl/et_xmlfile"),
    ("python-docx", "MIT", "https://github.com/python-openxml/python-docx"),
    ("python-pptx", "MIT", "https://github.com/scanny/python-pptx"),
    ("xlsxwriter", "BSD-2-Clause", "https://github.com/jmcnamara/XlsxWriter"),
    ("lxml", "BSD-3-Clause", "https://github.com/lxml/lxml"),
    ("pillow", "MIT-CMU", "https://github.com/python-pillow/Pillow"),
    ("fonttools", "MIT", "https://github.com/fonttools/fonttools"),
    ("fire", "Apache-2.0", "https://github.com/google/python-fire"),
    ("termcolor", "MIT", "https://github.com/termcolor/termcolor"),
    ("tabulate", "MIT", "https://github.com/astanin/python-tabulate"),
    ("psutil", "BSD-3-Clause", "https://github.com/giampaolo/psutil"),
    ("PyYAML", "MIT", "https://github.com/yaml/pyyaml"),
    ("typing_extensions", "PSF-2.0", "https://github.com/python/typing_extensions"),
]
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "licences")


def textes(paquet):
    """Textes de licence livrés avec le paquet, sauf la licence commerciale de Qt, qui ne s'applique pas."""
    d = distribution(paquet)
    vus = []
    for f in d.files or []:
        n = str(f).replace("\\", "/")
        if (re.search(r"(licen[sc]e|copying|notice|gpl)[^/]*$", n, re.I)
                and not n.endswith((".py", ".pyc", ".dll", ".exe", ".pyd", ".qm", ".h", ".html"))
                and "Qt-Commercial" not in n):
            t = d.locate_file(f).read_text(encoding="utf-8", errors="replace").strip()
            if t and "\0" not in t and t not in [x for _, x in vus]:
                vus.append((n.rsplit("/", 1)[-1], t))
    return vus


def main():
    lignes = []
    for paquet, lic, url in EMBARQUES:
        ts = textes(paquet)
        if ts:
            nom = f"{paquet}.txt"
            with open(os.path.join(OUT, nom), "w", encoding="utf-8", newline="\n") as f:
                f.write("\n\n".join(f"===== {n} =====\n\n{t}" for n, t in ts) + "\n")
        elif lic.startswith("LGPL"):
            nom = "LGPL-3.0.txt"
        else:
            sys.exit(f"Texte de licence introuvable : {paquet}")
        lignes.append(f"| [{paquet}]({url}) | {distribution(paquet).version} | {lic} | [texte](licences/{nom}) |")
    with open(os.path.join(sys.base_prefix, "LICENSE.txt"), encoding="utf-8") as f, \
            open(os.path.join(OUT, "Python.txt"), "w", encoding="utf-8", newline="\n") as g:
        g.write(f.read())
    v = ".".join(map(str, sys.version_info[:3]))
    lignes.append(f"| [Python](https://github.com/python/cpython) | {v} | PSF-2.0 | [texte](licences/Python.txt) |")
    import pymupdf
    qt = distribution("PySide6_Essentials").version
    with open(os.path.join(ROOT, "COMPOSANTS.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(f"""# Composants tiers

PDF Studio est distribué sous licence [AGPL-3.0](LICENSE). Il embarque les composants ci-dessous, chacun sous sa
propre licence. Liste générée par `tools_licences.py`.

| Composant | Version | Licence | Texte |
|---|---|---|---|
{chr(10).join(lignes)}

## Inclus dans ces composants
- **MuPDF {pymupdf.VersionFitz}** (AGPL-3.0, Artifex), moteur PDF de PyMuPDF, avec Tesseract OCR (Apache-2.0) :
  <https://github.com/ArtifexSoftware/mupdf>
- **Qt {qt}** (LGPL-3.0, The Qt Company), interface graphique : <https://code.qt.io/cgit/qt/>. Les bibliothèques Qt sont
  des fichiers séparés dans `_internal\\PySide6` : tu peux les remplacer par ta propre version compatible.
  La LGPL complète la [GPL-3.0](licences/GPL-3.0.txt).

## Données
- **Langues OCR** du dossier `tessdata` (Apache-2.0, projet Tesseract) : <https://github.com/tesseract-ocr/tessdata>,
  [texte](licences/Apache-2.0.txt)

## Outils de construction
- **PyInstaller** (GPL-2.0 avec exception pour les programmes produits) : <https://github.com/pyinstaller/pyinstaller>
- **Inno Setup** (installeur) : <https://jrsoftware.org/isinfo.php>

## Utilisé mais non fourni
- **LibreOffice**, s'il est installé sur le PC, pour convertir les documents Office en PDF.
""")


if __name__ == "__main__":
    main()

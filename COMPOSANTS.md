# Composants tiers

PDF Studio est distribué sous licence [AGPL-3.0](LICENSE). Il embarque les composants ci-dessous, chacun sous sa
propre licence. Liste générée par `tools_licences.py`.

| Composant | Version | Licence | Texte |
|---|---|---|---|
| [pymupdf](https://github.com/pymupdf/PyMuPDF) | 2.2 | AGPL-3.0 (ou licence commerciale Artifex) | [texte](licences/pymupdf.txt) |
| [PySide6_Essentials](https://code.qt.io/cgit/pyside/pyside-setup.git/) | 6.12.1 | LGPL-3.0 | [texte](licences/LGPL-3.0.txt) |
| [PySide6_Addons](https://code.qt.io/cgit/pyside/pyside-setup.git/) | 6.12.1 | LGPL-3.0 | [texte](licences/LGPL-3.0.txt) |
| [shiboken6](https://code.qt.io/cgit/pyside/pyside-setup.git/) | 6.12.1 | LGPL-3.0 | [texte](licences/LGPL-3.0.txt) |
| [pdf2docx](https://github.com/ArtifexSoftware/pdf2docx) | 0.5.13 | MIT | [texte](licences/pdf2docx.txt) |
| [opencv-python-headless](https://github.com/opencv/opencv-python) | 5.1.0.95 | Apache-2.0 | [texte](licences/opencv-python-headless.txt) |
| [numpy](https://github.com/numpy/numpy) | 2.5.5 | BSD-3-Clause | [texte](licences/numpy.txt) |
| [openpyxl](https://foss.heptapod.net/openpyxl/openpyxl) | 3.1.5 | MIT | [texte](licences/openpyxl.txt) |
| [et_xmlfile](https://foss.heptapod.net/openpyxl/et_xmlfile) | 2.0.0 | MIT | [texte](licences/et_xmlfile.txt) |
| [python-docx](https://github.com/python-openxml/python-docx) | 1.2.0 | MIT | [texte](licences/python-docx.txt) |
| [python-pptx](https://github.com/scanny/python-pptx) | 1.0.2 | MIT | [texte](licences/python-pptx.txt) |
| [xlsxwriter](https://github.com/jmcnamara/XlsxWriter) | 3.3.5 | BSD-2-Clause | [texte](licences/xlsxwriter.txt) |
| [lxml](https://github.com/lxml/lxml) | 6.2.1 | BSD-3-Clause | [texte](licences/lxml.txt) |
| [pillow](https://github.com/python-pillow/Pillow) | 13.0.0 | MIT-CMU | [texte](licences/pillow.txt) |
| [fonttools](https://github.com/fonttools/fonttools) | 4.69.1 | MIT | [texte](licences/fonttools.txt) |
| [fire](https://github.com/google/python-fire) | 0.7.1 | Apache-2.0 | [texte](licences/fire.txt) |
| [termcolor](https://github.com/termcolor/termcolor) | 3.4.0 | MIT | [texte](licences/termcolor.txt) |
| [tabulate](https://github.com/astanin/python-tabulate) | 0.10.0 | MIT | [texte](licences/tabulate.txt) |
| [psutil](https://github.com/giampaolo/psutil) | 7.2.2 | BSD-3-Clause | [texte](licences/psutil.txt) |
| [PyYAML](https://github.com/yaml/pyyaml) | 6.0.4 | MIT | [texte](licences/PyYAML.txt) |
| [typing_extensions](https://github.com/python/typing_extensions) | 4.16.0 | PSF-2.0 | [texte](licences/typing_extensions.txt) |
| [Python](https://github.com/python/cpython) | 3.12.10 | PSF-2.0 | [texte](licences/Python.txt) |

## Inclus dans ces composants
- **MuPDF 1.28.6** (AGPL-3.0, Artifex), moteur PDF de PyMuPDF, avec Tesseract OCR (Apache-2.0) :
  <https://github.com/ArtifexSoftware/mupdf>
- **Qt 6.12.1** (LGPL-3.0, The Qt Company), interface graphique : <https://code.qt.io/cgit/qt/>. Les bibliothèques Qt sont
  des fichiers séparés dans `_internal\PySide6` : tu peux les remplacer par ta propre version compatible.
  La LGPL complète la [GPL-3.0](licences/GPL-3.0.txt).

## Données
- **Langues OCR** du dossier `tessdata` (Apache-2.0, projet Tesseract) : <https://github.com/tesseract-ocr/tessdata>,
  [texte](licences/Apache-2.0.txt)

## Outils de construction
- **PyInstaller** (GPL-2.0 avec exception pour les programmes produits) : <https://github.com/pyinstaller/pyinstaller>
- **Inno Setup** (installeur) : <https://jrsoftware.org/isinfo.php>

## Utilisé mais non fourni
- **LibreOffice**, s'il est installé sur le PC, pour convertir les documents Office en PDF.

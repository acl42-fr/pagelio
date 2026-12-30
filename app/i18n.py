"""Langue de l'interface. Le français du code sert de clé : L("Ouvrir") -> « Open », « Abrir »…

La langue est lue une seule fois, au démarrage. Les choix de listes restent en français dans le code et les
réglages ; seul leur affichage est traduit (voir Form.combo)."""
import json
import os
import sys

LANGS = {"fr": "Français", "en": "English", "es": "Español", "de": "Deutsch", "it": "Italiano",
         "pt": "Português"}


def _choose():
    from PySide6.QtCore import QLocale, QSettings
    for code in (os.environ.get("PDFSTUDIO_LANG"), QSettings("ACL", "PDFStudio").value("lang", "")):
        if code in LANGS:
            return code
    code = QLocale.system().name()[:2]   # première utilisation : langue de Windows
    return code if code in LANGS else "en"


def load(code):
    if code == "fr":
        return {}
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    try:
        with open(os.path.join(base, "langues", f"{code}.json"), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


LANG = _choose()
_TEXTS = load(LANG)


def L(text, *args):
    """Texte dans la langue choisie ; {0}, {1}… sont remplacés par args.

    « ##précision » distingue deux sens d'un même mot français et n'est jamais affiché."""
    t = _TEXTS.get(text) or text.split("##")[0]
    return t.format(*args) if args else t

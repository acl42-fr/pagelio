"""Contrôle les traductions : .venv\\Scripts\\python.exe tools_langues.py

Relève les textes L("…") du code et les choix de listes, puis signale ceux qui manquent dans langues\\*.json,
ceux qui ne servent plus et les {0}, {1}… qui ne correspondent pas."""
import ast
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))


def keys():
    """Textes à traduire, dans l'ordre du code."""
    out = {}
    for path in sorted(glob.glob(os.path.join(ROOT, "app", "*.py"))):
        with open(path, encoding="utf-8") as f:
            tree = ast.parse(f.read())
        for n in ast.walk(tree):
            if isinstance(n, ast.Call):
                name = getattr(n.func, "attr", getattr(n.func, "id", ""))
                if name == "L" and n.args and isinstance(n.args[0], ast.Constant):
                    out[n.args[0].value] = 1
    # choix gardés en français dans le code et traduits à l'affichage
    from app import dialogs as D
    lists = [["Largeur", "Page entière", "Après la page courante", "Avant la page courante", "À la fin", "Au début",
              "À la fin du document", "APPROUVÉ", "PAYÉ", "REÇU", "REFUSÉ", "CONFIDENTIEL", "URGENT", "COPIE",
              "BROUILLON", "VU", "À TRAITER", "BON POUR ACCORD", "Bas centre", "Bas droite", "Bas gauche",
              "Haut centre", "Haut droite", "Haut gauche", "Une page par fichier", "Toutes les N pages",
              "Selon des plages", "Selon les signets (niveau 1)", "Léger (images 200 dpi)", "Moyen (images 150 dpi)",
              "Fort (images 100 dpi)", "Maximal (images 72 dpi)", "Français", "Anglais", "Français + Anglais",
              "Toutes", "Page courante", "Pages choisies", "Couleur", "Noir et blanc", "Adapter à la feuille",
              "Taille réelle"],
             list(D.BlankPageDialog.SIZES), [n for n, _ in D.PrintDialog.DUPLEX], [n for n, _ in D.EditLineDialog.FONTS],
             ["La langue changera au prochain démarrage.\n\nRedémarrer PDF Studio maintenant ?", "Redémarrer",
              "Plus tard"]]
    for lst in lists:
        out.update(dict.fromkeys(lst, 1))
    return list(out)


def check():
    ks, bad = keys(), []
    for path in sorted(glob.glob(os.path.join(ROOT, "langues", "*.json"))):
        lang = os.path.basename(path)
        with open(path, encoding="utf-8") as f:
            t = json.load(f)
        marks = lambda s: sorted(re.findall(r"\{\w*(?::[^}]*)?\}", s))
        bad += [f"{lang} manque : {k!r}" for k in ks if k not in t]
        bad += [f"{lang} inutile : {k!r}" for k in t if k not in ks]
        bad += [f"{lang} repères différents : {k!r}" for k in ks if k in t and marks(k) != marks(t[k])]
        bad += [f"{lang} vide : {k!r}" for k in t if not t[k].strip()]
    return bad


if __name__ == "__main__":
    pb = check()
    print("\n".join(pb) or f"{len(keys())} textes, traductions complètes.")
    sys.exit(bool(pb))

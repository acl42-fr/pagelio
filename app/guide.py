"""Mode d'emploi intégré (F1)."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QTextBrowser, QListWidget, QPushButton

from .i18n import L

# (titre, contenu HTML) — une section par tâche courante
SECTIONS = [
    (L("Démarrer"), L("""
<p>Ouvre un PDF avec <b>Ouvrir</b> (Ctrl+O), en le <b>glissant</b> dans la fenêtre, ou par un clic droit
sur le fichier &gt; <i>Ouvrir avec</i> &gt; PDF Studio.
Si l'appli est déjà ouverte, le PDF s'ajoute en <b>onglet</b> dans la même fenêtre.</p>
<p>Le <b>ruban</b> en haut regroupe les outils par onglet. Le <b>panneau de gauche</b> affiche les pages,
signets, commentaires, champs de formulaire et la recherche.</p>
<p>Tout se défait avec <b>Ctrl+Z</b> et se refait avec <b>Ctrl+Y</b>. <b>Échap</b> revient à l'outil Main.
Pense à <b>enregistrer</b> (Ctrl+S) : un point ● devant le nom de l'onglet signale des modifications.</p>""")),
    (L("Remplir un formulaire"), L("""
<p><b>Formulaire avec zones grises</b> : clique dans une zone et tape. <b>Tab</b> passe à la zone suivante,
<b>Entrée</b> valide. Les cases se cochent d'un clic.</p>
<p><b>Formulaire papier scanné</b> (pas de zones) : onglet <i>Remplir et signer</i> &gt; <b>Ajouter du texte</b>,
puis clique à l'endroit voulu. <b>Coche</b>, <b>Croix</b> et <b>Date</b> se posent d'un clic.</p>
<p><b>Détecter les champs</b> transforme un PDF sans zones (même scanné) en vrai formulaire : l'aperçu montre
les zones trouvées, en <b>vert</b> celles qui seront créées, en <b>gris</b> les incertaines. Clique sur une zone pour
l'ajouter ou l'enlever, puis valide. Pour en ajouter une à la main, trace-la avec <b>Champ texte</b> ou
<b>Champ case</b>. Les cases oui et non sont indépendantes : rien n'empêche de cocher les deux.</p>
<p><b>Aplatir le formulaire</b> fige les réponses et les commentaires dans la page avant un envoi : ils ne sont plus modifiables.
Garde une copie si tu dois encore le remplir.</p>
<p>Un texte ajouté se <b>déplace</b> avec l'outil <i>Sélection</i> (glisser), se <b>modifie</b> par double-clic
et se <b>supprime</b> avec Suppr.</p>""")),
    (L("Signer"), L("""
<p>Onglet <i>Remplir et signer</i> &gt; <b>Signer</b>. La première fois, crée ta signature :</p>
<ul><li><b>Dessiner</b> à la souris ou au stylet ;</li>
<li><b>Taper</b> ton nom dans une écriture manuscrite ;</li>
<li><b>Importer une image</b> (photo ou scan sur fond blanc : le fond devient transparent).</li></ul>
<p>Elle est enregistrée pour les fois suivantes. Ensuite <b>clique</b> pour la poser, ou <b>trace un cadre</b>
pour choisir sa taille. Dans un champ « Signature » d'un formulaire, un clic propose directement de signer.</p>""")),
    (L("Modifier le texte"), L("""
<p>Onglet <i>Modifier</i> &gt; <b>Modifier le texte</b>, puis clique sur le paragraphe à changer : corrige-le dans
la fenêtre et valide. La police d'origine est réutilisée si elle est installée sur le PC.</p>
<p><b>Masquer (blanc)</b> cache une zone sous un rectangle blanc, mais le texte reste dessous.
Pour <b>supprimer vraiment</b> une information sensible : <b>Caviarder</b> (ou <i>Caviarder une recherche</i>),
puis <b>Appliquer le caviardage</b>, puis enregistrer.</p>
<p>Aussi : ajouter une <b>image</b>, un <b>lien</b>, un <b>filigrane</b>, des <b>numéros de page</b>, <b>recadrer</b>.</p>""")),
    (L("Commenter"), L("""
<p>Onglet <i>Commenter</i> : <b>Surligner</b>, <b>Souligner</b>, <b>Barrer</b> (glisse sur le texte),
<b>Note</b>, <b>Dessin libre</b>, formes, flèches et <b>Tampons</b> (APPROUVÉ, PAYÉ…).</p>
<p>Couleur, épaisseur et opacité se règlent à droite du ruban. Tous les commentaires sont listés dans le
panneau <i>Commentaires</i>.</p>""")),
    (L("Pages"), L("""
<p>Dans le panneau <i>Pages</i>, <b>glisse les miniatures</b> pour réordonner ; clic droit pour pivoter,
dupliquer, extraire ou supprimer (Ctrl ou Maj pour en sélectionner plusieurs).</p>
<p>Onglet <i>Pages</i> : insérer une page vierge ou un fichier, <b>Fusionner</b> plusieurs PDF,
<b>Fractionner</b> (par page, par plages, par signets), tout mettre au format A4. Un fichier déjà présent
n'est jamais écrasé : le nouveau est numéroté « (2) ».</p>""")),
    (L("Convertir"), L("""
<p>Onglet <i>Convertir</i> : PDF vers <b>Word</b>, <b>Excel</b>, PowerPoint, images, texte…</p>
<p><b>Créer un PDF</b> à partir d'images, de documents Word/Excel/PowerPoint (LibreOffice nécessaire), de texte.</p>
<p><b>OCR</b> : sur un document scanné, rend le texte sélectionnable et recherchable. À faire avant de
convertir un scan en Word ou de chercher dedans.</p>
<p><b>Scan vers Excel</b> : pas besoin d'OCR, la conversion lit elle-même les tableaux scannés (même de
travers ou en paysage). Vérifie les chiffres : la lecture d'un scan peut faire des erreurs.</p>""")),
    (L("Imprimer"), L("""
<p><b>Imprimer</b> (Ctrl+P) : choisis l'imprimante, les pages (ex. 1-3,5), le nombre de copies, la couleur ou le
<b>noir et blanc</b>, et l'ajustement à la feuille.</p>
<p><b>Recto verso</b> : bord long pour tourner les pages comme un livre, bord court comme un calendrier. Le choix est
grisé si l'imprimante ne le propose pas. L'imprimante, le recto verso et la couleur sont retenus.</p>""")),
    (L("Protéger"), L("""
<p><b>Enregistrer protégé</b> (onglet Accueil) ou <i>Protéger</i> &gt; <b>Interdire la modification</b> :
choisis un mot de passe de protection et les droits laissés (remplir, imprimer, copier). Un mot de passe
d'ouverture est facultatif.</p>
<p>Un PDF protégé que tu modifies puis enregistres (Ctrl+S) <b>garde sa protection</b>. L'<b>OCR</b>, la
<b>réduction de taille</b> et le <b>format A4</b> l'enlèvent : l'appli te prévient à l'enregistrement.</p>
<p><b>Retirer la protection</b> enregistre le PDF sans mot de passe ni restrictions. Si la modification est interdite,
il faut le mot de passe de protection.</p>
<p><b>Réduire la taille</b> compresse les images d'un PDF trop lourd pour un e-mail.</p>""")),
    (L("Paramètres"), L("""
<p><b>Mode nuit</b> pour l'interface, <b>Pages sombres</b> pour lire dans le noir, zoom à l'ouverture,
réouverture des documents de la dernière session, <b>langue</b> de l'appli.</p>
<p><b>Intégrer à Windows</b> : menu Démarrer et « Ouvrir avec » ; pour en faire le lecteur PDF par défaut,
Windows demande de le choisir dans ses paramètres.</p>
<p><b>Mises à jour</b> : l'appli vérifie au démarrage et propose d'installer la nouvelle version.</p>""")),
    (L("Raccourcis"), L("""
<table cellpadding="4">
<tr><td><b>Ctrl+O / Ctrl+S</b></td><td>Ouvrir / Enregistrer</td></tr>
<tr><td><b>Ctrl+P</b></td><td>Imprimer</td></tr>
<tr><td><b>Ctrl+Z / Ctrl+Y</b></td><td>Annuler / Rétablir</td></tr>
<tr><td><b>Ctrl+F</b></td><td>Rechercher</td></tr>
<tr><td><b>Ctrl+molette</b></td><td>Zoom</td></tr>
<tr><td><b>Ctrl+1 / Ctrl+0</b></td><td>Largeur / Page entière</td></tr>
<tr><td><b>Échap</b></td><td>Outil Main</td></tr>
<tr><td><b>V / T / E / X</b></td><td>Sélection / Sélection du texte / Modifier le texte / Ajouter du texte</td></tr>
<tr><td><b>U / N / D</b></td><td>Surligner / Note / Dessin libre</td></tr>
<tr><td><b>F1</b></td><td>Ce mode d'emploi</td></tr>
</table>""")),
]


class GuideDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(L("Mode d'emploi — PDF Studio"))
        self.resize(820, 560)
        lay = QVBoxLayout(self)
        h = QHBoxLayout()
        self.menu = QListWidget()
        self.menu.setFixedWidth(190)
        self.menu.addItems([t for t, _ in SECTIONS])
        self.text = QTextBrowser()
        self.text.setOpenExternalLinks(True)
        self.text.document().setDefaultStyleSheet("p, li { line-height: 140%; } h2 { color: #c42b1c; }")
        self.menu.currentRowChanged.connect(self.show_section)
        h.addWidget(self.menu)
        h.addWidget(self.text, 1)
        lay.addLayout(h)
        b = QPushButton(L("Fermer"))
        b.clicked.connect(self.accept)
        hb = QHBoxLayout()
        hb.addStretch()
        hb.addWidget(b)
        lay.addLayout(hb)
        self.menu.setCurrentRow(0)

    def show_section(self, i):
        if 0 <= i < len(SECTIONS):
            t, html = SECTIONS[i]
            self.text.setHtml(f"<h2>{t}</h2>{html}")

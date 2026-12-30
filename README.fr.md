<p align="center"><img src="assets/pdfstudio.png" width="96" alt="Icône de Pagelio"></p>

# Pagelio

**Un éditeur PDF libre et gratuit pour Windows.** Modifiez, remplissez, signez, convertissez et protégez vos PDF. Vos documents sont traités sur votre PC et ne sont jamais envoyés en ligne.

[**Télécharger l'installateur**](https://github.com/acl42-fr/pagelio/releases/latest) · [English version](README.md)

![Modification d'un PDF dans Pagelio](docs/edit-fr.png)

## Ce qu'il fait

- **Modifier** : réécrire un paragraphe existant, ajouter du texte, des images et des liens, recadrer, ajouter un filigrane ou des numéros de page.
- **Remplir et signer** : remplir les champs d'un formulaire, ou transformer un PDF sans champs (même scanné) en formulaire à remplir. Signature dessinée, tapée ou importée.
- **Caviarder** : supprimer définitivement un texte ou une image sensible, pas seulement le cacher.
- **Commenter** : surligner, souligner, notes, formes, flèches et tampons.
- **Organiser les pages** : réordonner, pivoter, extraire, insérer, fusionner et fractionner.
- **Convertir** : PDF vers Word, Excel, PowerPoint, images, texte, HTML ou Markdown, et images, texte ou fichiers Office vers PDF.
- **OCR** : rendre le texte des scans recherchable (français et anglais).
- **Protéger** : mot de passe AES-256 et permissions, réduction de la taille du fichier.

L'interface existe en français, anglais, espagnol, allemand, italien et portugais, avec un mode nuit.

| Détecter les champs d'un PDF simple | Puis le remplir |
|---|---|
| ![Détection des champs](docs/fields-fr.png) | ![Formulaire rempli](docs/fill-fr.png) |

![Mode nuit](docs/dark-fr.png)

## Installer

1. Téléchargez `Pagelio-Setup-X.exe` depuis la [dernière version](https://github.com/acl42-fr/pagelio/releases/latest).
2. Lancez-le. Aucun droit administrateur n'est nécessaire. Une version `.zip` est aussi proposée.

Développé et testé sous Windows 11. L'installateur **n'est pas signé numériquement** : Windows SmartScreen peut afficher un avertissement « éditeur inconnu ».

La conversion de fichiers Office en PDF nécessite [LibreOffice](https://fr.libreoffice.org/).

## À savoir

- **La signature est uniquement visuelle.** Ce n'est pas une signature électronique avec certificat.
- **Internet** sert uniquement à vérifier les mises à jour sur GitHub au démarrage (désactivable dans les Paramètres) et à les télécharger.
- Les traductions n'ont pas été relues par des personnes dont c'est la langue. Les corrections sont bienvenues.

## Vos retours

Un bug, une idée ? [Ouvrez un ticket](https://github.com/acl42-fr/pagelio/issues). N'y joignez pas de PDF confidentiel : les tickets sont publics.

## Licence

[AGPL-3.0](LICENSE), sans aucune garantie. Copyright (C) 2026 ACL. Composants tiers : [COMPOSANTS.md](COMPOSANTS.md). Compiler depuis les sources : [DEVELOPPEMENT.md](DEVELOPPEMENT.md).

Pagelio s'appelait « PDF Studio » jusqu'à la version 1.4.0. Il n'est pas lié au logiciel PDF Studio de Qoppa Software.

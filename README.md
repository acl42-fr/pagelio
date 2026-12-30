<p align="center"><img src="assets/pdfstudio.png" width="96" alt="Pagelio icon"></p>

# Pagelio

**A free, open-source PDF editor for Windows.** Edit, fill in, sign, convert and protect your PDFs. Your documents are processed on your PC and never uploaded.

[**Download the installer**](https://github.com/acl42-fr/pagelio/releases/latest) · [Version française](README.fr.md)

![Editing a PDF in Pagelio](docs/edit-en.png)

## What it does

- **Edit**: rewrite an existing paragraph, add text, images and links, crop, add a watermark or page numbers.
- **Fill in and sign**: fill in form fields, or turn a PDF without fields (even a scan) into a fillable form. Draw, type or import your signature.
- **Redact**: permanently remove sensitive text and images, not just cover them.
- **Comment**: highlight, underline, notes, shapes, arrows and stamps.
- **Organize pages**: reorder, rotate, extract, insert, merge and split.
- **Convert**: PDF to Word, Excel, PowerPoint, images, text, HTML or Markdown, and images, text or Office files to PDF.
- **OCR**: make scanned pages searchable (French and English).
- **Protect**: AES-256 password and permissions, file size reduction.

The interface is available in English, French, Spanish, German, Italian and Portuguese, with a night mode.

| Detect fields in a flat PDF | Then fill it in |
|---|---|
| ![Field detection](docs/fields-en.png) | ![Filled form](docs/fill-en.png) |

![Night mode](docs/dark-en.png)

## Install

1. Download `Pagelio-Setup-X.exe` from the [latest release](https://github.com/acl42-fr/pagelio/releases/latest).
2. Run it. No administrator rights needed. A `.zip` version is also available.

Developed and tested on Windows 11. The installer is **not code-signed**, so Windows SmartScreen may show an "unknown publisher" warning.

Converting Office files to PDF requires [LibreOffice](https://www.libreoffice.org/).

## Good to know

- **Signatures are visual only.** They are not certificate-based digital signatures.
- **Internet access** is only used to check for updates on GitHub at startup (can be turned off in Settings) and to download them.
- Translations have not been reviewed by native speakers. Corrections are welcome.

## Feedback

Found a bug or have an idea? [Open an issue](https://github.com/acl42-fr/pagelio/issues). Please do not attach confidential PDFs: issues are public.

## License

[AGPL-3.0](LICENSE), without any warranty. Copyright (C) 2026 ACL. Third-party components: [COMPOSANTS.md](COMPOSANTS.md) (in French). Building from source: [DEVELOPPEMENT.md](DEVELOPPEMENT.md) (in French).

Pagelio was called "PDF Studio" up to version 1.4.0. It is not affiliated with Qoppa Software's PDF Studio.

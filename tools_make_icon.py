"""Génère assets/pagelio.ico (toutes les tailles) et pagelio.png à partir de l'icône dessinée par l'application."""
import io
import sys
from PIL import Image
from PySide6.QtCore import QBuffer
from PySide6.QtWidgets import QApplication
from app.icons import _app_pixmap


def image(s):
    b = QBuffer()
    b.open(QBuffer.WriteOnly)
    _app_pixmap(s).save(b, "PNG")
    return Image.open(io.BytesIO(b.data().data()))


app = QApplication(sys.argv)
sizes = (16, 20, 24, 32, 40, 48, 64, 128, 256)
imgs = [image(s) for s in sizes]
imgs[-1].save("assets/pagelio.ico", sizes=[(s, s) for s in sizes], append_images=imgs[:-1])
imgs[-1].save("assets/pagelio.png")

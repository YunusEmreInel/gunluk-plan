"""gunluk.ico üretir (16–256 px, her boyut ayrı çizilir; PNG gömülü ICO).

Kullanım:  python tools/make_icon.py
"""
import os
import struct
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QBuffer, QByteArray, QIODevice, QPointF, QRectF, Qt
from PySide6.QtGui import (QBrush, QColor, QGuiApplication, QImage, QLinearGradient, QPainter,
                           QPainterPath, QPen, QRadialGradient)

SIZES = [16, 20, 24, 32, 40, 48, 64, 128, 256]
A1, A2 = QColor("#8B6CFF"), QColor("#FF6FB5")
INK = QColor("#1B1530")


def draw(size: int) -> QImage:
    img = QImage(size, size, QImage.Format_ARGB32)
    img.fill(Qt.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    p.scale(size / 256, size / 256)

    # arka plan: yuvarlak kare, çapraz degrade + üst parıltı
    bg = QRectF(12, 12, 232, 232)
    g = QLinearGradient(bg.topLeft(), bg.bottomRight())
    g.setColorAt(0, A1)
    g.setColorAt(1, A2)
    p.setPen(Qt.NoPen)
    p.setBrush(g)
    p.drawRoundedRect(bg, 58, 58)
    shine = QRadialGradient(QPointF(80, 40), 190)
    shine.setColorAt(0, QColor(255, 255, 255, 70))
    shine.setColorAt(1, QColor(255, 255, 255, 0))
    p.setBrush(shine)
    p.drawRoundedRect(bg, 58, 58)

    if size <= 32:
        # küçük boyut: sadece kalın tik
        p.setPen(QPen(QColor("white"), 30, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        p.drawPolyline([QPointF(70, 132), QPointF(110, 172), QPointF(188, 88)])
        p.end()
        return img

    # kağıt kart
    card = QRectF(54, 50, 148, 164)
    p.setBrush(QColor(0, 0, 0, 45))
    p.drawRoundedRect(card.translated(0, 6), 26, 26)
    p.setBrush(QColor("#FFFFFF"))
    p.drawRoundedRect(card, 26, 26)

    # 3 satır: iki işaretli, biri boş
    for i, checked in enumerate((True, True, False)):
        cy = 92 + i * 42
        circle = QRectF(76, cy - 13, 26, 26)
        if checked:
            cg = QLinearGradient(circle.topLeft(), circle.bottomRight())
            cg.setColorAt(0, A1)
            cg.setColorAt(1, A2)
            p.setPen(Qt.NoPen)
            p.setBrush(cg)
            p.drawEllipse(circle)
            p.setPen(QPen(QColor("white"), 5, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            p.drawPolyline([QPointF(83, cy + 1), QPointF(88, cy + 6), QPointF(96, cy - 5)])
            line_color = QColor("#C9C2DC")
        else:
            p.setBrush(Qt.NoBrush)
            p.setPen(QPen(QColor("#B7AED0"), 4))
            p.drawEllipse(circle.adjusted(2, 2, -2, -2))
            line_color = QColor("#8F86A8")
        p.setPen(QPen(line_color, 10, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(QPointF(116, cy), QPointF(180 - i * 14, cy))

    # köşede pin (rutin görevleri temsil eder)
    p.save()
    p.translate(196, 58)
    p.rotate(35)
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(0, 0, 0, 50))
    p.drawEllipse(QRectF(-20, -18, 40, 40))
    p.setBrush(QColor("#FFC94D"))
    p.drawEllipse(QRectF(-20, -22, 40, 40))
    p.setBrush(QColor(255, 255, 255, 120))
    p.drawEllipse(QRectF(-11, -15, 14, 12))
    p.setPen(QPen(INK, 6, Qt.SolidLine, Qt.RoundCap))
    p.drawLine(QPointF(0, 18), QPointF(0, 42))
    p.restore()

    p.end()
    return img


def png_bytes(img: QImage) -> bytes:
    ba = QByteArray()
    buf = QBuffer(ba)
    buf.open(QIODevice.WriteOnly)
    img.save(buf, "PNG")
    return bytes(ba)


def write_ico(path: Path) -> None:
    blobs = [(s, png_bytes(draw(s))) for s in SIZES]
    header = struct.pack("<HHH", 0, 1, len(blobs))
    offset = 6 + 16 * len(blobs)
    entries, data = b"", b""
    for s, blob in blobs:
        dim = 0 if s >= 256 else s
        entries += struct.pack("<BBBBHHII", dim, dim, 0, 0, 1, 32, len(blob), offset + len(data))
        data += blob
    path.write_bytes(header + entries + data)


if __name__ == "__main__":
    app = QGuiApplication(sys.argv)
    root = Path(__file__).resolve().parent.parent
    write_ico(root / "gunluk.ico")
    draw(256).save(str(root / "tools" / "icon_preview.png"))
    print("ok")

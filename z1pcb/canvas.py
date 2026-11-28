"""Zoomable 2D canvas (Y up, mm)."""

from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QFrame, QGraphicsItem, QGraphicsScene, QGraphicsView

CANVAS = '#15171b'


class View(QGraphicsView):
    cursor_mm = Signal(float, float)
    picked = Signal(float, float)  # a click in pick mode, in mm

    def __init__(self):
        super().__init__()
        self.setScene(QGraphicsScene(self))
        self.setRenderHints(QPainter.Antialiasing)
        self.setDragMode(QGraphicsView.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.AnchorUnderMouse)
        self.setBackgroundBrush(QColor(CANVAS))
        self.setFrameShape(QFrame.NoFrame)
        self.setMouseTracking(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)  # panning is by dragging
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scale(1, -1)  # Gerber Y up
        self.pick_mode = False

    def set_pick_mode(self, on):
        """Clicks pick things on the board instead of dragging the view."""
        self.pick_mode = on
        self.setDragMode(QGraphicsView.NoDrag if on else QGraphicsView.ScrollHandDrag)
        self.viewport().setCursor(Qt.CrossCursor if on else Qt.OpenHandCursor)

    def mouseReleaseEvent(self, e):
        super().mouseReleaseEvent(e)
        if self.pick_mode and e.button() == Qt.LeftButton:
            p = self.mapToScene(e.position().toPoint())
            self.picked.emit(p.x(), p.y())

    def wheelEvent(self, e):
        f = 1.2 if e.angleDelta().y() > 0 else 1 / 1.2
        self.scale(f, f)

    def mouseMoveEvent(self, e):
        p = self.mapToScene(e.position().toPoint())
        self.cursor_mm.emit(p.x(), p.y())
        super().mouseMoveEvent(e)

    def fit(self):
        """Show everything drawn. Hidden items and screen-sized labels (they ignore the zoom) do not count."""
        r = QRectF()
        for it in self.scene().items():
            if it.isVisible() and not it.flags() & QGraphicsItem.ItemIgnoresTransformations:
                r = r.united(it.sceneBoundingRect())
        if not r.isEmpty():
            self.fitInView(r.adjusted(-4, -4, 4, 4), Qt.KeepAspectRatio)

    def zoom(self, f):
        self.scale(f, f)

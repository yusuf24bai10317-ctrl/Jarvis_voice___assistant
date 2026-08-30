"""
Retro oscilloscope / terminal interface.

Signature element: a live waveform trace (the assistant's 'voice made
visible') inside a CRT-style console frame, with scanlines, status LEDs,
and a teletype transcript log. All monospace, no gradients-on-black-orb
cliche — leans fully into an analog-hardware aesthetic.

State -> color:
  idle       -> dim amber   (standby)
  listening  -> phosphor green (mic live)
  thinking   -> cyan        (processing / network)
  speaking   -> bright amber (output)
"""
import sys
import math
import random
from PyQt5.QtWidgets import QWidget, QApplication, QVBoxLayout, QHBoxLayout, QTextEdit, QLabel
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QObject
from PyQt5.QtGui import QPainter, QColor, QPen, QFont, QFontDatabase

# ---------- Palette ----------
BG = QColor(10, 15, 12)
PANEL_BORDER = QColor(36, 50, 42)
AMBER_DIM = QColor(140, 95, 10)
AMBER = QColor(255, 176, 0)
GREEN = QColor(57, 255, 106)
CYAN = QColor(79, 216, 255)
TEXT_DIM = QColor(92, 107, 95)

STATE_COLOR = {
    "idle": AMBER_DIM,
    "listening": GREEN,
    "thinking": CYAN,
    "speaking": AMBER,
}

MONO_STACK = "Cascadia Code, Consolas, Courier New, monospace"


class Signals(QObject):
    state_changed = pyqtSignal(str)
    transcript_changed = pyqtSignal(str)


class ScopeWidget(QWidget):
    """The oscilloscope waveform — the assistant's 'face'."""

    def __init__(self):
        super().__init__()
        self.state = "idle"
        self.tick = 0
        self.setMinimumHeight(160)
        self.samples = [0.0] * 120

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._animate)
        self.timer.start(40)

    def set_state(self, state):
        self.state = state

    def _next_sample(self):
        t = self.tick
        if self.state == "idle":
            return math.sin(t * 0.05) * 0.15
        if self.state == "listening":
            return math.sin(t * 0.4) * 0.5 + random.uniform(-0.4, 0.4)
        if self.state == "thinking":
            return math.sin(t * 0.15) * 0.6
        if self.state == "speaking":
            return math.sin(t * 0.3) * 0.7 * (0.6 + 0.4 * math.sin(t * 0.05))
        return 0.0

    def _animate(self):
        self.tick += 1
        self.samples.pop(0)
        self.samples.append(self._next_sample())
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        mid = h / 2

        # grid
        grid_pen = QPen(QColor(30, 42, 34))
        grid_pen.setWidth(1)
        painter.setPen(grid_pen)
        for gx in range(0, w, 30):
            painter.drawLine(gx, 0, gx, h)
        for gy in range(0, h, 30):
            painter.drawLine(0, gy, w, gy)
        painter.setPen(QPen(QColor(45, 60, 50), 1))
        painter.drawLine(0, int(mid), w, int(mid))

        color = STATE_COLOR[self.state]
        step = w / (len(self.samples) - 1)

        # glow: layered strokes, wide+faint to thin+bright
        for width_px, alpha in [(7, 25), (4, 60), (2, 160), (1, 255)]:
            pen = QPen(QColor(color.red(), color.green(), color.blue(), alpha))
            pen.setWidth(width_px)
            painter.setPen(pen)
            points = [
                (i * step, mid - s * (h * 0.4)) for i, s in enumerate(self.samples)
            ]
            for i in range(len(points) - 1):
                x1, y1 = points[i]
                x2, y2 = points[i + 1]
                painter.drawLine(int(x1), int(y1), int(x2), int(y2))


class ScanlineOverlay(QWidget):
    """Subtle CRT scanline texture drawn over the whole console."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)

    def paintEvent(self, event):
        painter = QPainter(self)
        pen = QPen(QColor(0, 0, 0, 40))
        pen.setWidth(1)
        painter.setPen(pen)
        for y in range(0, self.height(), 3):
            painter.drawLine(0, y, self.width(), y)


class LedRow(QWidget):
    LABELS = ["MIC", "NET", "SYS"]
    ACTIVE_FOR = {"MIC": "listening", "NET": "thinking", "SYS": "speaking"}

    def __init__(self):
        super().__init__()
        self.state = "idle"
        self.setFixedHeight(28)

    def set_state(self, state):
        self.state = state
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        font = QFont(MONO_STACK, 9)
        painter.setFont(font)

        x = 0
        for label in self.LABELS:
            is_active = self.ACTIVE_FOR.get(label) == self.state
            color = STATE_COLOR[self.state] if is_active else QColor(40, 50, 42)
            painter.setBrush(color)
            painter.setPen(Qt.NoPen)
            painter.drawRect(x, 8, 10, 10)
            painter.setPen(TEXT_DIM if not is_active else color)
            painter.drawText(x + 16, 17, label)
            x += 70


class ConsoleFrame(QWidget):
    def __init__(self):
        super().__init__()
        self.setStyleSheet(f"background-color: rgb({BG.red()},{BG.green()},{BG.blue()});")

        title = QLabel("JARVIS TERMINAL")
        title.setStyleSheet(
            f"color: rgb({AMBER.red()},{AMBER.green()},{AMBER.blue()}); "
            f"font-family: {MONO_STACK}; font-size: 15px; font-weight: bold; "
            "letter-spacing: 3px; padding: 4px 0;"
        )

        self.status_label = QLabel("STANDBY // say the wake word")
        self.status_label.setStyleSheet(
            f"color: rgb({TEXT_DIM.red()},{TEXT_DIM.green()},{TEXT_DIM.blue()}); "
            f"font-family: {MONO_STACK}; font-size: 11px; letter-spacing: 1px;"
        )

        self.scope = ScopeWidget()
        self.leds = LedRow()

        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setStyleSheet(
            f"background-color: rgb(6,10,7); color: rgb({GREEN.red()},{GREEN.green()},{GREEN.blue()}); "
            f"font-family: {MONO_STACK}; font-size: 12px; border: 1px solid rgb("
            f"{PANEL_BORDER.red()},{PANEL_BORDER.green()},{PANEL_BORDER.blue()}); padding: 8px;"
        )
        self.log.setFixedHeight(160)

        top_row = QHBoxLayout()
        top_row.addWidget(title)
        top_row.addStretch()

        layout = QVBoxLayout()
        layout.addLayout(top_row)
        layout.addWidget(self.status_label)
        layout.addWidget(self.scope)
        layout.addWidget(self.leds)
        layout.addWidget(self.log)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(10)
        self.setLayout(layout)

        self.overlay = ScanlineOverlay(self)
        self.overlay.show()

    def resizeEvent(self, event):
        self.overlay.setGeometry(self.rect())
        self.overlay.raise_()
        super().resizeEvent(event)

    def set_state(self, state):
        self.scope.set_state(state)
        self.leds.set_state(state)
        labels = {
            "idle": "STANDBY // say the wake word",
            "listening": "LISTENING // mic live",
            "thinking": "PROCESSING // querying local model",
            "speaking": "OUTPUT // speaking",
        }
        self.status_label.setText(labels.get(state, state.upper()))
        color = STATE_COLOR[state]
        self.status_label.setStyleSheet(
            f"color: rgb({color.red()},{color.green()},{color.blue()}); "
            f"font-family: {MONO_STACK}; font-size: 11px; letter-spacing: 1px;"
        )

    def append_transcript(self, text):
        if text.startswith("You:"):
            self.log.append(f'<span style="color: rgb(79,216,255);">&gt; {text[4:].strip()}</span>')
        elif text == "...":
            self.log.append('<span style="color: rgb(92,107,95);">&gt; ...</span>')
        else:
            self.log.append(f'<span style="color: rgb(57,255,106);">&lt; {text}</span>')
        self.log.verticalScrollBar().setValue(self.log.verticalScrollBar().maximum())


class AssistantWindow(ConsoleFrame):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Jarvis")
        self.resize(460, 480)

        self.signals = Signals()
        self.signals.state_changed.connect(self.set_state)
        self.signals.transcript_changed.connect(self.append_transcript)


def run_gui(assistant_logic_starter):
    """
    assistant_logic_starter: a function that takes the Signals object
    and starts the voice loop in a background thread.
    """
    app = QApplication(sys.argv)
    window = AssistantWindow()
    window.show()
    assistant_logic_starter(window.signals)
    sys.exit(app.exec_())

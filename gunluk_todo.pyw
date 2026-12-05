"""Günlük Plan — masaüstü yapılacaklar listesi.

Çalıştırma:  pythonw gunluk_todo.pyw
Veriler:     %APPDATA%\\GunlukTodo\\data.json
Kısayollar:  Ctrl+← / Ctrl+→ gün değiştir, Ctrl+T bugüne dön, Ctrl+N yeni görev
"""
from __future__ import annotations

import os
import sys
import traceback
from datetime import date, timedelta
from pathlib import Path
from string import Template

sys.path.insert(0, str(Path(__file__).resolve().parent))

# pythonw konsol göstermez; hatalar sessizce kaybolmasın diye dosyaya yaz.
LOG_PATH = Path(os.environ.get("APPDATA") or Path.home()) / "GunlukTodo" / "error.log"


def _log_exception(exc_type, exc, tb):
    try:
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with LOG_PATH.open("a", encoding="utf-8") as f:
            f.write(f"--- {date.today()} ---\n")
            f.write("".join(traceback.format_exception(exc_type, exc, tb)))
    except Exception:
        pass


sys.excepthook = _log_exception

from PySide6.QtCore import QDate, QLocale, QPoint, Qt, QTimer
from PySide6.QtGui import QAction, QFont, QKeySequence, QShortcut, QTextCharFormat, QColor
from PySide6.QtWidgets import (
    QApplication, QCalendarWidget, QCheckBox, QComboBox, QDialog, QFrame, QHBoxLayout,
    QLabel, QLineEdit, QMainWindow, QMenu, QMessageBox, QProgressBar, QPushButton,
    QScrollArea, QStackedWidget, QVBoxLayout, QWidget, QWidgetAction,
)

from store import ALL_DAYS, Store

MONTHS = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz",
          "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
DAYS = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
SHORT = ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"]

THEMES = {
    "Gece Moru": dict(bg="#13111C", surface="#1E1A2E", surface2="#2A2440", text="#ECE8F7",
                      muted="#8E86A8", accent="#9D7BFF", accent2="#FF7BC0", border="#322B4A",
                      danger="#FF6B81", on_accent="#13111C"),
    "Okyanus": dict(bg="#0B1620", surface="#12222F", surface2="#1A3142", text="#E3F1F8",
                    muted="#7C99AA", accent="#3DD6D0", accent2="#4D9FFF", border="#1F3A4D",
                    danger="#FF7A7A", on_accent="#0B1620"),
    "Orman": dict(bg="#101712", surface="#18221B", surface2="#213025", text="#E6F0E7",
                  muted="#87A08C", accent="#7DD87F", accent2="#E6C35C", border="#2A3B2E",
                  danger="#F27D72", on_accent="#101712"),
    "Gün Batımı": dict(bg="#1C1214", surface="#2A1A1D", surface2="#3A2327", text="#FBEAE4",
                       muted="#B08D88", accent="#FF8A5B", accent2="#FFC857", border="#45292D",
                       danger="#FF6B81", on_accent="#1C1214"),
    "Kağıt": dict(bg="#F4F1EA", surface="#FFFFFF", surface2="#EFEAE0", text="#2B2722",
                  muted="#8A8276", accent="#D9663F", accent2="#3F7DD9", border="#E2DCCF",
                  danger="#D64545", on_accent="#FFFFFF"),
}

QSS = Template("""
* { font-family: "Segoe UI", "Segoe UI Emoji"; }
QWidget { color: $text; font-size: 14px; }
QMainWindow, #root, QDialog { background: $bg; }
QToolTip { background: $surface2; color: $text; border: 1px solid $border; padding: 4px 8px; }

#header {
  background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 $surface2, stop:1 $surface);
  border: 1px solid $border; border-radius: 20px;
}
#appName { color: $muted; font-size: 12px; font-weight: 700; letter-spacing: 2px; }
#dayName { font-size: 26px; font-weight: 700; }
#dateText { color: $muted; font-size: 14px; }
#relTag { background: $accent; color: $on_accent; border-radius: 10px; padding: 3px 12px;
          font-size: 12px; font-weight: 700; }
#relTag[other="true"] { background: $surface2; color: $text; border: 1px solid $border; }
#progressText { color: $muted; font-size: 12px; }

QPushButton#nav {
  background: $surface; border: 1px solid $border; border-radius: 12px;
  min-width: 38px; max-width: 38px; min-height: 38px; max-height: 38px; font-size: 18px;
}
QPushButton#nav:hover { border-color: $accent; color: $accent; }
QPushButton#todayBtn {
  background: $surface; border: 1px solid $border; border-radius: 12px;
  padding: 0 14px; min-height: 38px; font-weight: 600;
}
QPushButton#todayBtn:hover { border-color: $accent; color: $accent; }
QPushButton#todayBtn:disabled { color: $muted; border-color: $border; }

QProgressBar { background: $surface; border: none; border-radius: 5px;
               min-height: 10px; max-height: 10px; }
QProgressBar::chunk { border-radius: 5px;
  background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 $accent, stop:1 $accent2); }

QScrollArea, #listHost { background: transparent; border: none; }
QScrollBar:vertical { background: transparent; width: 8px; margin: 2px; }
QScrollBar::handle:vertical { background: $surface2; border-radius: 4px; min-height: 30px; }
QScrollBar::handle:vertical:hover { background: $muted; }
QScrollBar::add-line, QScrollBar::sub-line, QScrollBar::add-page, QScrollBar::sub-page
  { background: none; height: 0; }

#section { color: $muted; font-size: 11px; font-weight: 700; letter-spacing: 1.5px;
           padding: 6px 4px 0 4px; }
#empty { color: $muted; font-size: 14px; padding: 30px; }
#celebrate { color: $accent; font-size: 14px; font-weight: 600; padding: 8px; }

#row { background: $surface; border: 1px solid $border; border-radius: 11px; }
#row:hover { border-color: $accent; }
#row[pinned="true"] { border-left: 3px solid $accent2; }
#row[done="true"] { background: transparent; }
#taskTitle { font-size: 13px; }
#taskTitle[done="true"] { color: $muted; }
#taskSub { color: $accent2; font-size: 10px; font-weight: 600; }
#rowEditor { padding: 2px 6px; font-size: 13px; border-radius: 6px; }

QPushButton#check {
  border: 2px solid $muted; border-radius: 10px; background: transparent;
  min-width: 16px; max-width: 16px; min-height: 16px; max-height: 16px;
  color: $on_accent; font-weight: 900; font-size: 10px; padding: 0;
}
QPushButton#check:hover { border-color: $accent; }
QPushButton#check:checked { background: $accent; border-color: $accent; }

QPushButton#icon {
  background: transparent; border: none; border-radius: 8px; color: $muted;
  min-width: 24px; max-width: 24px; min-height: 24px; max-height: 24px; font-size: 11px;
}
QPushButton#icon:hover { background: $surface2; color: $text; }
QPushButton#icon[active="true"] { color: $accent2; }
QPushButton#icon[danger="true"]:hover { color: $danger; }

QLineEdit { background: $surface; border: 1px solid $border; border-radius: 10px;
            padding: 6px 10px; selection-background-color: $accent; selection-color: $on_accent; }
QLineEdit:focus { border-color: $accent; }
QLineEdit#input { border-radius: 12px; padding: 9px 12px; font-size: 14px; }

QPushButton#add {
  background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 $accent, stop:1 $accent2);
  color: $on_accent; border: none; border-radius: 14px;
  min-width: 42px; min-height: 42px; font-size: 22px; font-weight: 700;
}
QPushButton#add:hover { border: 2px solid $text; }
QPushButton#pinToggle {
  background: $surface; border: 1px solid $border; border-radius: 14px;
  min-width: 42px; min-height: 42px; font-size: 16px; color: $muted;
}
QPushButton#pinToggle:hover { border-color: $accent2; }
QPushButton#pinToggle:checked { background: $accent2; border-color: $accent2; color: $on_accent; }
#hint { color: $muted; font-size: 11px; }

QPushButton#moveBtn {
  background: transparent; border: 1px dashed $accent; color: $accent; border-radius: 12px;
  padding: 8px 12px; font-weight: 600;
}
QPushButton#moveBtn:hover { background: $surface; }

QComboBox#theme { background: $surface; border: 1px solid $border; border-radius: 10px;
                  padding: 4px 10px; min-height: 24px; }
QComboBox#theme:hover { border-color: $accent; }
QComboBox#theme::drop-down { border: none; width: 18px; }
QComboBox QAbstractItemView { background: $surface; border: 1px solid $border;
  selection-background-color: $surface2; selection-color: $text; outline: none; padding: 4px; }

QMenu { background: $surface; border: 1px solid $border; border-radius: 10px; padding: 6px; }
QMenu::item { padding: 8px 18px; border-radius: 6px; }
QMenu::item:selected { background: $surface2; }
QMenu::separator { height: 1px; background: $border; margin: 4px 8px; }

QCalendarWidget QWidget { alternate-background-color: $surface2; }
QCalendarWidget QAbstractItemView:enabled { background: $surface; color: $text;
  selection-background-color: $accent; selection-color: $on_accent; outline: none; }
QCalendarWidget QAbstractItemView:disabled { color: $muted; }
QCalendarWidget #qt_calendar_navigationbar { background: $surface2; }
QCalendarWidget QToolButton { color: $text; background: transparent; padding: 4px 8px;
  border-radius: 6px; font-weight: 600; }
QCalendarWidget QToolButton:hover { background: $surface; }
QCalendarWidget QSpinBox { background: $surface; color: $text; border: none; }

QCheckBox { spacing: 8px; }
QCheckBox::indicator { width: 18px; height: 18px; border: 2px solid $muted; border-radius: 6px; }
QCheckBox::indicator:checked { background: $accent; border-color: $accent; }
QPushButton#dlg { background: $surface; border: 1px solid $border; border-radius: 10px;
                  padding: 7px 14px; }
QPushButton#dlg:hover { border-color: $accent; }
QPushButton#dlgPrimary { background: $accent; color: $on_accent; border: none;
                         border-radius: 10px; padding: 8px 16px; font-weight: 700; }
""")


def days_label(days: list[int]) -> str:
    s = sorted(days)
    if s == ALL_DAYS:
        return "Her gün"
    if s == [0, 1, 2, 3, 4]:
        return "Hafta içi"
    if s == [5, 6]:
        return "Hafta sonu"
    return ", ".join(SHORT[d] for d in s)


def relative_label(day: date) -> tuple[str, bool]:
    diff = (day - date.today()).days
    if diff == 0:
        return "Bugün", False
    if diff == 1:
        return "Yarın", True
    if diff == -1:
        return "Dün", True
    return (f"{diff} gün sonra" if diff > 0 else f"{-diff} gün önce"), True


def style_title_bar(win: QWidget, pal: dict) -> None:
    """Windows başlık çubuğunu temanın renklerine boya (Win11; Win10'da koyu mod)."""
    if sys.platform != "win32":
        return
    try:
        import ctypes
        from ctypes import wintypes

        def colorref(hex_color: str) -> int:
            c = QColor(hex_color)
            return c.red() | (c.green() << 8) | (c.blue() << 16)

        hwnd = wintypes.HWND(int(win.winId()))
        dwm = ctypes.windll.dwmapi
        dark = ctypes.c_int(1 if QColor(pal["bg"]).lightness() < 128 else 0)
        dwm.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(dark), ctypes.sizeof(dark))  # koyu mod
        for attr, key in ((35, "bg"), (36, "text"), (34, "border")):  # başlık, yazı, kenarlık
            val = wintypes.DWORD(colorref(pal[key]))
            dwm.DwmSetWindowAttribute(hwnd, attr, ctypes.byref(val), ctypes.sizeof(val))
    except Exception:
        pass


def repolish(w: QWidget) -> None:
    w.style().unpolish(w)
    w.style().polish(w)


# --------------------------------------------------------------------------- dialogs
class DaysDialog(QDialog):
    def __init__(self, parent, title: str, days: list[int]):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setModal(True)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 18, 20, 18)
        lay.setSpacing(12)
        info = QLabel("Bu görev hangi günlerde görünsün?")
        info.setObjectName("dateText")
        lay.addWidget(info)

        grid = QHBoxLayout()
        self.boxes = []
        for i, name in enumerate(SHORT):
            cb = QCheckBox(name)
            cb.setChecked(i in days)
            self.boxes.append(cb)
            grid.addWidget(cb)
        lay.addLayout(grid)

        quick = QHBoxLayout()
        for label, preset in (("Her gün", ALL_DAYS), ("Hafta içi", [0, 1, 2, 3, 4]),
                              ("Hafta sonu", [5, 6])):
            b = QPushButton(label)
            b.setObjectName("dlg")
            b.clicked.connect(lambda _=False, p=preset: self._apply(p))
            quick.addWidget(b)
        quick.addStretch()
        lay.addLayout(quick)

        ok = QPushButton("Kaydet")
        ok.setObjectName("dlgPrimary")
        ok.clicked.connect(self._accept)
        row = QHBoxLayout()
        row.addStretch()
        row.addWidget(ok)
        lay.addLayout(row)

    def _apply(self, preset):
        for i, cb in enumerate(self.boxes):
            cb.setChecked(i in preset)

    def _accept(self):
        if not self.selected():
            QMessageBox.information(self, "Günlük Plan", "En az bir gün seçmelisin.")
            return
        self.accept()

    def selected(self) -> list[int]:
        return [i for i, cb in enumerate(self.boxes) if cb.isChecked()]


# --------------------------------------------------------------------------- task row
class TaskRow(QFrame):
    def __init__(self, win: "MainWindow", task):
        super().__init__()
        self.win, self.task = win, task
        self.setObjectName("row")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setProperty("pinned", task.pinned)
        self.setProperty("done", task.done)
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self._context_menu)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(12, 6, 6, 6)
        lay.setSpacing(10)

        self.check = QPushButton("✓" if task.done else "")
        self.check.setObjectName("check")
        self.check.setCheckable(True)
        self.check.setChecked(task.done)
        self.check.setCursor(Qt.PointingHandCursor)
        self.check.setToolTip("Tamamlandı olarak işaretle")
        self.check.clicked.connect(lambda c: win.toggle_done(task.id, c))
        lay.addWidget(self.check, 0, Qt.AlignVCenter)

        text_col = QVBoxLayout()
        text_col.setSpacing(0)
        self.title = QLabel()
        # Görev metni HTML olarak yorumlanmasın (ör. <img src=...> yazılırsa düz metin kalsın)
        self.title.setTextFormat(Qt.PlainText)
        self.title.setText(task.title)
        self.title.setObjectName("taskTitle")
        self.title.setWordWrap(True)
        self.title.setProperty("done", task.done)
        self.title.setToolTip("Düzenlemek için çift tıkla")
        if task.done:
            f = self.title.font()
            f.setStrikeOut(True)
            self.title.setFont(f)
        self.editor = QLineEdit(task.title)
        self.editor.setObjectName("rowEditor")
        self.editor.returnPressed.connect(self._commit_edit)
        self.editor.editingFinished.connect(self._commit_edit)
        self.editor.hide()  # gizli düzenleyici satır yüksekliğini büyütmesin
        text_col.addWidget(self.title)
        text_col.addWidget(self.editor)
        # "Her gün" zaten RUTİNLER başlığından belli; sadece özel günlerde etiket göster
        if task.pinned and sorted(task.days) != ALL_DAYS:
            sub = QLabel("📌 " + days_label(task.days))
            sub.setObjectName("taskSub")
            text_col.addWidget(sub)
        lay.addLayout(text_col, 1)

        pin = QPushButton("📌")
        pin.setObjectName("icon")
        pin.setProperty("active", task.pinned)
        pin.setCursor(Qt.PointingHandCursor)
        pin.setToolTip("Pini kaldır (bugünden itibaren tekrarlanmasın)" if task.pinned
                       else "Pinle — bu günden itibaren her gün göster")
        pin.clicked.connect(lambda: win.toggle_pin(task))
        lay.addWidget(pin, 0, Qt.AlignVCenter)

        dele = QPushButton("✕")
        dele.setObjectName("icon")
        dele.setProperty("danger", True)
        dele.setCursor(Qt.PointingHandCursor)
        dele.setToolTip("Sil")
        dele.clicked.connect(lambda: win.delete_task(task, dele))
        lay.addWidget(dele, 0, Qt.AlignVCenter)
        self._editing = False

    def mouseDoubleClickEvent(self, e):
        self.start_edit()

    def start_edit(self):
        self._editing = True
        self.editor.setText(self.task.title)
        self.title.hide()
        self.editor.show()
        self.editor.setFocus()
        self.editor.selectAll()

    def _commit_edit(self):
        if not self._editing:
            return
        self._editing = False
        text = self.editor.text().strip()
        if text and text != self.task.title:
            self.win.rename(self.task.id, text)
        else:
            self.editor.hide()
            self.title.show()

    def _context_menu(self, pos):
        m = QMenu(self)
        m.addAction("✏️  Düzenle", self.start_edit)
        if self.task.pinned:
            m.addAction("📅  Günleri ayarla…", lambda: self.win.edit_days(self.task))
            m.addAction("📌  Pini kaldır", lambda: self.win.toggle_pin(self.task))
        else:
            m.addAction("📌  Pinle (her gün)", lambda: self.win.toggle_pin(self.task))
            m.addAction("📅  Belirli günlerde tekrarla…", lambda: self.win.pin_with_days(self.task))
            m.addAction("➡️  Yarına taşı", lambda: self.win.move_to_tomorrow(self.task))
        m.addSeparator()
        m.addAction("🗑  Sil", lambda: self.win.delete_task(self.task, self))
        m.exec(self.mapToGlobal(pos))


# --------------------------------------------------------------------------- main window
class MainWindow(QMainWindow):
    def __init__(self, store: Store):
        super().__init__()
        self.store = store
        self.day = date.today()
        self._today_seen = date.today()
        self.setWindowTitle("Günlük Plan")
        self.setMinimumSize(380, 480)

        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)
        outer = QVBoxLayout(root)
        outer.setContentsMargins(18, 16, 18, 16)
        outer.setSpacing(14)

        # ---- üst bar
        top = QHBoxLayout()
        app_name = QLabel("GÜNLÜK PLAN")
        app_name.setObjectName("appName")
        top.addWidget(app_name)
        top.addStretch()
        self.theme_box = QComboBox()
        self.theme_box.setObjectName("theme")
        self.theme_box.addItems(THEMES.keys())
        self.theme_box.setToolTip("Tema")
        self.theme_box.currentTextChanged.connect(self.apply_theme)
        top.addWidget(self.theme_box)
        outer.addLayout(top)

        # ---- başlık kartı
        header = QFrame()
        header.setObjectName("header")
        h = QVBoxLayout(header)
        h.setContentsMargins(18, 14, 18, 14)
        h.setSpacing(10)

        line1 = QHBoxLayout()
        name_col = QVBoxLayout()
        name_col.setSpacing(0)
        self.day_name = QLabel()
        self.day_name.setObjectName("dayName")
        self.date_text = QLabel()
        self.date_text.setObjectName("dateText")
        name_col.addWidget(self.day_name)
        name_col.addWidget(self.date_text)
        line1.addLayout(name_col, 1)
        self.rel_tag = QLabel()
        self.rel_tag.setObjectName("relTag")
        line1.addWidget(self.rel_tag, 0, Qt.AlignTop)
        h.addLayout(line1)

        nav = QHBoxLayout()
        nav.setSpacing(8)
        prev_b = QPushButton("‹")
        prev_b.setObjectName("nav")
        prev_b.setToolTip("Önceki gün (Ctrl+←)")
        prev_b.clicked.connect(lambda: self.shift(-1))
        next_b = QPushButton("›")
        next_b.setObjectName("nav")
        next_b.setToolTip("Sonraki gün (Ctrl+→)")
        next_b.clicked.connect(lambda: self.shift(1))
        self.today_b = QPushButton("Bugün")
        self.today_b.setObjectName("todayBtn")
        self.today_b.clicked.connect(self.go_today)
        cal_b = QPushButton("📅")
        cal_b.setObjectName("nav")
        cal_b.setToolTip("Takvimden gün seç")
        cal_b.clicked.connect(lambda: self.open_calendar(cal_b))
        for b in (prev_b, next_b, self.today_b, cal_b):
            b.setCursor(Qt.PointingHandCursor)
        nav.addWidget(prev_b)
        nav.addWidget(next_b)
        nav.addWidget(self.today_b)
        nav.addStretch()
        nav.addWidget(cal_b)
        h.addLayout(nav)

        self.progress = QProgressBar()
        self.progress.setTextVisible(False)
        self.progress_text = QLabel()
        self.progress_text.setObjectName("progressText")
        h.addWidget(self.progress)
        h.addWidget(self.progress_text)
        outer.addWidget(header)

        # ---- liste
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        host = QWidget()
        host.setObjectName("listHost")
        self.list_lay = QVBoxLayout(host)
        self.list_lay.setContentsMargins(0, 0, 4, 0)
        self.list_lay.setSpacing(5)
        self.scroll.setWidget(host)
        outer.addWidget(self.scroll, 1)

        # ---- ekleme çubuğu
        add_row = QHBoxLayout()
        add_row.setSpacing(8)
        self.input = QLineEdit()
        self.input.setObjectName("input")
        self.input.setPlaceholderText("Yeni görev ekle…")
        self.input.returnPressed.connect(self.add_from_input)
        self.pin_toggle = QPushButton("📌")
        self.pin_toggle.setObjectName("pinToggle")
        self.pin_toggle.setCheckable(True)
        self.pin_toggle.setCursor(Qt.PointingHandCursor)
        self.pin_toggle.setToolTip("Açıkken eklenen görev bu günden itibaren her gün görünür")
        self.pin_toggle.toggled.connect(self._update_hint)
        add_b = QPushButton("+")
        add_b.setObjectName("add")
        add_b.setCursor(Qt.PointingHandCursor)
        add_b.setToolTip("Ekle (Enter)")
        add_b.clicked.connect(self.add_from_input)
        add_row.addWidget(self.input, 1)
        add_row.addWidget(self.pin_toggle)
        add_row.addWidget(add_b)
        outer.addLayout(add_row)
        self.hint = QLabel()
        self.hint.setObjectName("hint")
        self.hint.setWordWrap(True)
        outer.addWidget(self.hint)

        # ---- kısayollar
        QShortcut(QKeySequence("Ctrl+Left"), self, activated=lambda: self.shift(-1))
        QShortcut(QKeySequence("Ctrl+Right"), self, activated=lambda: self.shift(1))
        QShortcut(QKeySequence("Ctrl+T"), self, activated=self.go_today)
        QShortcut(QKeySequence("Ctrl+N"), self, activated=self.input.setFocus)

        # gece yarısı geçince "bugün"ü güncelle
        self.clock = QTimer(self)
        self.clock.timeout.connect(self._tick)
        self.clock.start(60_000)

        theme = store.get_setting("theme", "Gece Moru")
        self.theme_box.setCurrentText(theme if theme in THEMES else "Gece Moru")
        self.apply_theme(self.theme_box.currentText())
        self._restore_geometry(store.get_setting("geometry"))
        self.refresh()

    def _restore_geometry(self, geo):
        """Pencereyi ekrana sığdır: görev çubuğunun altına ya da ekran dışına taşmasın."""
        from PySide6.QtCore import QRect
        saved = isinstance(geo, list) and len(geo) == 4 and all(isinstance(v, int) for v in geo)
        screen = (QApplication.screenAt(QPoint(geo[0] + 40, geo[1] + 20)) if saved else None) \
            or QApplication.primaryScreen()
        avail = screen.availableGeometry()  # görev çubuğu hariç alan
        title_h, margin = 40, 12             # başlık çubuğu payı + kenar boşluğu
        max_h = avail.height() - title_h - 2 * margin
        max_w = avail.width() - 2 * margin
        w = min(geo[2] if saved else 460, max_w)
        h = min(geo[3] if saved else 680, max_h)
        w, h = max(w, min(self.minimumWidth(), max_w)), max(h, min(self.minimumHeight(), max_h))
        if saved:
            x, y = geo[0], geo[1]
        else:  # ortala
            x = avail.x() + (avail.width() - w) // 2
            y = avail.y() + title_h + (avail.height() - title_h - h) // 2
        # (x, y) iç alanın sol üstü; pencerenin tamamı görünür alanda kalsın
        x = max(avail.left() + margin, min(x, avail.right() - margin - w))
        y = max(avail.top() + title_h + margin, min(y, avail.bottom() - margin - h))
        self.setGeometry(QRect(x, y, w, h))

    # ---------------------------------------------------------------- tema
    def apply_theme(self, name: str):
        pal = THEMES.get(name, THEMES["Gece Moru"])
        QApplication.instance().setStyleSheet(QSS.substitute(pal))
        self.palette_now = pal
        style_title_bar(self, pal)
        if self.store.get_setting("theme") != name:
            self.store.set_setting("theme", name)

    # ---------------------------------------------------------------- gezinme
    def shift(self, n: int):
        self.day += timedelta(days=n)
        self.refresh()

    def go_today(self):
        self.day = date.today()
        self.refresh()

    def _tick(self):
        today = date.today()
        if today != self._today_seen:
            if self.day == self._today_seen:
                self.day = today
            self._today_seen = today
            self.refresh()

    def open_calendar(self, anchor: QWidget):
        menu = QMenu(self)
        cal = QCalendarWidget()
        cal.setGridVisible(False)
        cal.setVerticalHeaderFormat(QCalendarWidget.NoVerticalHeader)
        cal.setFirstDayOfWeek(Qt.Monday)
        cal.setLocale(QLocale(QLocale.Turkish, QLocale.Turkey))
        cal.setSelectedDate(QDate(self.day.year, self.day.month, self.day.day))
        self._mark_calendar(cal, cal.yearShown(), cal.monthShown())
        cal.currentPageChanged.connect(lambda y, m: self._mark_calendar(cal, y, m))

        def picked(qd: QDate):
            self.day = date(qd.year(), qd.month(), qd.day())
            menu.close()
            self.refresh()

        cal.clicked.connect(picked)
        act = QWidgetAction(menu)
        act.setDefaultWidget(cal)
        menu.addAction(act)
        pos = anchor.mapToGlobal(anchor.rect().bottomRight())
        menu.exec(QPoint(pos.x() - menu.sizeHint().width(), pos.y() + 6))

    def _mark_calendar(self, cal: QCalendarWidget, year: int, month: int):
        pal = self.palette_now
        cal.setDateTextFormat(QDate(), QTextCharFormat())
        d = date(year, month, 1)
        while d.month == month:
            done, total = self.store.progress(d)
            if total:
                fmt = QTextCharFormat()
                fmt.setFontWeight(QFont.Bold)
                fmt.setForeground(QColor(pal["accent"] if done == total else pal["accent2"]))
                cal.setDateTextFormat(QDate(d.year, d.month, d.day), fmt)
            d += timedelta(days=1)
        t = date.today()
        tf = cal.dateTextFormat(QDate(t.year, t.month, t.day))
        tf.setFontUnderline(True)
        cal.setDateTextFormat(QDate(t.year, t.month, t.day), tf)

    # ---------------------------------------------------------------- liste çizimi
    def _clear_list(self):
        while self.list_lay.count():
            item = self.list_lay.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

    def _section(self, text: str):
        lab = QLabel(text)
        lab.setObjectName("section")
        self.list_lay.addWidget(lab)

    def refresh(self):
        d = self.day
        self.day_name.setText(DAYS[d.weekday()])
        self.date_text.setText(f"{d.day} {MONTHS[d.month - 1]} {d.year}")
        rel, other = relative_label(d)
        self.rel_tag.setText(rel)
        self.rel_tag.setProperty("other", other)
        repolish(self.rel_tag)
        self.today_b.setEnabled(d != date.today())

        tasks = self.store.tasks_for(d)
        done = sum(t.done for t in tasks)
        self.progress.setMaximum(max(1, len(tasks)))
        self.progress.setValue(done)
        if tasks:
            pct = round(100 * done / len(tasks))
            self.progress_text.setText(f"{done} / {len(tasks)} tamamlandı  ·  %{pct}")
        else:
            self.progress_text.setText("Bu gün için görev yok")

        self._clear_list()
        pinned = sorted([t for t in tasks if t.pinned], key=lambda t: t.done)
        single = sorted([t for t in tasks if not t.pinned], key=lambda t: t.done)
        if pinned:
            self._section("📌  RUTİNLER")
            for t in pinned:
                self.list_lay.addWidget(TaskRow(self, t))
        if single:
            self._section("✦  BU GÜNE ÖZEL")
            for t in single:
                self.list_lay.addWidget(TaskRow(self, t))
        if not tasks:
            e = QLabel("Henüz görev yok ✨\nAşağıdan ekleyebilirsin.\n\n"
                       "İpucu: 📌 ile pinlediğin görevler\nsonraki günlerde de otomatik görünür.")
            e.setObjectName("empty")
            e.setAlignment(Qt.AlignCenter)
            self.list_lay.addWidget(e)
        elif done == len(tasks):
            c = QLabel("🎉  Harika! Bu günün tüm görevleri tamam.")
            c.setObjectName("celebrate")
            c.setAlignment(Qt.AlignCenter)
            self.list_lay.addWidget(c)

        today = date.today()
        if d < today and any(not t.pinned and not t.done for t in tasks):
            mv = QPushButton("➡️  Bitmeyenleri bugüne taşı")
            mv.setObjectName("moveBtn")
            mv.setCursor(Qt.PointingHandCursor)
            mv.clicked.connect(self.move_unfinished_to_today)
            self.list_lay.addWidget(mv)
        self.list_lay.addStretch()
        self._update_hint()

    def _update_hint(self, *_):
        if self.pin_toggle.isChecked():
            self.hint.setText(f"📌 Pin açık: görev {self.day.day} {MONTHS[self.day.month - 1]}"
                              " ve sonraki her gün görünecek.")
        else:
            self.hint.setText("Enter ile ekle · Çift tık: düzenle · Sağ tık: daha fazla seçenek")

    # ---------------------------------------------------------------- işlemler
    def add_from_input(self):
        text = self.input.text().strip()
        if not text:
            return
        self.store.add_task(text, self.day, pinned=self.pin_toggle.isChecked())
        self.input.clear()
        self.refresh()

    def toggle_done(self, tid: str, done: bool):
        self.store.set_done(tid, self.day, done)
        self.refresh()

    def rename(self, tid: str, title: str):
        self.store.rename(tid, title)
        self.refresh()

    def toggle_pin(self, task):
        if task.pinned:
            self.store.unpin(task.id, self.day)
        else:
            self.store.pin(task.id, self.day)
        self.refresh()

    def pin_with_days(self, task):
        dlg = DaysDialog(self, "Tekrarlanacak günler", [self.day.weekday()])
        if dlg.exec():
            self.store.pin(task.id, self.day, dlg.selected())
            self.refresh()

    def edit_days(self, task):
        dlg = DaysDialog(self, "Günleri ayarla", task.days)
        if dlg.exec():
            self.store.set_days(task.id, dlg.selected())
            self.refresh()

    def move_to_tomorrow(self, task):
        for t in self.store.data["tasks"]:
            if t["id"] == task.id:
                t["date"] = (self.day + timedelta(days=1)).isoformat()
        self.store.save()
        self.refresh()

    def move_unfinished_to_today(self):
        self.store.move_unfinished(self.day, date.today())
        self.day = date.today()
        self.refresh()

    def delete_task(self, task, anchor: QWidget):
        if not task.pinned:
            self.store.delete(task.id, self.day)
            self.refresh()
            return
        m = QMenu(self)
        a_today = m.addAction("Sadece bu gün gizle")
        a_future = m.addAction("Bu günden itibaren kaldır")
        m.addSeparator()
        a_all = m.addAction("Tamamen sil (geçmiş günler dahil)")
        chosen = m.exec(anchor.mapToGlobal(anchor.rect().bottomLeft()))
        scope = {a_today: "today", a_future: "future", a_all: "all"}.get(chosen)
        if scope:
            self.store.delete(task.id, self.day, scope)
            self.refresh()

    def closeEvent(self, e):
        g = self.geometry()  # iç alan (başlık çubuğu hariç)
        self.store.set_setting("geometry", [g.x(), g.y(), g.width(), g.height()])
        super().closeEvent(e)


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Günlük Plan")
    try:  # görev çubuğunda kendi simgesi olsun
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Gunluk.Todo")
    except Exception:
        pass
    from PySide6.QtNetwork import QLocalServer, QLocalSocket

    # Zaten açıksa yeni pencere açma; açık olanı öne getir.
    key = "gunluk-todo-single-instance"
    probe = QLocalSocket()
    probe.connectToServer(key)
    if probe.waitForConnected(300):
        probe.write(b"show")
        probe.flush()
        probe.waitForBytesWritten(300)
        probe.disconnectFromServer()
        return

    ico = Path(__file__).resolve().parent / "gunluk.ico"
    if ico.exists():
        from PySide6.QtGui import QIcon
        app.setWindowIcon(QIcon(str(ico)))
    else:
        app.setWindowIcon(make_icon(THEMES["Gece Moru"]))

    win = MainWindow(Store())
    server = QLocalServer()
    # Sadece bu Windows kullanıcısı bağlanabilsin; gelen veri hiç okunmaz, yalnızca pencere öne gelir.
    server.setSocketOptions(QLocalServer.UserAccessOption)
    QLocalServer.removeServer(key)  # önceki çökmeden kalan kaydı temizle
    server.listen(key)

    def on_connection():
        conn = server.nextPendingConnection()
        if conn:
            conn.disconnectFromServer()
            conn.deleteLater()
        bring_to_front(win)

    server.newConnection.connect(on_connection)

    win.show()
    bring_to_front(win)
    sys.exit(app.exec())


def bring_to_front(win: QWidget) -> None:
    if win.isMinimized():
        win.showNormal()
    win.show()
    win.raise_()
    win.activateWindow()
    if sys.platform == "win32":
        try:
            import ctypes
            hwnd = int(win.winId())
            user32 = ctypes.windll.user32
            # Windows odak kilidini aşmak için kısa süreli "en üstte" hilesi
            user32.SetWindowPos(hwnd, -1, 0, 0, 0, 0, 0x0003)   # HWND_TOPMOST
            user32.SetWindowPos(hwnd, -2, 0, 0, 0, 0, 0x0003)   # HWND_NOTOPMOST
            user32.SetForegroundWindow(hwnd)
        except Exception:
            pass


def make_icon(pal: dict):
    from PySide6.QtGui import QIcon, QPainter, QPixmap, QLinearGradient, QPen
    pm = QPixmap(64, 64)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    g = QLinearGradient(0, 0, 64, 64)
    g.setColorAt(0, QColor(pal["accent"]))
    g.setColorAt(1, QColor(pal["accent2"]))
    p.setBrush(g)
    p.setPen(Qt.NoPen)
    p.drawRoundedRect(4, 4, 56, 56, 16, 16)
    pen = QPen(QColor(pal["on_accent"]), 7, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
    p.setPen(pen)
    p.drawPolyline([QPoint(19, 33), QPoint(28, 42), QPoint(46, 22)])
    p.end()
    return QIcon(pm)


if __name__ == "__main__":
    main()

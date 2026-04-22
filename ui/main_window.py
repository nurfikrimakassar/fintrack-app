"""
ui/main_window.py
Main window dengan sidebar navigasi.
"""
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QStackedWidget, QPushButton, QLabel
)
from PyQt6.QtGui import QFont
from core.database import init_db
from core import theme
from ui.dashboard import DashboardPage
from ui.transaction import TransactionsPage
from ui.charts import ChartsPage
from ui.budget import BudgetPage
 
 
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        init_db()
        self.setWindowTitle("FinTrack — Personal Finance Manager")
        self.setMinimumSize(1150, 720)
        self._pages = []
        self.setup_ui()
 
    # ── Build UI ──────────────────────────────────────────────────────────
    def setup_ui(self):
        self.setStyleSheet(theme.app_stylesheet())
 
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
 
        # ── Sidebar ──
        t = theme.get()
        self.sidebar = QWidget()
        self.sidebar.setObjectName("sidebar")
        self.sidebar.setFixedWidth(228)
        self.sidebar.setStyleSheet(
            f"QWidget#sidebar {{ background: {t['sidebar_bg']}; border-right: 1px solid {t['sidebar_border']}; }}"
        )
        sb_layout = QVBoxLayout(self.sidebar)
        sb_layout.setContentsMargins(0, 20, 0, 16)
        sb_layout.setSpacing(4)
 
        # Logo
        logo = QLabel("💰 FinTrack")
        logo.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        logo.setStyleSheet(f"color: {t['accent']}; padding: 6px 18px 14px 18px;")
        sb_layout.addWidget(logo)
        self._logo = logo

        divider = QWidget()
        divider.setFixedHeight(1)
        divider.setStyleSheet(f"background: {t['sidebar_border']}; margin: 0px 18px 10px 18px;")
        sb_layout.addWidget(divider)
 
        # Nav items
        nav_items = [
            ("🏠  Dashboard",  0),
            ("📋  Transaksi",  1),
            ("📊  Grafik",     2),
            ("💼  Budget",     3),
        ]
        self.nav_buttons = []
        NAV_STYLE = self._nav_btn_style()
        for label, idx in nav_items:
            btn = QPushButton(label)
            btn.setCheckable(True)
            btn.setStyleSheet(NAV_STYLE)
            btn.clicked.connect(lambda _, i=idx: self.switch_page(i))
            sb_layout.addWidget(btn)
            self.nav_buttons.append(btn)
 
        sb_layout.addStretch()
 
        root.addWidget(self.sidebar)
 
        # ── Pages ──
        self.stack = QStackedWidget()
        self.stack.setStyleSheet(f"background: {t['bg_main']};")
 
        pages = [DashboardPage(), TransactionsPage(), ChartsPage(), BudgetPage()]
        self._pages = pages
        for p in pages:
            self.stack.addWidget(p)
 
        root.addWidget(self.stack)
 
        self.nav_buttons[0].setChecked(True)
 
    # ── Navigation ────────────────────────────────────────────────────────
    def switch_page(self, index):
        self.stack.setCurrentIndex(index)
        for i, btn in enumerate(self.nav_buttons):
            btn.setChecked(i == index)
        page = self.stack.currentWidget()
        if hasattr(page, "refresh"):
            page.refresh()
 
    # ── Style Helpers ─────────────────────────────────────────────────────
    def _nav_btn_style(self) -> str:
        t = theme.get()
        return f"""
            QPushButton {{
                background: transparent;
                color: {t['text_secondary']};
                border: none;
                text-align: left;
                padding: 12px 20px;
                font-size: 14px;
                border-radius: 8px;
                margin: 2px 8px;
            }}
            QPushButton:hover {{
                background: {t['bg_card']};
                color: {t['text_primary']};
            }}
            QPushButton:checked {{
                background: {t['accent']};
                color: #ffffff;
                font-weight: bold;
            }}
        """

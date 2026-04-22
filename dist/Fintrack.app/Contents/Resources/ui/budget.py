from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QProgressBar, QFrame, QDialog, QFormLayout, QComboBox, QLineEdit, QMessageBox,
    QScrollArea
)
from PyQt6.QtGui import QFont
from core.database import get_budgets, set_budget, get_expense_by_category
from core.notifier import get_budget_alerts, get_alert_color, get_alert_bg
from datetime import datetime
 
CATEGORIES = ["Makan", "Transport", "Belanja", "Hiburan", "Kesehatan", "Pendidikan", "Tagihan", "Lainnya"]
BTN_PRIMARY = """
    QPushButton { background: #6366f1; color: white; border: none; padding: 10px 20px; border-radius: 8px; font-weight: bold; }
    QPushButton:hover { background: #4f46e5; }
"""
FIELD = "background: #0f172a; color: #f1f5f9; border: 1px solid #334155; border-radius: 6px; padding: 8px;"
 
 
class SetBudgetDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Set Budget")
        self.setStyleSheet("background: #1e293b; color: #f1f5f9;")
        layout = QFormLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)
 
        self.cat = QComboBox()
        self.cat.addItems(CATEGORIES)
        self.cat.setStyleSheet(FIELD)
        layout.addRow("Kategori:", self.cat)
 
        self.limit = QLineEdit()
        self.limit.setPlaceholderText("Contoh: 500000")
        self.limit.setStyleSheet(FIELD)
        layout.addRow("Limit (Rp):", self.limit)
 
        btn = QPushButton("Simpan")
        btn.setStyleSheet(BTN_PRIMARY)
        btn.clicked.connect(self.save)
        layout.addRow(btn)
 
    def save(self):
        try:
            limit = float(self.limit.text().replace(".", "").replace(",", ""))
        except ValueError:
            QMessageBox.warning(self, "Error", "Jumlah tidak valid!")
            return
        set_budget(self.cat.currentText(), limit)
        self.accept()
 
 
class BudgetPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.refresh()
 
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(16)
 
        header = QHBoxLayout()
        title = QLabel("Budget Bulanan")
        title.setFont(QFont("Arial", 22, QFont.Weight.Bold))
        title.setStyleSheet("color: #f1f5f9;")
        header.addWidget(title)
        header.addStretch()
        btn = QPushButton("+ Set Budget")
        btn.setStyleSheet(BTN_PRIMARY)
        btn.clicked.connect(self.open_dialog)
        header.addWidget(btn)
        layout.addLayout(header)
 
        # Alert panel — ditampilkan hanya kalau ada peringatan
        self.alert_panel = QWidget()
        self.alert_layout = QVBoxLayout(self.alert_panel)
        self.alert_layout.setContentsMargins(0, 0, 0, 0)
        self.alert_layout.setSpacing(8)
        self.alert_panel.hide()
        layout.addWidget(self.alert_panel)
 
        self.cards_layout = QVBoxLayout()
        self.cards_layout.setSpacing(12)
        layout.addLayout(self.cards_layout)
        layout.addStretch()
 
    def open_dialog(self):
        if SetBudgetDialog(self).exec():
            self.refresh()
 
    def refresh(self):
        # Bersihkan alert panel
        for i in reversed(range(self.alert_layout.count())):
            w = self.alert_layout.itemAt(i).widget()
            if w:
                w.deleteLater()
 
        # Bersihkan kartu budget
        for i in reversed(range(self.cards_layout.count())):
            w = self.cards_layout.itemAt(i).widget()
            if w:
                w.deleteLater()
 
        now = datetime.now()
        budgets  = {b[1]: b[2] for b in get_budgets()}
        expenses = {e[0]: e[1] for e in get_expense_by_category(now.month, now.year)}
        alerts   = get_budget_alerts(now.month, now.year)
        alert_map = {a["category"]: a for a in alerts}
 
        # --- Render alert panel ---
        if alerts:
            self.alert_panel.show()
 
            header_lbl = QLabel(f"🔔  {len(alerts)} Peringatan Budget")
            header_lbl.setStyleSheet("color: #f1f5f9; font-weight: bold; font-size: 13px;")
            self.alert_layout.addWidget(header_lbl)
 
            for alert in alerts:
                color = get_alert_color(alert["level"])
                bg    = get_alert_bg(alert["level"])
                row   = QFrame()
                row.setStyleSheet(f"QFrame {{ background: {bg}; border-left: 3px solid {color}; border-radius: 8px; }}")
                row_layout = QHBoxLayout(row)
                row_layout.setContentsMargins(14, 10, 14, 10)
 
                msg_lbl = QLabel(f"{alert['icon']}  {alert['message']}")
                msg_lbl.setStyleSheet(f"color: {color}; font-size: 13px;")
                row_layout.addWidget(msg_lbl)
                row_layout.addStretch()
 
                sisa = alert["limit"] - alert["spent"]
                if sisa > 0:
                    sisa_lbl = QLabel(f"Sisa: Rp {sisa:,.0f}".replace(",", "."))
                else:
                    sisa_lbl = QLabel(f"Lebih: Rp {abs(sisa):,.0f}".replace(",", "."))
                sisa_lbl.setStyleSheet(f"color: {color}; font-size: 12px; font-weight: bold;")
                row_layout.addWidget(sisa_lbl)
 
                self.alert_layout.addWidget(row)
        else:
            self.alert_panel.hide()
 
        if not budgets:
            empty = QLabel("Belum ada budget. Klik '+ Set Budget' untuk mulai.")
            empty.setStyleSheet("color: #64748b; font-size: 14px;")
            self.cards_layout.addWidget(empty)
            return
 
        def fmt(v): return f"Rp {v:,.0f}".replace(",", ".")
 
        for cat, limit in budgets.items():
            spent = expenses.get(cat, 0)
            pct   = min(int((spent / limit) * 100), 100) if limit > 0 else 0
            color = "#ef4444" if pct >= 90 else "#f59e0b" if pct >= 70 else "#22c55e"
            alert = alert_map.get(cat)
 
            card = QFrame()
            border = f"border: 1px solid {get_alert_color(alert['level'])}55;" if alert else ""
            card.setStyleSheet(f"QFrame {{ background: #1e293b; border-radius: 12px; {border} }}")
            cl = QVBoxLayout(card)
            cl.setContentsMargins(20, 16, 20, 16)
 
            top = QHBoxLayout()
            cat_lbl = QLabel(f"💼 {cat}")
            cat_lbl.setStyleSheet("color: #f1f5f9; font-weight: bold; font-size: 14px;")
            top.addWidget(cat_lbl)
            top.addStretch()
 
            # Badge status
            if alert:
                badge_color = get_alert_color(alert["level"])
                badge_text  = {"over": "🚨 Terlampaui", "danger": "⚠️ Hampir Habis", "warning": "💛 Waspada"}[alert["level"]]
                badge = QLabel(badge_text)
                badge.setStyleSheet(f"color: {badge_color}; font-size: 11px; font-weight: bold; padding: 2px 8px; background: {badge_color}22; border-radius: 10px;")
                top.addWidget(badge)
 
            pct_lbl = QLabel(f"  {pct}%")
            pct_lbl.setStyleSheet(f"color: {color}; font-weight: bold;")
            top.addWidget(pct_lbl)
            cl.addLayout(top)
 
            bar = QProgressBar()
            bar.setValue(pct)
            bar.setTextVisible(False)
            bar.setFixedHeight(8)
            bar.setStyleSheet(f"""
                QProgressBar {{ background: #0f172a; border-radius: 4px; }}
                QProgressBar::chunk {{ background: {color}; border-radius: 4px; }}
            """)
            cl.addWidget(bar)
 
            info = QLabel(f"Terpakai {fmt(spent)} dari {fmt(limit)}")
            info.setStyleSheet("color: #64748b; font-size: 12px;")
            cl.addWidget(info)
 
            self.cards_layout.addWidget(card)
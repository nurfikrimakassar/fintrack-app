from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame
)
from PyQt6.QtGui import QFont
from core.database import get_summary, get_transactions
from core import theme
from datetime import datetime
 
 
class SummaryCard(QFrame):
    def __init__(self, label, value, color, icon):
        super().__init__()
        t = theme.get()
        self.setObjectName("summaryCard")
        self.setStyleSheet(
            f"""
            QFrame#summaryCard {{
                background: {t['bg_card']};
                border-radius: 16px;
                border: 1px solid {t['border']};
            }}
            QFrame#summaryCard QLabel {{
                background: transparent;
                border: none;
            }}
            """
        )
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(6)
 
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Arial", 24))
        icon_label.setStyleSheet(f"color: {color};")
        layout.addWidget(icon_label)
 
        lbl = QLabel(label)
        lbl.setStyleSheet(f"color: {t['text_secondary']}; font-size: 13px;")
        layout.addWidget(lbl)
 
        val = QLabel(value)
        val.setStyleSheet(f"color: {color}; font-size: 22px; font-weight: bold;")
        layout.addWidget(val)
        self.value_label = val
        self.color = color
 
class DashboardPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.refresh()
 
    def setup_ui(self):
        t = theme.get()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
 
        now = datetime.now()
        header = QLabel(f"Dashboard — {now.strftime('%B %Y')}")
        header.setFont(QFont("Arial", 22, QFont.Weight.Bold))
        header.setStyleSheet(f"color: {t['text_primary']};")
        layout.addWidget(header)
 
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(16)
        self.income_card = SummaryCard("Total Pemasukan", "Rp 0", "#22c55e", "📈")
        self.expense_card = SummaryCard("Total Pengeluaran", "Rp 0", "#ef4444", "📉")
        self.balance_card = SummaryCard("Saldo Bulan Ini", "Rp 0", "#6366f1", "💰")
        cards_layout.addWidget(self.income_card)
        cards_layout.addWidget(self.expense_card)
        cards_layout.addWidget(self.balance_card)
        layout.addLayout(cards_layout)
 
        recent_label = QLabel("Transaksi Terbaru")
        recent_label.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        recent_label.setStyleSheet(f"color: {t['text_primary']}; margin-top: 10px;")
        layout.addWidget(recent_label)
 
        self.recent_container = QVBoxLayout()
        self.recent_container.setSpacing(8)
        wrapper = QWidget()
        wrapper.setLayout(self.recent_container)
        layout.addWidget(wrapper)
        layout.addStretch()
 
    def refresh(self):
        t = theme.get()
        now = datetime.now()
        summary = get_summary(now.month, now.year)
 
        def fmt(v):
            return f"Rp {v:,.0f}".replace(",", ".")
 
        self.income_card.value_label.setText(fmt(summary["income"]))
        self.expense_card.value_label.setText(fmt(summary["expense"]))
        bal = summary["balance"]
        color = "#22c55e" if bal >= 0 else "#ef4444"
        self.balance_card.value_label.setStyleSheet(f"color: {color}; font-size: 22px; font-weight: bold;")
        self.balance_card.value_label.setText(fmt(bal))
 
        for i in reversed(range(self.recent_container.count())):
            w = self.recent_container.itemAt(i).widget()
            if w:
                w.deleteLater()
 
        rows = get_transactions(now.month, now.year)[:5]
        for row in rows:
            id_, type_, amount, category, note, date = row
            item = QFrame()
            item.setStyleSheet(
                f"QFrame {{ background: {t['bg_card']}; border-radius: 10px; border: 1px solid {t['border']}; }}"
            )
            item_layout = QHBoxLayout(item)
            item_layout.setContentsMargins(16, 10, 16, 10)
 
            cat_label = QLabel(f"{'📥' if type_=='income' else '📤'} {category}")
            cat_label.setStyleSheet(f"color: {t['text_primary']}; font-size: 13px;")
            item_layout.addWidget(cat_label)
 
            if note:
                note_label = QLabel(note)
                note_label.setStyleSheet(f"color: {t['text_muted']}; font-size: 12px;")
                item_layout.addWidget(note_label)
 
            item_layout.addStretch()
 
            date_label = QLabel(date)
            date_label.setStyleSheet(f"color: {t['text_muted']}; font-size: 12px;")
            item_layout.addWidget(date_label)
 
            color = "#22c55e" if type_ == "income" else "#ef4444"
            sign = "+" if type_ == "income" else "-"
            amt_label = QLabel(f"{sign}Rp {amount:,.0f}".replace(",", "."))
            amt_label.setStyleSheet(f"color: {color}; font-weight: bold; font-size: 13px;")
            item_layout.addWidget(amt_label)
 
            self.recent_container.addWidget(item)
 
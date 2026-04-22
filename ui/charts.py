from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox
from PyQt6.QtGui import QFont
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from core.database import get_expense_by_category, get_transactions
from datetime import datetime
 
COMBO_STYLE = "background: #1e293b; color: #f1f5f9; border: 1px solid #334155; border-radius: 6px; padding: 6px;"
COLORS = ["#6366f1","#22c55e","#f59e0b","#ef4444","#06b6d4","#a855f7","#ec4899","#14b8a6"]
 
 
class ChartsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.refresh()
 
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 22, 30, 24)
        layout.setSpacing(12)
 
        title = QLabel("Grafik Keuangan")
        title.setFont(QFont("Arial", 22, QFont.Weight.Bold))
        title.setStyleSheet("color: #f1f5f9;")
        layout.addWidget(title)
 
        filter_row = QHBoxLayout()
        filter_row.setContentsMargins(0, 0, 0, 0)
        filter_row.setSpacing(10)
        self.month_combo = QComboBox()
        self.month_combo.addItems(["Januari","Februari","Maret","April","Mei","Juni","Juli","Agustus","September","Oktober","November","Desember"])
        self.month_combo.setCurrentIndex(datetime.now().month - 1)
        self.month_combo.setStyleSheet(COMBO_STYLE)
        self.month_combo.currentIndexChanged.connect(self.refresh)
 
        self.year_combo = QComboBox()
        y = datetime.now().year
        self.year_combo.addItems([str(i) for i in range(y-2, y+2)])
        self.year_combo.setCurrentText(str(y))
        self.year_combo.setStyleSheet(COMBO_STYLE)
        self.year_combo.currentIndexChanged.connect(self.refresh)
 
        filter_row.addWidget(QLabel("Bulan:"))
        filter_row.addWidget(self.month_combo)
        filter_row.addWidget(QLabel("Tahun:"))
        filter_row.addWidget(self.year_combo)
        filter_row.addStretch()
        layout.addLayout(filter_row)
 
        charts_row = QHBoxLayout()
        charts_row.setContentsMargins(0, 4, 0, 0)
        charts_row.setSpacing(12)

        self.pie_fig = Figure(figsize=(4, 3.15), facecolor="#1e293b")
        self.pie_canvas = FigureCanvas(self.pie_fig)
        charts_row.addWidget(self.pie_canvas)

        self.bar_fig = Figure(figsize=(5, 3.15), facecolor="#1e293b")
        self.bar_canvas = FigureCanvas(self.bar_fig)
        charts_row.addWidget(self.bar_canvas)
 
        layout.addLayout(charts_row)
 
    def refresh(self):
        month = self.month_combo.currentIndex() + 1
        year = int(self.year_combo.currentText())
 
        # Pie chart
        self.pie_fig.clear()
        ax = self.pie_fig.add_subplot(111)
        ax.set_facecolor("#1e293b")
        self.pie_fig.subplots_adjust(left=0.06, right=0.94, top=0.88, bottom=0.08)
        data = get_expense_by_category(month, year)
        if data:
            labels = [r[0] for r in data]
            values = [r[1] for r in data]
            ax.pie(values, labels=labels, colors=COLORS[:len(values)], autopct="%1.1f%%",
                   textprops={"color": "#f1f5f9", "fontsize": 9})
            ax.set_title("Pengeluaran per Kategori", color="#f1f5f9", fontsize=12)
        else:
            ax.text(0.5, 0.5, "Belum ada data", ha="center", va="center",
                    color="#64748b", transform=ax.transAxes)
        self.pie_canvas.draw()
 
        # Bar chart
        self.bar_fig.clear()
        ax2 = self.bar_fig.add_subplot(111)
        ax2.set_facecolor("#1e293b")
        self.bar_fig.patch.set_facecolor("#1e293b")
        self.bar_fig.subplots_adjust(left=0.07, right=0.98, top=0.88, bottom=0.12)
        rows = get_transactions(month, year)
        if rows:
            days = {}
            for _, type_, amount, category, note, date in rows:
                d = date[-2:]
                if d not in days:
                    days[d] = {"income": 0, "expense": 0}
                days[d][type_] += amount
            sorted_days = sorted(days.keys())
            incomes = [days[d]["income"] for d in sorted_days]
            expenses = [days[d]["expense"] for d in sorted_days]
            x = range(len(sorted_days))
            ax2.bar([i - 0.2 for i in x], incomes, 0.4, label="Pemasukan", color="#22c55e")
            ax2.bar([i + 0.2 for i in x], expenses, 0.4, label="Pengeluaran", color="#ef4444")
            ax2.set_xticks(list(x))
            ax2.set_xticklabels(sorted_days, color="#94a3b8", fontsize=8)
            ax2.tick_params(colors="#94a3b8", pad=4)
            ax2.margins(x=0.03)
            for spine in ["bottom", "left"]:
                ax2.spines[spine].set_color("#334155")
            ax2.spines["top"].set_visible(False)
            ax2.spines["right"].set_visible(False)
            ax2.set_title("Pemasukan vs Pengeluaran Harian", color="#f1f5f9", fontsize=12)
            ax2.legend(facecolor="#1e293b", labelcolor="#f1f5f9")
        else:
            ax2.text(0.5, 0.5, "Belum ada data", ha="center", va="center",
                     color="#64748b", transform=ax2.transAxes)
        self.bar_canvas.draw()

"""
ui/transactions.py
Halaman riwayat transaksi dengan:
- Filter bulan, tahun, kategori, jenis
- Tambah & Edit transaksi
- Hapus dengan konfirmasi
- Export ke CSV / PDF
- Notifikasi budget saat input pengeluaran
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QComboBox,
    QDialog, QLineEdit, QFormLayout, QDateEdit, QMessageBox, QFileDialog
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont, QColor
from core.database import (
    get_transactions_filtered, add_transaction,
    delete_transaction, update_transaction, get_transaction_by_id
)
from core.notifier import get_budget_alerts
from core import theme
from datetime import datetime
 
CATEGORIES_EXPENSE = ["Makan", "Transport", "Belanja", "Hiburan",
                      "Kesehatan", "Pendidikan", "Tagihan", "Lainnya"]
CATEGORIES_INCOME  = ["Gaji", "Freelance", "Investasi", "Bonus", "Lainnya"]
ALL_CATEGORIES     = ["Semua"] + sorted(set(CATEGORIES_EXPENSE + CATEGORIES_INCOME))
 
 
class TransactionDialog(QDialog):
    def __init__(self, parent=None, edit_id=None):
        super().__init__(parent)
        self.edit_id = edit_id
        self.setWindowTitle("Edit Transaksi" if edit_id else "Tambah Transaksi")
        self.setMinimumWidth(400)
        t = theme.get()
        self.setStyleSheet(f"background: {t['bg_card']}; color: {t['text_primary']};")
 
        layout = QFormLayout(self)
        layout.setSpacing(14)
        layout.setContentsMargins(24, 24, 24, 24)
        fs = theme.field_style()
 
        self.type_combo = QComboBox()
        self.type_combo.addItems(["Pengeluaran", "Pemasukan"])
        self.type_combo.setStyleSheet(fs)
        self.type_combo.currentTextChanged.connect(self._update_cats)
        layout.addRow("Jenis:", self.type_combo)
 
        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("Contoh: 50000")
        self.amount_input.setStyleSheet(fs)
        layout.addRow("Jumlah (Rp):", self.amount_input)
 
        self.category_combo = QComboBox()
        self.category_combo.addItems(CATEGORIES_EXPENSE)
        self.category_combo.setStyleSheet(fs)
        layout.addRow("Kategori:", self.category_combo)
 
        self.note_input = QLineEdit()
        self.note_input.setPlaceholderText("Opsional")
        self.note_input.setStyleSheet(fs)
        layout.addRow("Catatan:", self.note_input)
 
        self.date_input = QDateEdit(QDate.currentDate())
        self.date_input.setCalendarPopup(True)
        self.date_input.setStyleSheet(fs)
        layout.addRow("Tanggal:", self.date_input)
 
        btn_row = QHBoxLayout()
        cancel = QPushButton("Batal")
        cancel.setStyleSheet(theme.btn_secondary())
        cancel.clicked.connect(self.reject)
        save = QPushButton("Simpan")
        save.setStyleSheet(theme.btn_primary())
        save.clicked.connect(self._save)
        btn_row.addWidget(cancel)
        btn_row.addWidget(save)
        layout.addRow(btn_row)
 
        if edit_id:
            self._load(edit_id)
 
    def _update_cats(self, text):
        self.category_combo.clear()
        self.category_combo.addItems(
            CATEGORIES_INCOME if text == "Pemasukan" else CATEGORIES_EXPENSE
        )
 
    def _load(self, id_):
        row = get_transaction_by_id(id_)
        if not row:
            return
        _, type_, amount, cat, note, date = row
        self.type_combo.setCurrentText("Pemasukan" if type_ == "income" else "Pengeluaran")
        self._update_cats(self.type_combo.currentText())
        idx = self.category_combo.findText(cat)
        if idx >= 0:
            self.category_combo.setCurrentIndex(idx)
        self.amount_input.setText(str(int(amount)))
        self.note_input.setText(note or "")
        y, m, d = date.split("-")
        self.date_input.setDate(QDate(int(y), int(m), int(d)))
 
    def _save(self):
        try:
            amount = float(self.amount_input.text().replace(".", "").replace(",", ""))
            if amount <= 0:
                raise ValueError
        except ValueError:
            QMessageBox.warning(self, "Error", "Jumlah tidak valid!")
            return
 
        type_ = "income" if self.type_combo.currentText() == "Pemasukan" else "expense"
        cat   = self.category_combo.currentText()
        note  = self.note_input.text().strip()
        date  = self.date_input.date().toString("yyyy-MM-dd")
 
        if self.edit_id:
            update_transaction(self.edit_id, type_, amount, cat, note, date)
        else:
            add_transaction(type_, amount, cat, note, date)
            if type_ == "expense":
                now    = datetime.now()
                alerts = get_budget_alerts(now.month, now.year)
                hit    = [a for a in alerts if a["category"] == cat]
                if hit:
                    a = hit[0]
                    if a["level"] == "over":
                        msg = (f"🚨 Budget <b>{cat}</b> sudah <b>TERLAMPAUI!</b><br>"
                               f"Lebih: <b>Rp {a['spent']-a['limit']:,.0f}</b>".replace(",","."))
                    elif a["level"] == "danger":
                        msg = (f"⚠️ Budget <b>{cat}</b> hampir habis ({a['pct']:.0f}%)<br>"
                               f"Sisa: <b>Rp {a['limit']-a['spent']:,.0f}</b>".replace(",","."))
                    else:
                        msg = f"💛 Budget <b>{cat}</b> sudah {a['pct']:.0f}% terpakai."
                    mb = QMessageBox(self)
                    mb.setWindowTitle("Peringatan Budget")
                    mb.setTextFormat(Qt.TextFormat.RichText)
                    mb.setText(msg)
                    mb.setIcon(QMessageBox.Icon.Warning)
                    mb.exec()
        self.accept()
 
 
class TransactionsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.refresh()
 
    def setup_ui(self):
        t = theme.get()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(16)
 
        # Header
        header_row = QHBoxLayout()
        title = QLabel("Riwayat Transaksi")
        title.setFont(QFont("Arial", 22, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {t['text_primary']};")
        header_row.addWidget(title)
        header_row.addStretch()
 
        for label, slot in [("⬇ Export CSV", self._export_csv),
                             ("⬇ Export PDF", self._export_pdf)]:
            b = QPushButton(label)
            b.setStyleSheet(theme.btn_secondary())
            b.clicked.connect(slot)
            header_row.addWidget(b)
 
        add_btn = QPushButton("+ Tambah Transaksi")
        add_btn.setStyleSheet(theme.btn_primary())
        add_btn.clicked.connect(self._open_add)
        header_row.addWidget(add_btn)
        layout.addLayout(header_row)
 
        # Filter row
        COMBO = (f"background: {t['bg_card']}; color: {t['text_primary']}; "
                 f"border: 1px solid {t['border']}; border-radius: 6px; padding: 6px; min-width: 90px;")
        LBL   = f"color: {t['text_secondary']}; font-size: 13px;"
        filter_row = QHBoxLayout()
        filter_row.setSpacing(8)
 
        self.month_combo = QComboBox()
        self.month_combo.addItems(["Januari","Februari","Maret","April","Mei","Juni",
                                   "Juli","Agustus","September","Oktober","November","Desember"])
        self.month_combo.setCurrentIndex(datetime.now().month - 1)
        self.month_combo.setStyleSheet(COMBO)
        self.month_combo.currentIndexChanged.connect(self.refresh)
 
        self.year_combo = QComboBox()
        y = datetime.now().year
        self.year_combo.addItems([str(i) for i in range(y-2, y+2)])
        self.year_combo.setCurrentText(str(y))
        self.year_combo.setStyleSheet(COMBO)
        self.year_combo.currentIndexChanged.connect(self.refresh)
 
        self.cat_combo = QComboBox()
        self.cat_combo.addItems(ALL_CATEGORIES)
        self.cat_combo.setStyleSheet(COMBO)
        self.cat_combo.currentIndexChanged.connect(self.refresh)
 
        self.type_filter = QComboBox()
        self.type_filter.addItems(["Semua", "Pengeluaran", "Pemasukan"])
        self.type_filter.setStyleSheet(COMBO)
        self.type_filter.currentIndexChanged.connect(self.refresh)
 
        for lbl_text, widget in [("Bulan:", self.month_combo), ("Tahun:", self.year_combo),
                                  ("Kategori:", self.cat_combo), ("Jenis:", self.type_filter)]:
            lbl = QLabel(lbl_text)
            lbl.setStyleSheet(LBL)
            filter_row.addWidget(lbl)
            filter_row.addWidget(widget)
 
        filter_row.addStretch()
        self.count_label = QLabel("")
        self.count_label.setStyleSheet(f"color: {t['text_muted']}; font-size: 12px;")
        filter_row.addWidget(self.count_label)
        layout.addLayout(filter_row)
 
        # Tabel
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(
            ["Tanggal", "Jenis", "Kategori", "Catatan", "Jumlah", "Edit", "Hapus"]
        )
        hh = self.table.horizontalHeader()
        for col, mode in [
            (0, QHeaderView.ResizeMode.ResizeToContents),
            (1, QHeaderView.ResizeMode.ResizeToContents),
            (2, QHeaderView.ResizeMode.ResizeToContents),
            (3, QHeaderView.ResizeMode.Stretch),
            (4, QHeaderView.ResizeMode.ResizeToContents),
            (5, QHeaderView.ResizeMode.Fixed),
            (6, QHeaderView.ResizeMode.Fixed),
        ]:
            hh.setSectionResizeMode(col, mode)
        self.table.setColumnWidth(5, 72)
        self.table.setColumnWidth(6, 72)
 
        self.table.setStyleSheet(f"""
            QTableWidget {{
                background: {t['bg_card']};
                color: {t['text_primary']};
                border: none;
                gridline-color: {t['border']};
                border-radius: 12px;
            }}
            QHeaderView::section {{
                background: {t['bg_main']};
                color: {t['text_secondary']};
                padding: 10px;
                border: none;
                font-weight: bold;
            }}
            QTableWidget::item {{ padding: 8px; }}
        """)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(46)
        layout.addWidget(self.table)
 
    def _filters(self):
        month = self.month_combo.currentIndex() + 1
        year  = int(self.year_combo.currentText())
        cat   = self.cat_combo.currentText()
        raw   = self.type_filter.currentText()
        type_ = {"Pemasukan": "income", "Pengeluaran": "expense"}.get(raw, "Semua")
        return month, year, cat, type_
 
    def _open_add(self):
        if TransactionDialog(self).exec():
            self.refresh()
 
    def _open_edit(self, id_):
        if TransactionDialog(self, edit_id=id_).exec():
            self.refresh()
 
    def _delete_row(self, id_):
        reply = QMessageBox.question(
            self, "Konfirmasi Hapus",
            "Yakin ingin menghapus transaksi ini?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            delete_transaction(id_)
            self.refresh()
 
    def _export_csv(self):
        from core.exporter import export_csv
        month, year, cat, type_ = self._filters()
        path, _ = QFileDialog.getSaveFileName(
            self, "Simpan CSV", f"fintrack_{year}_{month:02d}.csv", "CSV Files (*.csv)"
        )
        if not path:
            return
        try:
            n = export_csv(path, month, year, cat, type_)
            QMessageBox.information(self, "Berhasil", f"✅ {n} transaksi diekspor ke:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
 
    def _export_pdf(self):
        from core.exporter import export_pdf
        month, year, cat, type_ = self._filters()
        path, _ = QFileDialog.getSaveFileName(
            self, "Simpan PDF", f"fintrack_{year}_{month:02d}.pdf", "PDF Files (*.pdf)"
        )
        if not path:
            return
        try:
            n = export_pdf(path, month, year, cat, type_)
            QMessageBox.information(self, "Berhasil", f"✅ {n} transaksi diekspor ke:\n{path}")
        except ImportError as e:
            QMessageBox.warning(self, "Library Tidak Ditemukan",
                                f"{e}\n\nInstall dengan:\npip install reportlab")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
 
    def refresh(self):
        month, year, cat, type_ = self._filters()
        rows = get_transactions_filtered(month, year, cat, type_)
        self.count_label.setText(f"{len(rows)} transaksi")
        self.table.setRowCount(len(rows))
 
        for i, row in enumerate(rows):
            id_, type_val, amount, category, note, date = row
 
            self.table.setItem(i, 0, QTableWidgetItem(date))
            self.table.setItem(i, 1, QTableWidgetItem(
                "📥 Pemasukan" if type_val == "income" else "📤 Pengeluaran"
            ))
            self.table.setItem(i, 2, QTableWidgetItem(category))
            self.table.setItem(i, 3, QTableWidgetItem(note or "-"))
 
            amt = QTableWidgetItem(f"Rp {amount:,.0f}".replace(",", "."))
            amt.setForeground(QColor("#22c55e") if type_val == "income" else QColor("#ef4444"))
            amt.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.table.setItem(i, 4, amt)
 
            edit_btn = QPushButton("✏")
            edit_btn.setToolTip("Edit transaksi")
            edit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            edit_btn.setFixedSize(24, 24)
            edit_btn.setStyleSheet("""
                QPushButton {
                    background: transparent;
                    color: #cbd5e1;
                    border: none;
                    border-radius: 6px;
                    padding: 0px;
                    margin: 0px;
                    font-size: 14px;
                    font-weight: 700;
                }
                QPushButton:hover {
                    background: rgba(71, 85, 105, 0.28);
                }
            """)
            edit_btn.clicked.connect(lambda _, rid=id_: self._open_edit(rid))
            edit_wrap = QWidget()
            edit_layout = QHBoxLayout(edit_wrap)
            edit_wrap.setStyleSheet("background: transparent;")
            edit_layout.setContentsMargins(0, 0, 0, 0)
            edit_layout.setSpacing(0)
            edit_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            edit_layout.addWidget(edit_btn)
            self.table.setCellWidget(i, 5, edit_wrap)
 
            del_btn = QPushButton("🗑")
            del_btn.setToolTip("Hapus transaksi")
            del_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            del_btn.setFixedSize(24, 24)
            del_btn.setStyleSheet("""
                QPushButton {
                    background: transparent;
                    color: #ef4444;
                    border: none;
                    border-radius: 6px;
                    padding: 0px;
                    margin: 0px;
                    font-size: 14px;
                    font-weight: 700;
                }
                QPushButton:hover {
                    background: rgba(220, 38, 38, 0.20);
                }
            """)
            del_btn.clicked.connect(lambda _, rid=id_: self._delete_row(rid))
            del_wrap = QWidget()
            del_layout = QHBoxLayout(del_wrap)
            del_wrap.setStyleSheet("background: transparent;")
            del_layout.setContentsMargins(0, 0, 0, 0)
            del_layout.setSpacing(0)
            del_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            del_layout.addWidget(del_btn)
            self.table.setCellWidget(i, 6, del_wrap)

"""
core/exporter.py
Export transaksi ke CSV dan PDF.
PDF menggunakan reportlab jika tersedia, fallback ke HTML jika tidak.
"""
import csv
import os
from datetime import datetime
from core.database import get_transactions_filtered
 
 
def fmt_rp(v: float) -> str:
    return f"Rp {v:,.0f}".replace(",", ".")
 
 
def export_csv(filepath: str, month: int, year: int,
               category: str = "Semua", type_: str = "Semua") -> int:
    """
    Export transaksi ke file CSV.
    Kembalikan jumlah baris yang diekspor.
    """
    rows = get_transactions_filtered(month, year, category, type_)
    with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["ID", "Tanggal", "Jenis", "Kategori", "Catatan", "Jumlah (Rp)"])
        for row in rows:
            id_, type_val, amount, cat, note, date = row
            writer.writerow([
                id_,
                date,
                "Pemasukan" if type_val == "income" else "Pengeluaran",
                cat,
                note or "",
                f"{amount:,.0f}".replace(",", ".")
            ])
    return len(rows)
 
 
def export_pdf(filepath: str, month: int, year: int,
               category: str = "Semua", type_: str = "Semua") -> int:
    """
    Export transaksi ke PDF menggunakan reportlab.
    Jika reportlab tidak terinstall, raise ImportError dengan pesan jelas.
    """
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.units import mm
    except ImportError:
        raise ImportError("reportlab belum terinstall. Jalankan: pip install reportlab")
 
    rows = get_transactions_filtered(month, year, category, type_)
    months_id = ["","Januari","Februari","Maret","April","Mei","Juni",
                 "Juli","Agustus","September","Oktober","November","Desember"]
 
    doc = SimpleDocTemplate(
        filepath,
        pagesize=A4,
        rightMargin=20*mm, leftMargin=20*mm,
        topMargin=20*mm, bottomMargin=20*mm
    )
 
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("title", fontSize=16, fontName="Helvetica-Bold",
                                 spaceAfter=4, textColor=colors.HexColor("#1e293b"))
    sub_style  = ParagraphStyle("sub",   fontSize=10, fontName="Helvetica",
                                 spaceAfter=12, textColor=colors.HexColor("#64748b"))
 
    income  = sum(r[2] for r in rows if r[1] == "income")
    expense = sum(r[2] for r in rows if r[1] == "expense")
    balance = income - expense
 
    elements = [
        Paragraph("💰 FinTrack — Laporan Keuangan", title_style),
        Paragraph(f"Periode: {months_id[month]} {year}  |  Diekspor: {datetime.now().strftime('%d %b %Y %H:%M')}", sub_style),
        Spacer(1, 4*mm),
    ]
 
    # Summary box
    summary_data = [
        ["Total Pemasukan", "Total Pengeluaran", "Saldo"],
        [fmt_rp(income), fmt_rp(expense), fmt_rp(balance)],
    ]
    summary_table = Table(summary_data, colWidths=[55*mm, 55*mm, 55*mm])
    summary_table.setStyle(TableStyle([
        ("BACKGROUND",  (0,0), (-1,0), colors.HexColor("#6366f1")),
        ("TEXTCOLOR",   (0,0), (-1,0), colors.white),
        ("FONTNAME",    (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",    (0,0), (-1,-1), 10),
        ("ALIGN",       (0,0), (-1,-1), "CENTER"),
        ("VALIGN",      (0,0), (-1,-1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#f1f5f9")]),
        ("FONTNAME",    (0,1), (-1,1), "Helvetica-Bold"),
        ("TOPPADDING",  (0,0), (-1,-1), 8),
        ("BOTTOMPADDING",(0,0),(-1,-1), 8),
        ("ROUNDEDCORNERS", [4]),
    ]))
    elements += [summary_table, Spacer(1, 6*mm)]
 
    # Transaction table
    header = ["Tanggal", "Jenis", "Kategori", "Catatan", "Jumlah"]
    data = [header]
    for row in rows:
        id_, type_val, amount, cat, note, date = row
        data.append([
            date,
            "Pemasukan" if type_val == "income" else "Pengeluaran",
            cat,
            (note or "")[:30],
            fmt_rp(amount),
        ])
 
    col_widths = [28*mm, 28*mm, 28*mm, 52*mm, 34*mm]
    t = Table(data, colWidths=col_widths, repeatRows=1)
    row_colors = [colors.HexColor("#ffffff"), colors.HexColor("#f8fafc")]
    style = TableStyle([
        ("BACKGROUND",   (0,0), (-1,0), colors.HexColor("#0f172a")),
        ("TEXTCOLOR",    (0,0), (-1,0), colors.white),
        ("FONTNAME",     (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",     (0,0), (-1,-1), 9),
        ("ALIGN",        (0,0), (-1,-1), "LEFT"),
        ("ALIGN",        (4,0), (4,-1), "RIGHT"),
        ("VALIGN",       (0,0), (-1,-1), "MIDDLE"),
        ("TOPPADDING",   (0,0), (-1,-1), 6),
        ("BOTTOMPADDING",(0,0), (-1,-1), 6),
        ("ROWBACKGROUNDS",(0,1),(-1,-1), row_colors),
        ("GRID",         (0,0), (-1,-1), 0.25, colors.HexColor("#e2e8f0")),
    ])
    # Warna jumlah: hijau pemasukan, merah pengeluaran
    for i, row in enumerate(rows, start=1):
        clr = colors.HexColor("#16a34a") if row[1] == "income" else colors.HexColor("#dc2626")
        style.add("TEXTCOLOR", (4, i), (4, i), clr)
        style.add("FONTNAME",  (4, i), (4, i), "Helvetica-Bold")
    t.setStyle(style)
    elements.append(t)
 
    doc.build(elements)
    return len(rows)
"""
core/notifier.py
Logika cek status budget vs pengeluaran aktual bulan ini.
Mengembalikan list peringatan yang bisa ditampilkan di UI.
"""
from core.database import get_budgets, get_expense_by_category
from datetime import datetime
 
 
THRESHOLD_WARNING = 70   # % → kuning, mulai waspada
THRESHOLD_DANGER  = 90   # % → merah, hampir habis
THRESHOLD_OVER    = 100  # % → merah gelap, sudah terlampaui
 
 
def get_budget_alerts(month=None, year=None):
    """
    Kembalikan list dict berisi info alert per kategori.
    Hanya kategori yang >= THRESHOLD_WARNING yang dimasukkan.
 
    Contoh output:
    [
        {
            "category": "Makan",
            "spent": 450000,
            "limit": 500000,
            "pct": 90,
            "level": "danger",   # "warning" | "danger" | "over"
            "message": "⚠️ Budget Makan hampir habis (90%)"
        },
        ...
    ]
    """
    if month is None or year is None:
        now = datetime.now()
        month, year = now.month, now.year
 
    budgets  = {b[1]: b[2] for b in get_budgets()}
    expenses = {e[0]: e[1] for e in get_expense_by_category(month, year)}
 
    alerts = []
    for cat, limit in budgets.items():
        if limit <= 0:
            continue
        spent = expenses.get(cat, 0)
        pct   = (spent / limit) * 100
 
        if pct >= THRESHOLD_OVER:
            level   = "over"
            icon    = "🚨"
            msg     = f"Budget {cat} sudah TERLAMPAUI! ({pct:.0f}%)"
        elif pct >= THRESHOLD_DANGER:
            level   = "danger"
            icon    = "⚠️"
            msg     = f"Budget {cat} hampir habis ({pct:.0f}%)"
        elif pct >= THRESHOLD_WARNING:
            level   = "warning"
            icon    = "💛"
            msg     = f"Budget {cat} sudah {pct:.0f}% terpakai"
        else:
            continue  # aman, tidak perlu alert
 
        alerts.append({
            "category": cat,
            "spent":    spent,
            "limit":    limit,
            "pct":      pct,
            "level":    level,
            "icon":     icon,
            "message":  msg,
        })
 
    # Urutkan: over dulu, lalu danger, lalu warning
    order = {"over": 0, "danger": 1, "warning": 2}
    alerts.sort(key=lambda a: (order[a["level"]], -a["pct"]))
    return alerts
 
 
def get_alert_color(level: str) -> str:
    return {
        "over":    "#ef4444",
        "danger":  "#f59e0b",
        "warning": "#eab308",
    }.get(level, "#64748b")
 
 
def get_alert_bg(level: str) -> str:
    return {
        "over":    "#ef444418",
        "danger":  "#f59e0b18",
        "warning": "#eab30818",
    }.get(level, "#1e293b")
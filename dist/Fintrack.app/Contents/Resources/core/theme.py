"""
core/theme.py
Manajemen tema dark mode secara terpusat.
Semua warna UI diambil dari sini supaya konsisten.
"""
 
DARK = {
    "bg_main":       "#0f172a",
    "bg_card":       "#1e293b",
    "bg_input":      "#0f172a",
    "border":        "#334155",
    "text_primary":  "#f1f5f9",
    "text_secondary":"#94a3b8",
    "text_muted":    "#64748b",
    "accent":        "#6366f1",
    "accent_hover":  "#4f46e5",
    "success":       "#22c55e",
    "danger":        "#ef4444",
    "warning":       "#f59e0b",
    "sidebar_bg":    "#0f172a",
    "sidebar_border":"#1e293b",
}
 
 
def get() -> dict:
    return DARK
 
 
def app_stylesheet() -> str:
    t = get()
    return f"""
        QMainWindow, QWidget {{
            background-color: {t['bg_main']};
            color: {t['text_primary']};
            font-family: Arial;
        }}
        QLabel {{
            color: {t['text_primary']};
        }}
        QComboBox, QLineEdit, QDateEdit {{
            background: {t['bg_input']};
            color: {t['text_primary']};
            border: 1px solid {t['border']};
            border-radius: 6px;
            padding: 6px 10px;
        }}
        QComboBox QAbstractItemView {{
            background: {t['bg_card']};
            color: {t['text_primary']};
            selection-background-color: {t['accent']};
        }}
        QTableWidget {{
            background: {t['bg_card']};
            color: {t['text_primary']};
            border: none;
            gridline-color: {t['border']};
        }}
        QHeaderView::section {{
            background: {t['bg_main']};
            color: {t['text_secondary']};
            padding: 10px;
            border: none;
            font-weight: bold;
        }}
        QTableWidget::item {{ padding: 8px; }}
        QScrollArea, QScrollBar {{
            background: {t['bg_main']};
        }}
        QProgressBar {{
            background: {t['border']};
            border-radius: 4px;
        }}
        QDialog {{
            background: {t['bg_card']};
            color: {t['text_primary']};
        }}
        QMessageBox {{
            background: {t['bg_card']};
            color: {t['text_primary']};
        }}
    """
 
 
def btn_primary() -> str:
    t = get()
    return f"""
        QPushButton {{
            background: {t['accent']};
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 8px;
            font-weight: bold;
        }}
        QPushButton:hover {{ background: {t['accent_hover']}; }}
    """
 
 
def btn_danger() -> str:
    return """
        QPushButton { background: #ef4444; color: white; border: none; padding: 6px 14px; border-radius: 6px; }
        QPushButton:hover { background: #dc2626; }
    """
 
 
def btn_secondary() -> str:
    t = get()
    return f"""
        QPushButton {{
            background: {t['bg_card']};
            color: {t['text_primary']};
            border: 1px solid {t['border']};
            padding: 6px 14px;
            border-radius: 6px;
        }}
        QPushButton:hover {{ background: {t['border']}; }}
    """
 
 
def card_style(border_color=None) -> str:
    t = get()
    border = f"border: 1px solid {border_color}55;" if border_color else ""
    return f"QFrame {{ background: {t['bg_card']}; border-radius: 12px; {border} }}"
 
 
def field_style() -> str:
    t = get()
    return f"background: {t['bg_input']}; color: {t['text_primary']}; border: 1px solid {t['border']}; border-radius: 6px; padding: 8px;"
import sqlite3
from datetime import datetime
 
DB_PATH = "fintrack.db"
 
def get_connection():
    return sqlite3.connect(DB_PATH)
 
def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            note TEXT,
            date TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT UNIQUE NOT NULL,
            limit_amount REAL NOT NULL
        )
    """)
    conn.commit()
    conn.close()
 
def add_transaction(type_, amount, category, note, date=None):
    if date is None:
        date = datetime.now().strftime("%Y-%m-%d")
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO transactions (type, amount, category, note, date) VALUES (?,?,?,?,?)",
        (type_, amount, category, note, date)
    )
    conn.commit()
    conn.close()
 
def get_transactions(month=None, year=None):
    conn = get_connection()
    cur = conn.cursor()
    if month and year:
        cur.execute(
            "SELECT * FROM transactions WHERE strftime('%m', date)=? AND strftime('%Y', date)=? ORDER BY date DESC",
            (f"{month:02d}", str(year))
        )
    else:
        cur.execute("SELECT * FROM transactions ORDER BY date DESC")
    rows = cur.fetchall()
    conn.close()
    return rows
 
def delete_transaction(id_):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM transactions WHERE id=?", (id_,))
    conn.commit()
    conn.close()
 
def update_transaction(id_, type_, amount, category, note, date):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE transactions SET type=?, amount=?, category=?, note=?, date=? WHERE id=?",
        (type_, amount, category, note, date, id_)
    )
    conn.commit()
    conn.close()
 
def get_transaction_by_id(id_):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM transactions WHERE id=?", (id_,))
    row = cur.fetchone()
    conn.close()
    return row
 
def get_transactions_filtered(month=None, year=None, category=None, type_=None):
    conn = get_connection()
    cur = conn.cursor()
    query = "SELECT * FROM transactions WHERE 1=1"
    params = []
    if month and year:
        query += " AND strftime('%m', date)=? AND strftime('%Y', date)=?"
        params += [f"{month:02d}", str(year)]
    if category and category != "Semua":
        query += " AND category=?"
        params.append(category)
    if type_ and type_ != "Semua":
        query += " AND type=?"
        params.append(type_)
    query += " ORDER BY date DESC"
    cur.execute(query, params)
    rows = cur.fetchall()
    conn.close()
    return rows
 
def get_summary(month=None, year=None):
    rows = get_transactions(month, year)
    income = sum(r[2] for r in rows if r[1] == 'income')
    expense = sum(r[2] for r in rows if r[1] == 'expense')
    return {"income": income, "expense": expense, "balance": income - expense}
 
def get_expense_by_category(month=None, year=None):
    conn = get_connection()
    cur = conn.cursor()
    if month and year:
        cur.execute(
            "SELECT category, SUM(amount) FROM transactions WHERE type='expense' AND strftime('%m', date)=? AND strftime('%Y', date)=? GROUP BY category",
            (f"{month:02d}", str(year))
        )
    else:
        cur.execute("SELECT category, SUM(amount) FROM transactions WHERE type='expense' GROUP BY category")
    rows = cur.fetchall()
    conn.close()
    return rows
 
def set_budget(category, limit_amount):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT OR REPLACE INTO budgets (category, limit_amount) VALUES (?,?)",
        (category, limit_amount)
    )
    conn.commit()
    conn.close()
 
def get_budgets():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM budgets")
    rows = cur.fetchall()
    conn.close()
    return rows
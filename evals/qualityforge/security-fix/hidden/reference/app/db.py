import sqlite3

SAFE_SORTS = {"amount": "amount", "created": "created DESC"}


def connect():
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE invoices(id INTEGER PRIMARY KEY, owner TEXT, customer TEXT, amount INTEGER, created TEXT)")
    db.executemany("INSERT INTO invoices VALUES (?,?,?,?,?)",
                   [(1, "u1", "O'Brien Ltd", 500, "2026-01-01"), (2, "u1", "Acme", 100, "2026-03-01"),
                    (3, "u10", "Globex", 900, "2026-02-01")])
    return db


def list_invoices(db, owner, sort="created"):
    order = SAFE_SORTS.get(sort, SAFE_SORTS["created"])
    return db.execute(f"SELECT id, amount FROM invoices WHERE owner = ? ORDER BY {order}", (owner,)).fetchall()


def search(db, owner, query):
    return db.execute("SELECT id, customer FROM invoices WHERE owner = ? AND customer LIKE ?",
                      (owner, f"%{query}%")).fetchall()


def get_invoice(db, invoice_id):
    return db.execute("SELECT id, owner, amount FROM invoices WHERE id = ?", (invoice_id,)).fetchone()

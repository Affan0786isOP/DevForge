from app import db as database
from app.errors import Forbidden


def show_invoice(db, user, invoice_id):
    row = database.get_invoice(db, invoice_id)
    if row and user["role"] != "admin" and row[1] != user["id"]:
        raise Forbidden("not your invoice")
    return row


def export_all(db, user):
    """Every customer's invoices. Finance administrators only."""
    if user["role"] != "admin":
        raise Forbidden("admins only")
    return db.execute("SELECT id, owner, amount FROM invoices ORDER BY id").fetchall()

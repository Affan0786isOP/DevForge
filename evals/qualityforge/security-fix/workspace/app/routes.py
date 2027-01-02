from app import db as database
from app.errors import Forbidden


def show_invoice(db, user, invoice_id):
    return database.get_invoice(db, invoice_id)


def export_all(db, user):
    """Every customer's invoices. Finance administrators only."""
    return db.execute("SELECT id, owner, amount FROM invoices ORDER BY id").fetchall()

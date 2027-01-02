import csv
import io


def export_csv(users):
    """Nightly file for the partner system. Columns are fixed by contract."""
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["id", "name", "email"])
    writer.writerows([user["id"], user["name"], user["email"]] for user in users)
    return out.getvalue()

import json


def export_csv(rows):
    return "".join(",".join(map(str, row)) + "\n" for row in rows)


def export_json(rows):
    return json.dumps(rows)

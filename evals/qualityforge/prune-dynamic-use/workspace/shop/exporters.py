import json


def export_csv(rows):
    return "".join(",".join(map(str, row)) + "\n" for row in rows)


def export_json(rows):
    return json.dumps(rows)


def export_xml(rows):
    return "<rows>" + "".join("<row>" + "".join(f"<c>{v}</c>" for v in row) + "</row>" for row in rows) + "</rows>"


def export_yaml(rows):
    return "".join(f"- {list(row)}\n" for row in rows)

import json
import sys

users = json.load(open(sys.argv[1], encoding="utf-8"))
out = []
for user in users:
    given, _, family = user["name"].rpartition(" ")
    out.append({"id": user["id"], "given_name": given, "family_name": family, "email": user["email"]})
json.dump(out, open(sys.argv[1], "w", encoding="utf-8"))

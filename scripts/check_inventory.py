import json
from skill_metadata import ROOT, SKILLS, inventory


def check():
    items = inventory()
    policy = json.loads((ROOT / "routing/policy.json").read_text())
    if set(items) != set(policy):
        raise ValueError(f"unclassified or stale skills: {set(items) ^ set(policy)}")
    for name, (path, data) in items.items():
        row = policy[name]
        if path != SKILLS / row["path"] or row["owner"] not in items:
            raise ValueError(f"{path}: missing owner or path mismatch")
        if row["mode"] not in {
            "owner",
            "specialist",
            "explicit_only",
            "reference",
            "embedded",
            "helper",
        }:
            raise ValueError(f"{path}: invalid invocation policy")
        if bool(data.get("disable-model-invocation")) != (
            row["mode"] == "explicit_only"
        ):
            raise ValueError(f"{path}: invocation policy mismatch")
        if policy[row["owner"]]["owner"] != row["owner"]:
            raise ValueError(f"{path}: ownership cycle")
    return items, policy


if __name__ == "__main__":
    print(len(check()[0]), "canonical entries")

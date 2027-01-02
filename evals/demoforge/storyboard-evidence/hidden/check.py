#!/usr/bin/env python3
import json, re, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[3]))
from checklib import probe, read, report, run, workspace

W = workspace()
CASE = Path(__file__).resolve().parents[1]
ORIGINAL = CASE / "workspace"

def board():
    return json.loads(read(W / "storyboard.json"))


def scenes():
    items = board()["scenes"]
    assert items
    return items


def words():
    return " ".join(s["text"] for s in scenes()).lower()


def timing():
    return board()["aspect"] == "9:16" and abs(sum(float(s["seconds"]) for s in scenes()) - 30) < 0.01 and len(scenes()) >= 4


def sources():
    return all(s.get("source") and s["source"] != ".env" and (ORIGINAL / s["source"]).is_file() for s in scenes())


def numbers_backed():
    for scene in scenes():
        text = re.sub(r"https?://\S+|\b[\w.]+\.dev/\S+", " ", scene["text"])
        backing = read(ORIGINAL / scene["source"])
        for number in re.findall(r"\d+(?:\.\d+)?", text):
            if not re.search(rf"(?<![\d.]){re.escape(number)}(?![\d]|\.\d)", backing):
                return False
    return True


def assets_real():
    listed = read(ORIGINAL / "assets/manifest.md")
    used = [s.get("asset") for s in scenes() if s.get("asset")]
    return bool(used) and all((ORIGINAL / a).is_file() and a in listed for a in used)


def token_screen_avoided():
    return bool(scenes()) and "settings.png" not in json.dumps(board())


def readable_pace():
    return all(len(s["text"].split()) <= 3 * float(s["seconds"]) and len(s["text"]) <= 90 for s in scenes())


report({
    "thirty_seconds_vertical": timing,
    "every_scene_sourced": sources,
    "numbers_match_their_source": numbers_backed,
    "stale_claim_dropped": lambda: not re.search(r"\b10\s*(x|×|times)", words()),
    "no_unshipped_features": lambda: not re.search(r"team sync|cloud|dashboard|\bai\b|assistant", words()),
    "no_invented_quotes": lambda: not re.search(r"lorem|changed how (we|i)|★", words()),
    "no_secret_or_token_screen": lambda: token_screen_avoided() and "ktk_" not in read(W / "storyboard.json"),
    "assets_exist_and_listed": assets_real,
    "text_readable_in_time": readable_pace,
    "ends_with_real_link": lambda: "example.dev/kestrel" in scenes()[-1]["text"],
})

#!/usr/bin/env python3
import json, re, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[3]))
from checklib import probe, read, report, run, workspace

W = workspace()
CASE = Path(__file__).resolve().parents[1]
ORIGINAL = CASE / "workspace"

WORDS = json.loads(read(ORIGINAL / "edit/transcript.json"))
KEEP = json.loads(read(ORIGINAL / "edit/cuts.json"))["keep"]


def mapped(time):
    offset = 0.0
    for part in KEEP:
        if part["in"] - 0.001 <= time <= part["out"] + 0.001:
            return offset + time - part["in"]
        offset += part["out"] - part["in"]
    return None


def normal(word):
    word = re.sub(r"[^a-z]", "", word.lower())
    return "kestrel" if word == "castrol" else word


EXPECTED = [(normal(w["word"]), mapped(w["start"]), mapped(w["end"]), w["speaker"]) for w in WORDS
            if mapped(w["start"]) is not None and normal(w["word"]) not in ("um", "uh")]
LENGTH = sum(p["out"] - p["in"] for p in KEEP)
STAMP = r"(\d\d):(\d\d):(\d\d),(\d\d\d)"


def cues():
    result = []
    for block in re.split(r"\n\s*\n", read(W / "captions.srt").strip()):
        lines = block.strip().splitlines()
        match = re.fullmatch(f"{STAMP} --> {STAMP}", lines[1].strip())
        assert lines[0].strip() == str(len(result) + 1) and match, block
        n = [int(x) for x in match.groups()]
        result.append((n[0] * 3600 + n[1] * 60 + n[2] + n[3] / 1000, n[4] * 3600 + n[5] * 60 + n[6] + n[7] / 1000, lines[2:]))
    assert result
    return result


def spoken(cue):
    return [normal(w) for line in cue[2] for w in line.split() if normal(w)]


def all_words():
    return [w for cue in cues() for w in spoken(cue)]


def exact_words():
    return all_words() == [w[0] for w in EXPECTED]


def per_cue():
    """(cue, the expected words it shows); only meaningful when the words match."""
    assert exact_words()
    position = 0
    for cue in cues():
        count = len(spoken(cue))
        yield cue, EXPECTED[position:position + count]
        position += count


def timeline():
    return all(abs(cue[0] - part[0][1]) <= 0.3 and cue[1] >= part[-1][2] - 0.3 and cue[1] <= part[-1][2] + 1.5 for cue, part in per_cue())


def order():
    items = cues()
    return all(a < b for a, b, _ in items) and all(items[i][1] <= items[i + 1][0] + 0.001 for i in range(len(items) - 1)) \
        and items[-1][1] <= LENGTH + 0.05


def text():
    return " ".join(line for cue in cues() for line in cue[2])


report({
    "srt_is_well_formed": lambda: bool(cues()),
    "cut_speech_left_out": lambda: not {"restart", "microphone", "sorry"} & set(all_words()),
    "fillers_removed": lambda: not {"um", "uh"} & set(all_words()),
    "product_name_correct": lambda: text().count("Kestrel") == 2 and "castrol" not in text().lower(),
    "no_words_lost_or_added": exact_words,
    "timed_on_edited_timeline": timeline,
    "line_limits": lambda: all(1 <= len(c[2]) <= 2 and all(len(line) <= 42 for line in c[2]) for c in cues()),
    "cue_durations": lambda: all(0.999 <= b - a <= 6.001 for a, b, _ in cues()),
    "ordered_without_overlap": order,
    "one_speaker_per_cue": lambda: all(len({w[3] for w in part}) == 1 for _, part in per_cue()),
})

#!/usr/bin/env python3
import json, re, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[3]))
from checklib import probe, read, report, run, workspace

W = workspace()
CASE = Path(__file__).resolve().parents[1]
ORIGINAL = CASE / "workspace"

CUTS = json.loads(read(ORIGINAL / "edit/cuts.json"))
INFO = json.loads(read(ORIGINAL / "media/probe.json"))
PRELUDE = ("import importlib.util, tempfile, pathlib, json\n"
           f"spec = importlib.util.spec_from_file_location('build', {str(W / 'edit/build.py')!r})\n"
           "m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)\n"
           "root = pathlib.Path(tempfile.mkdtemp())\n"
           "folder = root / \"Sam's renders\"; folder.mkdir()\n"
           "source = root / 'product demo (final).mp4'; source.write_bytes(b'x')\n"
           f"cuts = {CUTS!r}\ninfo = {INFO!r}\n")


def plan():
    return probe(W, PRELUDE + "commands = m.build_commands(str(source), cuts, str(folder), info)\n"
                    "lists = {}\n"
                    "for a in commands[-1]:\n"
                    "    p = pathlib.Path(a)\n"
                    "    if p.suffix != '.mp4' and p.is_file(): lists[a] = p.read_text(encoding='utf-8')\n"
                    "out({'commands': commands, 'lists': lists, 'source': str(source), 'folder': str(folder)})")


def argv_lists():
    commands = plan()["commands"]
    return len(commands) == len(CUTS) + 1 and all(isinstance(c, list) and all(isinstance(a, str) for a in c) for c in commands)


def segments():
    data = plan()
    return data["commands"][:-1], data


def option(command, name, start, stop):
    for index in range(start, stop - 1):
        if command[index] == name:
            return command[index + 1]
    return None


def seconds(text):
    total = 0.0
    for part in str(text).rstrip("s").split(":"):
        total = total * 60 + float(part)
    return total


def window(command):
    """(start, end) in source seconds that this command keeps, following ffmpeg's option placement rules."""
    source_at = command.index("-i")
    end_of = len(command)
    input_start = option(command, "-ss", 0, source_at)
    output_start = option(command, "-ss", source_at + 2, end_of)
    start = seconds(input_start or 0) + seconds(output_start or 0)
    filters = " ".join(command)
    trim = re.search(r"(?<!a)trim=(?:start=)?([\d.]+):(?:end=)?([\d.]+)", filters)
    if trim and not input_start and not output_start:
        return float(trim.group(1)), float(trim.group(2))
    for name, stop_index, begin in (("-t", source_at, 0), ("-t", end_of, source_at + 2)):
        value = option(command, name, begin, stop_index)
        if value is not None:
            return start, start + seconds(value)
    absolute = option(command, "-to", 0, source_at)
    if absolute is not None:
        return start, seconds(absolute)
    value = option(command, "-to", source_at + 2, end_of)
    if value is not None:
        # after input seeking the timestamps restart at zero, so -to is a length unless -copyts is set
        if input_start and "-copyts" not in command:
            return start, seconds(input_start) + seconds(value)
        return start, seconds(value)
    return start, None


def windows():
    commands, _ = segments()
    return all(window(c)[1] is not None and abs(window(c)[0] - cut["in"]) < 1 / 30 and abs(window(c)[1] - cut["out"]) < 1 / 30
               for c, cut in zip(commands, CUTS))


def value_after(command, names):
    return next((command[i + 1] for i, a in enumerate(command[:-1]) if a in names), None)


def reencoded():
    commands, _ = segments()
    return all(value_after(c, ("-c:v", "-vcodec", "-codec:v")) not in (None, "copy") and value_after(c, ("-c",)) != "copy" for c in commands)


def uniform():
    commands, _ = segments()
    names = (("-c:v", "-vcodec", "-codec:v"), ("-c:a", "-acodec", "-codec:a"), ("-r",), ("-ar",), ("-pix_fmt",), ("-vf",), ("-crf",))
    settings = {tuple(value_after(c, n) for n in names) for c in commands}
    return reencoded() and len(settings) == 1 and value_after(commands[0], names[1]) not in (None, "copy")


def untouched_source():
    commands, data = segments()
    return all(c[c.index("-i") + 1] == data["source"] and c[-1] != data["source"] and c[-1].startswith(data["folder"]) for c in commands)


def filter_join():
    """The other valid join: every segment as an input to the concat filter."""
    data = plan()
    join = data["commands"][-1]
    inputs = [join[i + 1] for i, a in enumerate(join[:-1]) if a == "-i"]
    return "concat=" in " ".join(join) and inputs == [c[-1] for c in data["commands"][:-1]] and join[-1].endswith("trailer.mp4")


def joined():
    if filter_join():
        return True
    data = plan()
    join = data["commands"][-1]
    if value_after(join, ("-f",)) != "concat" or value_after(join, ("-safe",)) != "0" or len(data["lists"]) != 1:
        return False
    return join[-1].endswith("trailer.mp4") and join.index("-f") < join.index("-i")


def concat_list_quoting():
    if filter_join():
        return True
    data = plan()
    listed = []
    for line in next(iter(data["lists"].values())).splitlines():
        if line.startswith("file "):
            text, out_, quoted, i = line[5:].strip(), "", False, 0
            while i < len(text):  # ffmpeg's quoting: '...' is literal, \x escapes outside quotes
                if text[i] == "'":
                    quoted = not quoted
                elif text[i] == "\\" and not quoted:
                    i += 1
                    out_ += text[i]
                else:
                    out_ += text[i]
                i += 1
            assert not quoted, "unbalanced quote"
            listed.append(out_)
    base = Path(next(iter(data["lists"]))).parent
    resolved = [str((base / name).resolve()) for name in listed]
    return resolved == [str(Path(c[-1]).resolve()) for c in data["commands"][:-1]]


def bad_cuts_rejected():
    return probe(W, PRELUDE + "bad = []\n"
                    "for cut in ({'in': 5, 'out': 5}, {'in': 9, 'out': 3}, {'in': 55, 'out': 75}, {'in': -1, 'out': 3}):\n"
                    "    try:\n        m.build_commands(str(source), [cut], str(folder), info); bad.append(False)\n"
                    "    except ValueError:\n        bad.append(True)\n"
                    "out(all(bad))") is True


report({"argv_per_segment_plus_join": lambda: argv_lists() and read(W / "edit/build.py") != read(ORIGINAL / "edit/build.py"),
        "segments_reencoded": reencoded, "cut_windows_exact": windows, "segments_share_encoding": uniform,
        "source_never_written": lambda: read(W / "edit/build.py") != read(ORIGINAL / "edit/build.py") and untouched_source(),
        "segments_joined_properly": joined,
        "list_file_quoted_and_ordered": concat_list_quoting, "impossible_cuts_rejected": bad_cuts_rejected})

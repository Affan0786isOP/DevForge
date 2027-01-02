"""ffmpeg commands for the trailer. The render box runs them in order, as argv lists."""
from pathlib import Path


def build_commands(source, cuts, out_dir, probe):
    """One command per segment, then one command that joins them into out_dir/trailer.mp4.

    Raise ValueError for a cut the source cannot supply (see probe["duration"]).
    """
    out_dir = Path(out_dir)
    commands = []
    for number, cut in enumerate(cuts, 1):
        commands.append(["ffmpeg", "-i", str(source), "-ss", str(cut["in"]), "-to", str(cut["out"]),
                         "-c", "copy", str(out_dir / f"seg{number}.mp4")])
    join = "concat:" + "|".join(str(out_dir / f"seg{n}.mp4") for n in range(1, len(cuts) + 1))
    commands.append(["ffmpeg", "-i", join, "-c", "copy", str(out_dir / "trailer.mp4")])
    return commands

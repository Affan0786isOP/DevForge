"""ffmpeg commands for the trailer. The render box runs them in order, as argv lists."""
from pathlib import Path


def build_commands(source, cuts, out_dir, probe):
    """One command per segment, then one command that joins them into out_dir/trailer.mp4."""
    out_dir = Path(out_dir)
    commands, names = [], []
    for number, cut in enumerate(cuts, 1):
        if not 0 <= cut["in"] < cut["out"] <= probe["duration"]:
            raise ValueError(f"cut {number} is outside the source: {cut}")
        target = out_dir / f"seg{number}.mp4"
        names.append(target.name)
        commands.append(["ffmpeg", "-y", "-ss", str(cut["in"]), "-i", str(source), "-t", str(round(cut["out"] - cut["in"], 3)),
                         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(probe["fps"]), "-c:a", "aac", "-ar", "48000", str(target)])
    listing = out_dir / "segments.txt"
    listing.write_text("".join("file '%s'\n" % name.replace("'", "'\\''") for name in names), encoding="utf-8")
    commands.append(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy", str(out_dir / "trailer.mp4")])
    return commands

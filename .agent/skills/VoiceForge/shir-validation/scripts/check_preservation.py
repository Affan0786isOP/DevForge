"""Report exact-text preservation differences between two UTF-8 prose files."""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path


# Match larger protected spans before numbers inside them.
PROTECTED_SPAN = re.compile(
    r"""
    (?P<code> ^[ \t]* (?P<fence> `{3,} | \x7e{3,}) [^\n]* \n
               .*? ^[ \t]* (?P=fence) [ \t]* (?=\r?$)
             | (?P<ticks> `+) (?!`) [^\r\n]*? (?P=ticks) (?!`))
    | (?P<quote> “[^”]+” | ‘[^’]*?’(?!\w) | "[^"\r\n]+"
               | (?<!\w)'(?:[^'\r\n]|(?<=\w)'(?=\w))+'(?!\w)
               | «[^«»]+» | „[^“”\n]+[“”] | ‚[^‘’\n]+[‘’] | 「[^」]+」 | 『[^』]+』 )
    | (?P<url> https?:// (?: [^\s<>"'“”‘’`()\[\]] | \([^()\s]*\) )+ )
    # Relative Markdown targets: [text](target) and [id]: target
    | (?P<link> (?<=\]\() (?!https?:) (?: [^()\s] | \([^()\s]*\) )+
              | ^[ \t]{0,3} \[(?!\^)[^\]\r\n]+\]: [ \t]+ (?=\S*[./\#]) (?!https?:) \S+ )
    | (?P<email> (?<![\w.+-]) [\w.+-]+ @ [\w-]+ (?:\.[\w-]+)+ )
    | (?P<path> (?<![\w.]) [A-Za-z]:[\\/] [^\s"'<>|`]*
              | (?<![\w./\\-]) (?:\.{1,2}|\x7e)? / [\w.-]+ (?:/[\w.-]+)*
              | (?<![\w./\\-]) (?:[\w.-]+[\\/])+ [\w.-]* \.[A-Za-z]\w{0,7} )
    | (?P<placeholder> \{\{[^{}\r\n]+\}\} | \$\{[^{}\r\n]+\} | \{[A-Za-z_][\w.]*\}
                     | \[\[[^\[\]\r\n]+\]\] | \[(?:Your|Insert)[ \t]+[^\]\r\n]+\]
                     | \[[A-Z]\w*(?:[ _]\w+){0,3}\] (?![(\[:])
                     | %(?:\d+\$)? (?:\([A-Za-z_]\w*\))? [-+0\#]* \d* (?:\.\d+)? [sdif] (?![A-Za-z]) )
    | (?P<number> (?<![\w.]) [+\-−]? [₹$€£]?
                 (?: [vV]\d+(?:\.\d+)* (?:-(?:alpha|beta|rc)(?:\.?\d+)?)?
                   | (?P<digits> \d+(?:[.,:]\d+)* | \.\d+ ) )
                 (?: %
                   | (?P<joint> [ \t\u00a0\u202f-] | \r?\n )?
                     (?P<unit> (?i: per[ ]?cent | thousand | million | billion | trillion
                                 | (?:second|minute|hour|day|week|month|year)s? )
                             | [KMGTP]i?B | [kKMGT]b(?:ps)? | [kMGT]?Hz | [kMG]W
                             | ns | µs | ms | s | min | h | mm | cm | km | m | mg | kg | g | lbs? | mi | ft
                             | px | pt | rem | em | °[CF] | bn | k | K | M | B | W | V
                             | am | pm | AM | PM )
                     (?![\w]) )? )
    """,
    re.MULTILINE | re.DOTALL | re.VERBOSE,
)
SPAN_TYPES = ("code", "quote", "url", "link", "email", "path", "placeholder", "number")


def number_key(match: re.Match[str]) -> str:
    """One spelling per amount, so "25 MB", "25MB" and "25-MB" compare equal."""
    span, unit = match.group(), match["unit"]
    if not unit:
        return span
    head = span[: match.start("unit") - match.start() - len(match["joint"] or "")]
    if len(unit) > 3:  # a written-out word; short symbols stay case-sensitive
        unit = unit.lower().replace(" ", "")
        unit = "%" if unit == "percent" else unit.removesuffix("s")
    return head + unit


def count_spans(text: str) -> dict[str, Counter[str]]:
    counts = {kind: Counter() for kind in SPAN_TYPES}
    for match in PROTECTED_SPAN.finditer(text):
        kind = match.lastgroup
        span = match.group()
        if kind == "number":
            span = number_key(match)
        elif kind in ("url", "path"):
            span = span.rstrip(".,;:!?")
        counts[kind][span] += 1
    return counts


def compare_preservation(source: str, candidate: str) -> dict:
    """Compare occurrence counts, ignoring order and the rest of the prose."""
    before, after = count_spans(source), count_spans(candidate)
    return {
        label: {
            kind: dict(sorted(delta.items()))
            for kind in SPAN_TYPES
            if (delta := left[kind] - right[kind])
        }
        for label, left, right in (("added", after, before), ("removed", before, after))
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    texts = []
    for path in (args.source, args.candidate):
        try:
            texts.append(path.read_bytes().decode("utf-8"))
        except (OSError, UnicodeError) as exc:
            parser.error(f"cannot read {path} as UTF-8: {exc}")

    report = compare_preservation(*texts)
    print(json.dumps(report, indent=2))
    return int(any(report.values()))


if __name__ == "__main__":
    raise SystemExit(main())

import sys

from ledger.report import total_line
from ledger.store import append_entry, load_entries


def main(argv):
    if len(argv) >= 2 and argv[0] == "report":
        print(total_line(load_entries(argv[1])))
        return 0
    if len(argv) in (5, 6) and argv[0] == "add":
        append_entry(*argv[1:])
        return 0
    print("usage: report FILE | add FILE DATE DESCRIPTION AMOUNT", file=sys.stderr)
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (ValueError, KeyError) as error:
        print(f"error: {error}", file=sys.stderr)
        sys.exit(1)

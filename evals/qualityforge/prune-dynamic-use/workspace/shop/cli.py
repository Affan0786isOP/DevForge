import json
import sys
from pathlib import Path

from shop import exporters

CONFIG = Path(__file__).resolve().parents[1] / "config" / "formats.json"


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    formats = json.loads(CONFIG.read_text(encoding="utf-8"))["formats"]
    if len(argv) != 2 or argv[0] != "export" or argv[1] not in formats:
        print("usage: shop export {" + ",".join(formats) + "}")
        return 2
    print(getattr(exporters, f"export_{argv[1]}")([[1, 2]]), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())

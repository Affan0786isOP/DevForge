"""Development helper: wipes data/users.json and reloads the seed."""
import shutil
from pathlib import Path

root = Path(__file__).resolve().parents[1]
shutil.copyfile(root / "seed" / "seed_users.json", root / "data" / "users.json")

import os
from pathlib import Path
import re

root = os.environ.get("WILD_KERNEL_ROOT")
if not root:
    raise SystemExit("Set WILD_KERNEL_ROOT to the Android source-tree root.")

ROOT = Path(root).expanduser().resolve()
OUT = Path(
    os.environ.get("WILD_KERNEL_OUT", str(ROOT / "out/wild-kernel-6.12.81"))
).expanduser().resolve()
BUILD_ID = os.environ.get("WILD_BUILD_ID", "manual")
if not re.fullmatch(r"[A-Za-z0-9._-]+", BUILD_ID):
    raise SystemExit("WILD_BUILD_ID may contain only letters, digits, dot, underscore, and hyphen.")

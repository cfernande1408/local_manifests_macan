#!/usr/bin/env python3
"""Apply Wild's localversion to the resolved output configuration."""

from pathlib import Path
import subprocess

from paths import OUT, ROOT

KERNEL = ROOT / "kernel/platform/kernel-6.12/common"
CONFIG = KERNEL / "scripts/config"
CFG = OUT / ".config"

subprocess.run([
    str(CONFIG), "--file", str(CFG), "--set-str", "LOCALVERSION", "-android16-OP-WILD"
], check=True)
subprocess.run([str(CONFIG), "--file", str(CFG), "-d", "LOCALVERSION_AUTO"], check=True)
print(f"Finalized {CFG}")

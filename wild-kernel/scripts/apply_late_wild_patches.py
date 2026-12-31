#!/usr/bin/env python3
"""Apply late Wild patches that now match after the core feature stack."""

from pathlib import Path
import subprocess

from paths import ROOT

KERNEL = ROOT / "kernel/platform/kernel-6.12/common"
PATCHES = ROOT / "sources/kernel_patches"
FILES = [
    "common/use_unlikely_wrap_cpufreq.patch",
    "common/vendor_modules/0001-Support-conditional-vendor-modules-blacklisting-6.1-and-above.patch",
    "common/fake_config.patch",
]

for name in FILES:
    data = (PATCHES / name).read_bytes()
    base = ["patch", "--batch", "--forward", "--no-backup-if-mismatch", "-p1"]
    dry = subprocess.run(base[:2] + ["--dry-run"] + base[2:], cwd=KERNEL,
                         input=data, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if dry.returncode:
        raise SystemExit(f"Patch no longer matches: {name}\n{dry.stdout.decode(errors='replace')}")
    done = subprocess.run(base, cwd=KERNEL, input=data,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if done.returncode:
        raise SystemExit(f"Patch failed after dry-run: {name}\n{done.stdout.decode(errors='replace')}")
    print(f"APPLIED {name}")

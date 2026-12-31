#!/usr/bin/env python3
"""Apply Wild v2.4.0-r3's SUSFS integration to the pinned KernelSU-Next tree."""

from pathlib import Path
import shutil
import subprocess
import sys

from paths import ROOT

KSUN = ROOT / "kernel/platform/kernel-6.12/KernelSU-Next"
SUSFS_PATCH = ROOT / "sources/susfs/kernel_patches/KernelSU/10_enable_susfs_for_ksu.patch"
FIX_DIR = ROOT / "sources/kernel_patches/next/susfs_fix_patches/v2.4.0"


def run_patch(patch_file: Path, *, allow_rejects: bool = False) -> int:
    print(f"Applying {patch_file.relative_to(ROOT)}")
    result = subprocess.run(
        ["patch", "-p1", "--forward", "--batch"],
        cwd=KSUN,
        input=patch_file.read_bytes(),
        check=False,
    )
    if result.returncode and not allow_rejects:
        raise SystemExit(f"Patch failed: {patch_file.name} (exit {result.returncode})")
    return result.returncode


run_patch(SUSFS_PATCH, allow_rejects=True)
rejects = sorted((KSUN / "kernel").rglob("*.rej"))
if not rejects:
    print("The SUSFS KernelSU patch applied cleanly.")

for reject in rejects:
    fix = FIX_DIR / f"fix_{reject.stem}.patch"
    if not fix.is_file():
        raise SystemExit(f"No Wild repair patch for {reject.relative_to(KSUN)}")
    run_patch(fix)

remaining = sorted((KSUN / "kernel").rglob("*.rej"))
reject_archive = ROOT / "patches/rejects/KernelSU"
for reject in remaining:
    archived = reject_archive / reject.relative_to(KSUN)
    archived.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(reject), str(archived))
    print(f"Archived repaired upstream reject: {archived.relative_to(ROOT)}")

run_patch(FIX_DIR / "overwrite_hook_mode.patch")
run_patch(FIX_DIR / "ksu_toolkit.patch")
print("Wild KernelSU/SUSFS integration patches applied; repair patches succeeded and reject snapshots were archived.")

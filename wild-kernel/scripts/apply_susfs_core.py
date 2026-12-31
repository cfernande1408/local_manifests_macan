#!/usr/bin/env python3
"""Install Wild's pinned SUSFS core onto the LineageOS 6.12.81 source."""

from pathlib import Path
import re
import shutil
import subprocess
import os

from paths import ROOT

KERNEL = ROOT / "kernel/platform/kernel-6.12/common"
SUSFS = ROOT / "sources/susfs/kernel_patches"
PATCHES = ROOT / "sources/kernel_patches/next/susfs_fix_patches/v2.4.0"
COMPAT = ROOT / "sources/wild-kernels/scripts/kernel_fix_patches/apply_kernel_compat.py"
OUT = Path(os.environ.get("WILD_KERNEL_OUT", ROOT / "out/wild-kernel-6.12.81"))
STATE = OUT / "susfs-compat-state.json"


def install_sources() -> None:
    for source_dir, target_dir in (
        (SUSFS / "fs", KERNEL / "fs"),
        (SUSFS / "include/linux", KERNEL / "include/linux"),
    ):
        for source in sorted(source_dir.iterdir()):
            target = target_dir / source.name
            if target.exists():
                if not source.is_file() or source.read_bytes() != target.read_bytes():
                    raise SystemExit(f"Refusing to overwrite existing SUSFS source: {target}")
                continue
            if not source.is_file():
                raise SystemExit(f"Unexpected non-file SUSFS source: {source}")
            shutil.copy2(source, target)


def run_compat(stage: int) -> None:
    subprocess.run([
        "python3", str(COMPAT), "--stage", str(stage), "--root", str(KERNEL),
        "--kmi", "android16-6.12", "--sublevel", "81", "--soc", "sm8845",
        "--state", str(STATE),
    ], check=True)


def patch_command(patch_file: Path, *, dry_run: bool) -> subprocess.CompletedProcess:
    command = ["patch", "--batch", "--forward", "--no-backup-if-mismatch", "-p1"]
    if dry_run:
        command.insert(2, "--dry-run")
    return subprocess.run(command, cwd=KERNEL, input=patch_file.read_bytes(),
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)


def failed_hunks(output: str) -> list[str]:
    return re.findall(r"Hunk #(\d+) FAILED", output)


def ensure_reject_is_already_applied(reject: Path) -> None:
    lines = reject.read_text().splitlines()
    target = reject.with_suffix("")
    source_lines = set(target.read_text().splitlines())
    additions = [
        line[1:] for line in lines
        if line.startswith("+") and not line.startswith("+++")
    ]
    missing = [line for line in additions if line not in source_lines]
    if missing:
        raise SystemExit(
            f"Wild SUSFS fix left unapplied additions in {target}: {missing[0]}"
        )
    reject.unlink()


def apply_core_patch() -> None:
    main_patch = SUSFS / "50_add_susfs_in_gki-android16-6.12.patch"
    fix_patch = PATCHES / "fix_50_add_susfs_in_gki-android16-6.12.patch"
    dry = patch_command(main_patch, dry_run=True)
    if dry.returncode == 0:
        applied = patch_command(main_patch, dry_run=False)
        if applied.returncode:
            raise SystemExit(applied.stdout.decode(errors="replace"))
    else:
        dry_output = dry.stdout.decode(errors="replace")
        if "2 out of 8 hunks FAILED" not in dry_output or \
           failed_hunks(dry_output) != ["5", "6"] or \
           "fs/proc/task_mmu.c" not in dry_output:
            raise SystemExit(f"Unexpected SUSFS core mismatch:\n{dry_output}")
        applied = patch_command(main_patch, dry_run=False)
        applied_output = applied.stdout.decode(errors="replace")
        if applied.returncode == 0 or \
           "2 out of 8 hunks FAILED" not in applied_output or \
           failed_hunks(applied_output) != ["5", "6"]:
            raise SystemExit(f"Unexpected SUSFS core patch result:\n{applied_output}")

        reject = KERNEL / "fs/proc/task_mmu.c.rej"
        if not reject.is_file():
            raise SystemExit("Expected SUSFS task_mmu reject was not created.")
        fixed = patch_command(fix_patch, dry_run=False)
        fixed_output = fixed.stdout.decode(errors="replace")
        if fixed.returncode and (
            "1 out of 3 hunks FAILED" not in fixed_output or
            failed_hunks(fixed_output) != ["1"]
        ):
            raise SystemExit(f"Unexpected SUSFS compatibility patch result:\n{fixed_output}")
        ensure_reject_is_already_applied(reject)
        print("Applied Wild SUSFS compatibility patch; verified all rejected additions.")

    run_compat(2)
    print("Applied Wild SUSFS core and compatibility stages.")


install_sources()
run_compat(1)
apply_core_patch()

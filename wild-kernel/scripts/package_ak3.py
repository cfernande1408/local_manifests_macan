#!/usr/bin/env python3
"""Package the built kernel with Wild's pinned AnyKernel3 workflow."""

from pathlib import Path
import hashlib
import re
import shutil
import subprocess

from paths import BUILD_ID, OUT, ROOT

SOURCE_AK3 = ROOT / "sources/AnyKernel3"
IMAGE = OUT / "arch/arm64/boot/Image"
PATCH = ROOT / "sources/kernel_patches/common/bbg/0001-Enable-volume-input-to-enable-bbg-efisp-patch.patch"
KERNEL = ROOT / "kernel/platform/kernel-6.12/common"
SUFFIX = f"-{BUILD_ID}"
STAGE = OUT / f"package/AnyKernel3-OP15r-6.12.81{SUFFIX}"
ARTIFACTS = ROOT / "artifacts"
RELEASE = "6.12.81"
NAME = f"AK3_OP15r_A16_6.12.81_KSUN_33776_SuSFS_v2.4.0_Lineage-port{SUFFIX}.zip"
ARCHIVE = ARTIFACTS / NAME
IMAGE_NAME = f"Image-6.12.81-android16-OP-WILD{SUFFIX}"
IMAGE_OUT = ARTIFACTS / IMAGE_NAME

if not IMAGE.is_file():
    raise SystemExit(f"Built Image not found: {IMAGE}")
if not SOURCE_AK3.is_dir() or not (SOURCE_AK3 / "anykernel.sh").is_file():
    raise SystemExit(f"Pinned AnyKernel3 tree not found: {SOURCE_AK3}")
if STAGE.exists():
    raise SystemExit(f"Refusing to overwrite an existing staging directory: {STAGE}")
if ARCHIVE.exists() or IMAGE_OUT.exists():
    raise SystemExit("Refusing to overwrite an existing package or Image artifact.")

STAGE.parent.mkdir(parents=True, exist_ok=True)
shutil.copytree(SOURCE_AK3, STAGE, ignore=shutil.ignore_patterns(".git", ".github"))
shutil.copy2(IMAGE, STAGE / "Image")
(STAGE / "OP15r_A16.txt").write_text("v2.4.0\n")

anykernel = STAGE / "anykernel.sh"
script = anykernel.read_text()
script, count = re.subn(r"(?m)^do\.check_boot_version=.*$", "do.check_boot_version=1", script, count=1)
if count != 1:
    raise SystemExit("Could not set do.check_boot_version=1 in anykernel.sh")
anykernel.write_text(script)

data = PATCH.read_bytes()
base = ["patch", "--batch", "--forward", "--no-backup-if-mismatch", "-p1"]
dry = subprocess.run(base[:2] + ["--dry-run"] + base[2:], cwd=STAGE,
                     input=data, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
if dry.returncode:
    raise SystemExit(f"Wild BBG package patch no longer matches:\n{dry.stdout.decode(errors='replace')}")
applied = subprocess.run(base, cwd=STAGE, input=data,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
if applied.returncode:
    raise SystemExit(f"Wild BBG package patch failed:\n{applied.stdout.decode(errors='replace')}")

susfs_header = KERNEL / "include/linux/susfs.h"
susfs_match = re.search(r'#define SUSFS_VERSION\s+"([^"]+)"', susfs_header.read_text())
susfs_version = susfs_match.group(1) if susfs_match else "v2.4.0"
image_hash = hashlib.sha256(IMAGE.read_bytes()).hexdigest()
meta = [
    "OnePlus 15R KSUN/SUSFS Lineage common-kernel port",
    f"Kernel release: {RELEASE}",
    f"Image SHA256: {image_hash}",
    "Kernel common: LineageOS android16-6.12-2026-06 @ 215f632699682bd14b728cb2e20a57e5c7dc66bb",
    "KSUN: 5fcb1bab1b4240f76cc6a76b7402d3bcce43f1f6 (version 33776)",
    f"SUSFS: {susfs_version} @ 645cbae074d0c2d13490af771ec35326e399e816",
    "Wild kernel patches: 8a39172af1c1f96d93f41c865cd0ff1ab7e762f2",
    "AnyKernel3: 0b46673ae91aee8d60bd6ee257b4d56d3f6a0114",
    "Build toolchain: Ubuntu Clang/LLVM 21; Rust 1.82.0; bindgen 0.72.1",
    "Compatibility status: device boot, SM8845 vendor module KMI, and recovery behavior are unverified.",
]
(STAGE / "BUILD-METADATA.txt").write_text("\n".join(meta) + "\n")

ARTIFACTS.mkdir(exist_ok=True)
result = subprocess.run([
    "zip", "-r9", str(ARCHIVE), ".", "-x", "*.git*", "-x", "README.md"
], cwd=STAGE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
if result.returncode:
    raise SystemExit(f"ZIP creation failed:\n{result.stdout}")

shutil.copy2(IMAGE, IMAGE_OUT)
print(f"ZIP: {ARCHIVE}")
print(f"ZIP bytes: {ARCHIVE.stat().st_size}")
print(f"ZIP SHA256: {hashlib.sha256(ARCHIVE.read_bytes()).hexdigest()}")
print(f"Image: {IMAGE_OUT}")
print(f"Image SHA256: {image_hash}")

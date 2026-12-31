#!/usr/bin/env python3
"""Run the Wild-style ARM64 Image build and preserve a readable build log."""

from pathlib import Path
import subprocess
import sys

from paths import BUILD_ID, OUT, ROOT

KERNEL = ROOT / "kernel/platform/kernel-6.12/common"
LOGS = ROOT / "logs"
RUSTC = ROOT / "sources/toolchains/rust-1.82.0/bin/rustc"
RUSTFMT = ROOT / "sources/toolchains/rust-1.82.0/bin/rustfmt"
LOGS.mkdir(exist_ok=True)
LOG = LOGS / f"build-{BUILD_ID}.log"
if LOG.exists():
    raise SystemExit(f"Refusing to overwrite an existing build log: {LOG}")

command = [
    "make", "-C", str(KERNEL), "-j4", f"O={OUT}", "ARCH=arm64", "LLVM=-21",
    "LLVM_IAS=1", "CC=clang-21", f"RUSTC={RUSTC}", f"RUSTFMT={RUSTFMT}", "BINDGEN=bindgen",
    "KCFLAGS=-Wno-error -pipe -mcpu=oryon-1 -O2",
    "KCPPFLAGS=-DCONFIG_OPTIMIZE_INLINING",
    "CONFIG_FAKE_DISABLE=CONFIG_TCP_CONG_ADVANCED CONFIG_IP6_NF_NAT", "Image",
]

with LOG.open("w") as stream:
    result = subprocess.run(command, cwd=KERNEL, stdout=stream, stderr=subprocess.STDOUT)
print(f"Build exit code: {result.returncode}")
print(f"Log: {LOG}")
lines = LOG.read_text(errors="replace").splitlines()
print("\n".join(lines[-100:]))
sys.exit(result.returncode)

#!/usr/bin/env bash
set -euo pipefail

BUILD_ROOT="${1:-${ANDROID_BUILD_TOP:-}}"
if [[ -z "$BUILD_ROOT" ]]; then
  echo "Usage: $0 <Android source-tree root>" >&2
  exit 2
fi

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
export WILD_KERNEL_ROOT="$(realpath "$BUILD_ROOT")"
export WILD_KERNEL_OUT="${WILD_KERNEL_OUT:-$WILD_KERNEL_ROOT/out/wild-kernel-6.12.81}"
export WILD_BUILD_ID="${WILD_BUILD_ID:-$(date -u +%Y%m%d-%H%M%S)}"
export PYTHONDONTWRITEBYTECODE=1
COMMON="$WILD_KERNEL_ROOT/kernel/platform/kernel-6.12/common"
EXPECTED_COMMON="215f632699682bd14b728cb2e20a57e5c7dc66bb"

if [[ ! -d "$COMMON" ]] ||
   ! git -C "$COMMON" rev-parse --verify HEAD >/dev/null 2>&1 ||
   [[ "$(git -C "$COMMON" rev-parse HEAD)" != "$EXPECTED_COMMON" ]]; then
  echo "kernel/common must be pinned to $EXPECTED_COMMON; sync the Wild source manifest." >&2
  exit 1
fi
if [[ -n "$(git -C "$COMMON" status --porcelain --untracked-files=all)" ]]; then
  echo "kernel/common must be clean before applying the Wild patches." >&2
  exit 1
fi

for tool in clang-21 bindgen python3 make patch zip git; do
  command -v "$tool" >/dev/null || {
    echo "Required build tool not found: $tool" >&2
    exit 1
  }
done

RUSTC="$WILD_KERNEL_ROOT/sources/toolchains/rust-1.82.0/bin/rustc"
RUSTFMT="$WILD_KERNEL_ROOT/sources/toolchains/rust-1.82.0/bin/rustfmt"
if [[ ! -x "$RUSTC" || ! -x "$RUSTFMT" ]]; then
  echo "Install the pinned Rust 1.82.0 toolchain; see wild-kernel/PORTING.md." >&2
  exit 1
fi
KSUN="$WILD_KERNEL_ROOT/kernel/platform/kernel-6.12/KernelSU-Next"
if [[ -n "$(git -C "$KSUN" status --porcelain --untracked-files=all)" ]]; then
  echo "KernelSU-Next must be clean before applying the Wild SUSFS patches." >&2
  exit 1
fi

bash "$SCRIPT_DIR/scripts/setup_kernelsu.sh"
bash "$SCRIPT_DIR/scripts/setup_baseband_guard.sh"
python3 "$SCRIPT_DIR/scripts/apply_wild_ksun_susfs.py"
python3 "$SCRIPT_DIR/scripts/apply_susfs_core.py"
patch --dry-run --batch -p1 -d "$COMMON" < "$SCRIPT_DIR/patches/0001-susfs-smaps-rollup-6.12.81.patch"
patch --forward --batch -p1 -d "$COMMON" < "$SCRIPT_DIR/patches/0001-susfs-smaps-rollup-6.12.81.patch"
python3 "$SCRIPT_DIR/scripts/apply_wild_features.py"
python3 "$SCRIPT_DIR/scripts/apply_late_wild_patches.py"
python3 "$SCRIPT_DIR/scripts/configure_wild_15r.py"

make -C "$COMMON" -j4 "O=$WILD_KERNEL_OUT" ARCH=arm64 LLVM=-21 LLVM_IAS=1 CC=clang-21 \
  "RUSTC=$RUSTC" "RUSTFMT=$RUSTFMT" BINDGEN=bindgen \
  'KCFLAGS=-Wno-error -pipe -mcpu=oryon-1 -O2' \
  KCPPFLAGS=-DCONFIG_OPTIMIZE_INLINING \
  'CONFIG_FAKE_DISABLE=CONFIG_TCP_CONG_ADVANCED CONFIG_IP6_NF_NAT' gki_defconfig

python3 "$SCRIPT_DIR/scripts/finalize_build_config.py"
python3 "$SCRIPT_DIR/scripts/run_kernel_build.py"
python3 "$SCRIPT_DIR/scripts/package_ak3.py"

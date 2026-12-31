#!/usr/bin/env bash
set -euo pipefail

: "${WILD_KERNEL_ROOT:?Set WILD_KERNEL_ROOT to the Android source-tree root.}"
ROOT="$(realpath "$WILD_KERNEL_ROOT")"
GKI="$ROOT/kernel/platform/kernel-6.12"
COMMON="$GKI/common"
KSUN="$GKI/KernelSU-Next"
DRIVERS="$COMMON/drivers"
LINK="$DRIVERS/kernelsu"
MAKEFILE="$DRIVERS/Makefile"
KCONFIG="$DRIVERS/Kconfig"
EXPECTED_KSUN="5fcb1bab1b4240f76cc6a76b7402d3bcce43f1f6"

if [[ ! -d "$KSUN/kernel" || ! -f "$MAKEFILE" || ! -f "$KCONFIG" ]]; then
  echo "KernelSU-Next or common kernel driver files are missing; sync the pinned manifest first." >&2
  exit 1
fi
if [[ "$(git -C "$KSUN" rev-parse HEAD)" != "$EXPECTED_KSUN" ]]; then
  echo "KernelSU-Next does not match the pinned source revision." >&2
  exit 1
fi

if [[ -L "$LINK" ]]; then
  if [[ "$(realpath "$LINK")" != "$(realpath "$KSUN/kernel")" ]]; then
    echo "Refusing to replace an unexpected kernelsu symlink: $LINK" >&2
    exit 1
  fi
elif [[ -e "$LINK" ]]; then
  echo "Refusing to replace an existing kernelsu path: $LINK" >&2
  exit 1
else
  ln -s "$(realpath --relative-to="$DRIVERS" "$KSUN/kernel")" "$LINK"
fi

grep -Fqx 'obj-$(CONFIG_KSU) += kernelsu/' "$MAKEFILE" ||
  printf '\nobj-$(CONFIG_KSU) += kernelsu/\n' >> "$MAKEFILE"
if ! grep -Fqx 'source "drivers/kernelsu/Kconfig"' "$KCONFIG"; then
  grep -q '^endmenu$' "$KCONFIG" || {
    echo "Could not find endmenu in $KCONFIG." >&2
    exit 1
  }
  sed -i '/^endmenu$/i source "drivers/kernelsu/Kconfig"' "$KCONFIG"
fi

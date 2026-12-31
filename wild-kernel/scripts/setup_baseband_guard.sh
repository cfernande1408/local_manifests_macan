#!/usr/bin/env bash
set -euo pipefail

: "${WILD_KERNEL_ROOT:?Set WILD_KERNEL_ROOT to the Android source-tree root.}"
ROOT="$(realpath "$WILD_KERNEL_ROOT")"
GKI="$ROOT/kernel/platform/kernel-6.12"
COMMON="$GKI/common"
SOURCE="$ROOT/sources/baseband-guard"
BBG="$GKI/Baseband-guard"
SECURITY="$COMMON/security"
LINK="$SECURITY/baseband-guard"
EXPECTED_BBG="48d9fdea643bcb41d204541400e9d8656b97a54f"

if [[ ! -d "$SOURCE" || ! -f "$COMMON/security/Kconfig" || ! -f "$SECURITY/Makefile" ]]; then
  echo "Pinned BBG source or common security files are missing; sync the manifest first." >&2
  exit 1
fi
if [[ "$(git -C "$SOURCE" rev-parse HEAD)" != "$EXPECTED_BBG" ]]; then
  echo "BBG source does not match the pinned revision." >&2
  exit 1
fi

if [[ -L "$BBG" ]]; then
  [[ "$(realpath "$BBG")" == "$(realpath "$SOURCE")" ]] || {
    echo "Refusing to replace an unexpected BBG source symlink: $BBG" >&2
    exit 1
  }
elif [[ -e "$BBG" ]]; then
  if [[ ! -d "$BBG" || "$(git -C "$BBG" rev-parse HEAD)" != "$EXPECTED_BBG" ]]; then
    echo "Refusing to use an unexpected BBG source path: $BBG" >&2
    exit 1
  fi
else
  ln -s "$(realpath --relative-to="$GKI" "$SOURCE")" "$BBG"
fi

if [[ -L "$LINK" ]]; then
  [[ "$(realpath "$LINK")" == "$(realpath "$BBG")" ]] || {
    echo "Refusing to replace an unexpected BBG security symlink: $LINK" >&2
    exit 1
  }
elif [[ -e "$LINK" ]]; then
  echo "Refusing to replace an existing BBG security path: $LINK" >&2
  exit 1
else
  ln -s ../../Baseband-guard "$LINK"
fi

KCONFIG="$SECURITY/Kconfig"
if ! grep -Fqx 'source "security/baseband-guard/Kconfig"' "$KCONFIG"; then
  grep -q '^endmenu$' "$KCONFIG" || {
    echo "Could not find endmenu in $KCONFIG." >&2
    exit 1
  }
  sed -i '/^endmenu$/i source "security/baseband-guard/Kconfig"' "$KCONFIG"
fi

MAKEFILE="$SECURITY/Makefile"
grep -Fqx 'obj-$(CONFIG_BBG) += baseband-guard/' "$MAKEFILE" ||
  printf '\nobj-$(CONFIG_BBG) += baseband-guard/\n' >> "$MAKEFILE"

EFISP_PATCH="$ROOT/sources/kernel_patches/common/bbg/0001-Enable-abl-and-efisp-flashing-for-efisp-exploit-devices.patch"
EFISP_HEADER="$SOURCE/baseband_guard.h"
EFISP_HELPER="$SOURCE/blkdev_helper.c"
if grep -Fq 'allowlist_names_efisp_exploit' "$EFISP_HEADER" &&
   grep -Fq 'parse_oplusboot_secure_user_mode' "$EFISP_HELPER"; then
  echo "Wild EFISP BBG allowlist patch is already present."
elif grep -Fq 'allowlist_names_efisp_exploit' "$EFISP_HEADER" ||
     grep -Fq 'parse_oplusboot_secure_user_mode' "$EFISP_HELPER"; then
  echo "BBG EFISP patch is only partially present; refusing to continue." >&2
  exit 1
else
  if [[ ! -f "$EFISP_PATCH" ]]; then
    echo "Pinned Wild EFISP BBG patch is missing: $EFISP_PATCH" >&2
    exit 1
  fi
  patch --batch --dry-run --forward --no-backup-if-mismatch -p2 \
    -d "$SOURCE" < "$EFISP_PATCH"
  patch --batch --forward --no-backup-if-mismatch -p2 \
    -d "$SOURCE" < "$EFISP_PATCH"
fi

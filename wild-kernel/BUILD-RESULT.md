# Wild kernel build result

## Build

- Device target: OnePlus 15R (`macan`)
- Kernel version: `6.12.81`
- Source base: LineageOS `kernel/common`, `android16-6.12-2026-06` at
  `215f632699682bd14b728cb2e20a57e5c7dc66bb`
- Wild release base: `v2.4.0-r3`
- Build environment: Ubuntu WSL, Clang/LLVM 21.1.8, bindgen 0.72.1, Rust 1.82.0
- Build root: `/home/ash/code/15r-kernel-build-r4c`
- Output: `out/wild-kernel-6.12.81-r4/`
- Build command exit code: `0` after resuming the incremental build with the
  module-overlay converter executable-bit correction
- Compiler warnings: none

## Artifacts

| Artifact | SHA-256 |
|---|---|
| `Image-6.12.81-android16-OP-WILD-20261231-r4` | `1933cc9b5d7b7fff38a764700b1c8d06e72247ed2fa9dfdb8cae9319752077be` |
| `AK3_OP15r_A16_6.12.81_KSUN_33776_SuSFS_v2.4.0_Lineage-port-20261231-r4.zip` | `031a77d4e81948925c1533824535546bed06c683a0c7095b6968bc09d71d053c` |

The ZIP passed `unzip -t`; its embedded `Image` SHA-256 matches the standalone
Image. The resolved kernel release is `6.12.81`.
The ZIP, standalone Image, and optional ADIOS helper are attached to the
[r4 GitHub release](https://github.com/ashwini215/local_manifests_macan/releases/tag/wild-op15r-6.12.81-r4).

## Feature audit

The resolved config and source include KSUN 33776, SUSFS v2.4.0 and priority
UID filtering, BBG with Wild's EFISP/ABL allowlist, BBR, IPv4 TTL/IPv6
hop-limit, IP sets, IPv6 NAT, Unicode, Droidspaces, NTSync, 900 mA SDP charging,
USB-ADB Gate, ADIOS, and Wild's adb/JDWP hiding. The AnyKernel installer
contains the EFISP mode selection. The Lineage `limits_changed` memory barrier
is preserved in the forward-ported schedutil optimizations. The USB-ADB Gate
driver and KernelSU-Next RC trigger both compiled into the Image.

The resolved config selects ADIOS as the default MQ scheduler. The ROM may
still select BFQ after boot; Wild's optional [`force-adios.sh`](force-adios.sh)
userspace workaround remains separate and is not installed by the AnyKernel
ZIP.

## Limitations

This is a forward-port of Wild's enabled OP15r changes onto the LineageOS
6.12.81 common kernel, not a byte-for-byte Wild kernel or the SM8845
6.12.38 source branch. The kernel was not flashed or boot-tested. Matching
vendor modules/KMI and recovery behavior remain unverified, so this build
cannot be called flash-ready or confirmed compatible with the ROM. The
AnyKernel package enables the boot-version check but does not validate the
device or module ABI.

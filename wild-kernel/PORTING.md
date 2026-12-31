# OnePlus 15R KSUN/SUSFS port

## Source selection

Exact repository, manifest, and toolchain pins are listed in
[`SOURCES.lock`](SOURCES.lock).

The requested LineageOS 6.12.81 base is `kernel/common`, pinned to
`android16-6.12-2026-06` at `215f632699682bd14b728cb2e20a57e5c7dc66bb`.
The LineageOS manifest maps it to `kernel/platform/kernel-6.12/common`.
The separate `android_kernel_oneplus_sm8850` repository is mapped under
`kernel/platform/kernel-6.12/vendor/oneplus/sm8850`; its own Makefile reports
6.11.0. It is not the common 6.12.81 base used for this image build.

WildKernels v2.4.0-r3 targets Android 16 / 6.12.38 for its OnePlus 15R
(`canoe`) using the OnePlus SM8845 common and module source branches. This
port keeps the LineageOS common 6.12.81 source and applies the release’s
KSUN/SUSFS and feature patches where their contexts match. It does not merge
the Wild SM8845 kernel history or build that branch’s device modules against
6.12.81. The Lineage vendor source name (`sm8850`) and the Wild 15R source
name (`sm8845`) therefore remain a device compatibility boundary; the result
has not been verified to boot on a 15R.

## Applied integration

- KSUN commit `5fcb1bab1b4240f76cc6a76b7402d3bcce43f1f6` (reported as
  version 33776), SUSFS `v2.4.0` commit
  `645cbae074d0c2d13490af771ec35326e399e816`, and Wild kernel patches commit
  `8a39172af1c1f96d93f41c865cd0ff1ab7e762f2`.
- SUSFS common-kernel sources and the Wild `v2.4.0` 6.12.81 compatibility
  patch, plus Wild's stage-1/stage-2 source compatibility adjustments and the
  additional `show_smaps_rollup()` SUS_MAP guard in
  [`patches/0001-susfs-smaps-rollup-6.12.81.patch`](patches/0001-susfs-smaps-rollup-6.12.81.patch).
- Wild’s matching 6.12 feature patches for module overlay, SDP charging,
  USB ADB gate, BBG, ADIOS, NTSync, Unicode, BBR, TTL, IP sets, Droidspaces,
  adb/JDWP socket hiding, vendor module blacklisting, fake config, and the
  matching optimization set. The local JDWP/SUSFS placement fix keeps the
  socket check outside the `i_mapping == NULL` branch.
- The Wild OP15r EFISP/ABL BBG allowlist patch is applied to the pinned BBG
  source during setup. The AnyKernel installer separately offers the EFISP
  mode selection.
- Wild's Android 16 Droidspaces cleanup is retained: mqueue and devtmpfs
  anonymous-device numbering is restored after applying Droidspaces patches.
- Wild's `clear_page` alignment optimization is adapted to the Lineage
  assembly entry point. The schedutil patch set is forward-ported while
  preserving Lineage's `limits_changed` memory barrier and limit-update
  handling; the rate-limit and frequency-step optimizations are included.
- BBG source pinned at `48d9fdea643bcb41d204541400e9d8656b97a54f`.

Some Wild patches assume the OnePlus SM8845 downstream common tree and need
source-specific adaptation rather than direct application. The schedutil
workflow intentionally rejects any source shape other than the known
Lineage 6.12.81 mismatch; if the Wild patch's rejected hunk or surrounding
Lineage barriers change, the build stops for review. Wild’s matching
`fair_6.12_d40d3f77.patch` is applied. BBRv3, PLC, Hmbird, and ptrace patches
are disabled or skipped as in the OP15r release configuration.

## ADIOS boot-time workaround

The compiled config enables both `CONFIG_MQ_IOSCHED_ADIOS` and
`CONFIG_MQ_IOSCHED_DEFAULT_ADIOS`. The ROM may still select BFQ from its init
scripts after boot. Wild's suggested workaround is the companion
[`force-adios.sh`](force-adios.sh), which waits for boot completion and then
selects ADIOS for writable `sd*` and `mmcblk*` queues.

To use it, place the script at
`/data/adb/boot-completed.d/force-adios.sh`, create that directory if needed,
and set executable permissions:

```sh
chmod 755 /data/adb/boot-completed.d/force-adios.sh
```

The script is a userspace
workaround: it is not compiled into the kernel Image or automatically
installed by the AnyKernel ZIP. It only works if the device's root setup runs
scripts from `boot-completed.d`.

## Build from a LineageOS tree

The optional source manifest and build scripts are in this directory. They
produce a standalone AnyKernel3 package; they do not replace the kernel used
by the normal LineageOS `m bacon` build.

Set `LOCAL_MANIFEST_REPO` to this repository's checkout, copy the pinned Wild
source manifest into the Android source tree, then sync its projects:

```sh
LOCAL_MANIFEST_REPO=/path/to/local_manifests_macan
cp "$LOCAL_MANIFEST_REPO/wild-kernel/manifests/wild-kernel-sources.xml" \
  "$ANDROID_BUILD_TOP/.repo/local_manifests/"
cd "$ANDROID_BUILD_TOP"
repo sync -c kernel/platform/kernel-6.12/common \
  sources/wild-kernels sources/kernel_patches \
  kernel/platform/kernel-6.12/KernelSU-Next sources/susfs \
  sources/AnyKernel3 sources/baseband-guard
```

Install the checksum-pinned Rust compiler once, then build from a clean
kernel source tree. The scripts use `WILD_KERNEL_ROOT` to find the Android
tree and default their output to the isolated
`out/wild-kernel-6.12.81/` directory. Each build gets a unique
`WILD_BUILD_ID` by default; set it explicitly to select a stable name.

```sh
bash /path/to/local_manifests_macan/wild-kernel/scripts/setup_rust.sh "$ANDROID_BUILD_TOP"
bash /path/to/local_manifests_macan/wild-kernel/build.sh "$ANDROID_BUILD_TOP"
```

The build requires Ubuntu WSL, Clang/LLVM 21, bindgen 0.72.1, Python 3, make,
patch, and zip. It compiles the `Image` target with the pinned Wild feature
patches and writes the package under `artifacts/`. Do not run it on a tree
where these patches have already been applied.

## Compatibility warning

This is a compiled port, not a device-validated kernel. Wild's 15R manifest
uses SM8845 common and module sources at 6.12.38; this port uses LineageOS
`kernel/common` 6.12.81 and the Lineage vendor source named `sm8850`. The
device modules/KMI, boot, and recovery remain unverified. The AnyKernel ZIP
has no device check and writes the boot partition. Do not flash it until
compatibility has been established on the target device.

## Build result

See [`BUILD-RESULT.md`](BUILD-RESULT.md) for the current build hashes and
validation.

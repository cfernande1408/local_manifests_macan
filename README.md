# LineageOS 24.0 for OnePlus 15R (macan) — OSS kernel

Local manifest to build **unofficial** LineageOS 24.0 (Android 17) for the
OnePlus 15R (`macan`, CPH2769) with the kernel built **from source**.

Maintainer: dlearin

## What this is

- Common tree, kernel, devicetrees, modules and `hardware/oplus` come
  straight from the [LineageOS](https://github.com/LineageOS) org.
- The `macan` device tree is a fork of
  [OnePlus-SM8850-Development](https://github.com/OnePlus-SM8850-Development)
  (by chandu078) with the changes below, until an official `macan` tree
  lands in LineageOS.
- The `macan` blobs are extracted from the stock OTA (see below). The
  common blobs come from [TheMuppets](https://github.com/TheMuppets).

### Changes on top of the upstream macan tree

Device tree ([`lineage-24.0-oss`](https://github.com/cfernande1408/android_device_oneplus_macan/tree/lineage-24.0-oss)), oldest first:

| Commit | Why |
|---|---|
| `macan: Build kernel from LineageOS sources` | Disable the prebuilt kernel and select `macan_dtbo_config` via `TARGET_KERNEL_BAZEL_FLAGS`, like fairlady/infiniti. |
| `macan: Ship face unlock algorithm library` | The common face HAL links against `libstfaceunlockocl_uff` (a dummy in common), same as infiniti. |
| `macan: Install ACDB where AGM expects it` | Audio calibration files in the paths AGM loads them from. |
| `macan: Enable burn-in protection` | OLED burn-in protection. |
| `macan: Drop prebuilt kernel option` | The kernel is always built from source. |
| `macan: Ship ACDB and face lib via vendor` | Declare them in `proprietary-files.txt`. |
| `macan: Raise SurfaceFlinger idle timer` | 80 → 500 ms. Fixes screen flicker while typing (60/120 Hz switching). |
| `macan: Reboot on kernel panic` | `qcom_dload_mode.download_mode=0`: reboot instead of hanging in crash dump mode. |
| `macan: Drop SenseTime lib from Live Photo blobs` | Match infiniti. |
| `macan: Don't auto-upgrade hotspot to bridged` | Match stock. Only applies when restoring a hotspot backup, so it does not fix the intermittent hotspot (see Known issues). |
| `macan: Ship face unlock TA firmware` | Without the `uff_face` trusted app the face HAL never starts. Match infiniti. |
| `macan: Enable vibration intensity levels` | Three intensity levels in Settings, like stock. |
| `macan: Ship haptics RAM firmware` | Waveforms the Awinic driver loads into the haptics chip at boot. |
| `macan: Enable ELF checks for camera provider` | Drop `DISABLE_DEPS` so missing camera libraries fail the build instead of the boot. |

### Changes pending in Gerrit

Picked by [`scripts/picks.sh`](scripts/picks.sh) until they are merged:

| Change | Repo | Why |
|---|---|---|
| [509163](https://review.lineageos.org/c/LineageOS/android_kernel_oneplus_sm8850-modules/+/509163), [509164](https://review.lineageos.org/c/LineageOS/android_kernel_oneplus_sm8850-modules/+/509164) | sm8850-modules | Factory Wi-Fi MAC. icnss2 ports of LuK1337's cnss2 fixes. |
| [518815](https://review.lineageos.org/c/LineageOS/android_kernel_oneplus_sm8850-devicetrees/+/518815) | sm8850-devicetrees | Include smem-mailbox in alor. Fixes kernel panics on Wi-Fi reconnect with the screen off. Found by hekomat. |
| [518814](https://review.lineageos.org/c/LineageOS/android_lineage-sdk/+/518814) | lineage-sdk | Catch UnsupportedOperationException from LiveDisplay HAL calls instead of crashing. |
| [507927](https://review.lineageos.org/c/LineageOS/android_kernel_oneplus_sm8850-devicetrees/+/507927) | sm8850-devicetrees | ramoops console, for logs after a kernel panic. Abandoned upstream, debug aid only. |

## Build

### Sync

```bash
repo init -u https://github.com/LineageOS/android.git -b lineage-24.0 --git-lfs --no-clone-bundle
mkdir -p .repo/local_manifests
curl -L https://raw.githubusercontent.com/cfernande1408/local_manifests_macan/lineage-24.0/macan.xml \
  -o .repo/local_manifests/macan.xml
repo sync -c -j8 --force-sync --no-tags --no-clone-bundle
```

### Blobs

Get the full OxygenOS OTA zip for CPH2769, version 16.0.10.600 (EX01), and
extract only the `macan` blobs (the common ones come from TheMuppets):

```bash
sudo apt install erofs-utils
cd device/oneplus/macan
./extract-files.py /path/to/CPH2769_16.0.10.600_EX01.zip --only-target
cd -
```

### Pending changes

```bash
bash .repo/local_manifests/scripts/picks.sh
```

### Compile

```bash
source build/envsetup.sh
source vendor/lineage/vars/aosp_target_release
lunch lineage_macan-${aosp_target_release}-userdebug
m bacon target-files-package otatools
```

The first `lunch` also syncs the kernel 6.12 build environment
(`kernel/platform/kernel-6.12`) through roomservice.

### Sign with your own keys (recommended)

```bash
curl -LO https://raw.githubusercontent.com/cfernande1408/local_manifests_macan/lineage-24.0/scripts/sign-macan.sh
bash sign-macan.sh
```

On the first run it creates the keys in `~/.android-certs`. Keep them
private and backed up: a build signed with other keys can't be installed
over yours without wiping data. Signing needs about 40 GB free
(`NEED_GB=36` lowers the check). The output goes to `release/`.

Tips:

- If `systemd-oomd` kills the build, stop it while building:
  `sudo systemctl mask --runtime systemd-oomd.service systemd-oomd.socket`
- With limited RAM use `m -j8` (or lower).
- To debug a bootloop, build with `export WITH_ADB_INSECURE=true` to get adb
  without authorization during boot. Never ship such a build.

## Install notes

- The zip flashes the EU firmware (16.0.10.600), so ROM and firmware always
  match. The Ace 6T is not supported.
- Updating between builds signed with the same keys needs no data wipe:
  sideload the ROM, reboot to recovery, sideload GApps again, reboot.

## Known issues

- Screen flickers every few seconds on some screens. Not caused by
  brightness changes; refresh rate switching is the next suspect.
- Color modes (Natural/Pro/Saturated) don't set the panel color effect
  (`/sys/kernel/oplus_display/seed` stays at 0).
- Hotspot can be intermittent.

## TODO

| Item | Status |
|---|---|
| Stock vibrator HAL instead of the RichTap HAL with the OnePlus 12 `aac_richtap.config` | In testing |
| Generate `thermal-engine.conf` and `charger_cool_down.conf` from stock policies | In testing |
| Follow sm8850-common: drop DSP modules it now ships, enable the FusionLight `sensors.oplus` plugin | In testing |
| Ship blobs infiniti has and macan was missing: camera OEM layer (GCam digital zoom applied twice, reported by alonl), Dolby Vision service, HDR LUT, FusionLight profile | In testing |
| Set the panel seed for each color mode (as chandu078 did for infiniti) | Planned |
| Screen flicker | Investigating |
| Light sensor props and NFC overlay: compare with stock | Planned |
| Audio spatializer (`libOplusSpatializerAidl`, `liboplus_audiox`, `odm/etc/spatializer`): needs a blob patch and audio config changes like infiniti | Later |
| Camera libs infiniti ships (`libdscaalgo`, `libPDParamParser`, `aiboost` SR): add only if the camera needs them | Later |
| Open source Awinic haptics (clean driver + QTI vibrator HAL, as proposed for volkswagen) | Waiting for upstream |
| `xbl_ramdump` reserved memory at the stock address | Low priority |

## Credits

- [chandu078](https://github.com/chandu078) and the OnePlus SM8850 maintainers
  for the device trees and the LineageOS kernel work
- [LuK1337](https://github.com/LuK1337) for the cnss2 MAC fixes ported to
  icnss2
- hekomat (XDA) for finding and testing the smem-mailbox fix
- alonl (XDA) for tracking down the missing camera OEM layer
- [LineageOS](https://lineageos.org)
- [TheMuppets](https://github.com/TheMuppets) for the common vendor blobs
- OnePlus for the [kernel sources](https://github.com/OnePlusOSS)

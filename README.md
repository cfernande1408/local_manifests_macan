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
| `macan: Switch to stock vibrator HAL` | Use the stock Oplus vibrator HAL instead of the RichTap HAL with the OnePlus 12 `aac_richtap.config`. |
| `macan: Generate thermal-engine.conf from stock` | Generate `thermal-engine.conf` and `charger_cool_down.conf` from the stock policies with the `hardware/oplus` helper. Without them shell temperature never throttles CPU, GPU or charging. |
| `macan: Drop DSP modules shipped by common` | sm8850-common ships them now; the duplicates break the build. |
| `macan: Enable fusionlight sensors.oplus plugin` | Ambient light through the Oplus FusionLight sensor, like stock. |
| `macan: Ship camera OEM layer` | Without it GCam applies the digital zoom twice. Found by alonl. |
| `macan: Ship Dolby Vision service` | Dolby Vision service from stock, like infiniti. |
| `macan: Ship HDR tone mapping LUT` | BT.2020 to sRGB LUT for HDR content. |
| `macan: Ship FusionLight profile` | Profile the FusionLight sensor loads. |
| `macan: Set missing sensors props` | Stock FusionLight props (`high_pwm_rgb` and others). Fixes the auto-brightness oscillation that made the screen flicker in dim light. |
| `macan: Fix display density mapping` | 540 at 1272x2800 and 458 at 1080x2376, matching the build. |
| `macan: Configure auto brightness from stock` | Stock P_7 brightness curve (2–784 nits), default 0.40, HBM transition at 0.8585, lux levels and darkening thresholds like infiniti. |
| `macan: Ship own touch HAL` | Workaround. The touch HAL in sm8850-common (from COS 11.C.80) crashes on macan and causes a boot loop. Ship the CPH2769 one as `-macan`, patched to `libtinyxml2-v36`. |
| `macan: Patch camera blobs to libtinyxml2-v36` | Same fixups as infiniti. |
| `macan: Ship own sensing hub API for camera` | Workaround. With the `libsensinghubapi.so` in sm8850-common (from COS 11.C.80) the camera crashes in OIS setup. Ship the CPH2769 one as `libsensinghubapi-macan.so`. |
| `macan: Drop own touch HAL` | The sm8850-common touch HAL works on macan now that sm8850-modules has the HBP5 report interface, so the own copy is gone. |

The panel dimming (DC above 25% brightness, high frequency PWM below) is
the same as stock: the AA607 panel commands in the LineageOS devicetree
match the stock ones.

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

The OTA images don't fit in a RAM-backed `/tmp` (the default on Debian 13).
If extraction fails with an erofs I/O error, point `TMPDIR` to a folder on
disk, for example `TMPDIR=~/android/tmp ./extract-files.py ...`.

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

- Color modes (Natural/Pro/Saturated) don't set the panel color effect
  (`/sys/kernel/oplus_display/seed` stays at 0).
- Hotspot can be intermittent.

## TODO

| Item | Status |
|---|---|
| Report the sm8850-common `libsensinghubapi.so` camera crash on macan, and drop the `-macan` copy once common works | Planned |
| Test GCam 2x zoom, all lenses in Aperture, face detection focus and AOD on the current build | To test |
| Vibrator HAL SELinux denial: `search` on `block_device` | To check |
| Random reboot: rotating the screen while pulling down the shade (blurred, then green screen, then reboot). No kernel log kept; reproduce with the ramoops console picked | Investigating |
| LHDCv5: AOSP encoder and the QTI Bluetooth HAL path are there, needs a test with LHDC headphones | To test |
| Check whether the camera blobs need the `libtinyxml2-v36` fixups on macan (the camera worked without them) | To check |
| `CameraHWConfiguration`: test with face detection (`fdSupport`) enabled | Low priority |
| Set the panel seed for each color mode (as chandu078 did for infiniti) | Planned |
| Widevine provisioning 4.0 prop for non-CN variants (decommonized in sm8850-common, infiniti `b0c62bc`) | Planned |
| Regional key attestation props (`ro.product.*_for_attestation`, infiniti `8d61df1`) | Planned |
| Relocate `media_codecs_dolby_vision.xml` to vendor so it is loaded (infiniti `b037b15`) | Planned |
| eSIM switcher: use the subsys_radio compat interface like the common tree (infiniti `8853588`) | Planned |
| Brighter doze level (infiniti `3dc4e0f`) | Planned |
| `sdm_display_resolution_extn.xml` in vendor for the OSS HWC (infiniti `fdacbba`) | Planned |
| Allow Wi-Fi scans in ULL mode for Android Auto and Nearby Share (infiniti `ccd6738`) | Planned |
| Aperture logical zoom presets (infiniti `8169b82`) | Planned |
| High touch polling rate: the common tree uses REPORT_RATE_NODE but macan keeps the default value 1; find the 15R value (infiniti uses 14 for 320 Hz, `0f1a45e`) | Planned |
| Drop `DISABLE_DEPS` from `camx.provider-impl.so` and `offlinecamera-service-impl.so` with proper fixups, like infiniti | Planned |
| Update the blob source header (still says CPH2767 16.0.10.500) and the build fingerprint (CPH2767IN, older OOS 16) to the CPH2769 16.0.10.600 firmware actually used | Planned |
| Offline camera HAL manifest version (infiniti `5ce28e5`) | Planned |
| NFC overlay (infiniti `a802f0b`): compare with stock | Planned |
| Recovery: QTI minui backend and xxhdpi density (infiniti `3971f92`, `3aafdb0`) | Low priority |
| Status bar, cutout and rounded corners from stock (infiniti `fa45b88`, `122174c`, `49f3fce`, `d929c5c`) | Low priority |
| `power_profile.xml` lists CPU frequencies above what the 15R reaches | Low priority |
| VoLTE / VoWiFi (IMS) registration | To test |
| `mixer_paths.xml` location for the OSS audio HAL (infiniti `ef765e1`) and `dcp.img` firmware (infiniti `815aa3b`) | To check |
| zram: try lz4 instead of the kernel default lzo-rle (would be a sm8850-common change) | Low priority |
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

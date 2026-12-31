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
| `macan: Don't auto-upgrade hotspot to bridged` | Match stock. Only applies when restoring a hotspot backup. |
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
| `macan: Allow vibrator HAL to read calibration` | The stock vibrator HAL reads the F0 calibration from `oplusreserve1`. Fixes the SELinux denial. |
| `macan: Enable WV provisioning 4.0` | From LuK1337. Widevine provisioning 4.0 on non-CN variants, like infiniti. |
| `macan: Set regional key attestation properties` | From chandu078. Model and product name for key attestation per region (EU, IN, ROW). |
| `macan: Relocate media_codecs_dolby_vision.xml to vendor` | From Jis G Jacob. The file is only loaded from vendor. |
| `macan: Enable wlan scan request in ULL mode` | From Yue Sun. Wi-Fi scans in ultra low latency mode, for Android Auto and Nearby Share. |
| `macan: Enable subsystem restart` | `persist.vendor.ssr.restart_level=ALL_ENABLE`: a DSP crash restarts the subsystem instead of rebooting the phone. |
| `macan: Switch to CPH2769 16.0.10.600 as base` | Model, fingerprint and blob headers from the EU firmware actually used, instead of CPH2767IN. |
| `macan: Update from COS 17.0.1.200` | Blobs, firmware and fingerprint from CPH2769 17.0.1.200 (Android 17). Matches the audio stack sm8850-common uses and fixes the ADSP crash with "Hey Google" (green screen and reboot, or no speaker sound). |
| `macan: Add dcp partition image` | From LuK1337. The `dcp` firmware was missing from the list. |
| `macan: Drop own sensing hub API` | The `libsensinghubapi.so` in CPH2769 17.0.1.200 is identical to the sm8850-common one, so the `-macan` copy is gone. |
| `macan: Set the panel color effect for each color mode` | From chandu078. Stock SurfaceFlinger sends a panel loading effect (seed) with each color mode: 101 Pro, 102 Natural, 100 (off) Saturated. The AA607 panel has the same commands as infiniti's AA601. |
| `macan: Update NFA_PROPRIETARY_CFG from AndroidOne example config` | From LuK1337. The stock value has 9 bytes and the AIDL v2 NXP HAL drops it unless it has 10, which broke reading bank cards (MIFARE + ISO-DEP). |
| `macan: Enable pedometer_minute sensors.oplus plugin` | From LuK1337. The step counter undercounted while walking. macan has the `pedometer_minute` sensor. |
| `macan: Use compat subsys_radio in eSimSwitcher` | From chandu078. Matches the `ISubsysRadio` interface from the common blobs. |
| `macan: overlay: Drop extra video frame rates` | The overlay forced 120 fps on the back cameras (AE ranges top out at 60, 120 is only reachable in a constrained high speed session) and 60 fps on the front one (tops out at 30). |
| `macan: Enable camera dependencies` | From chandu078. Drop the last `DISABLE_DEPS` and move the offline camera service to `offlinecamera-V3`: with V2 it mixes two `camera.device` versions with `camx.device-impl`. |
| `macan: Fix offline camera HAL manifest version` | From chandu078. Advertise v3 to match the service. |
| `macan: Match CPU speeds in power profile` | Stock lists OnePlus 15 frequencies. Use the real SM8845 tables (24 and 25 with boost) and interpolate the stock current curve. |
| `macan: Set high touch polling rate value` | The common default (1) does nothing on the S3910 HBP stack: 120 Hz with the setting on or off. Use 14 (320 Hz), found by LuK1337 for infiniti. |
| `macan: Install mixer paths where MCS looks for them` | The Oplus PAL uses `/odm/etc/mixer_paths.xml`, but libmcs only looks in `/vendor/etc/audio/sku_alor` and failed to init its audio route. |
| `macan: Enable spatial audio` | From Jis G Jacob. OnePlus spatializer effect, tuning files and the `spatializer` mix port from stock, routed to the speaker, wired, USB, A2DP and LE Audio. |
| `macan: Spatialize all channels of multichannel content` | From Jis G Jacob and LuK1337. Binary patch so the effect processes every channel of multichannel content, not only stereo. |
| `macan: Map SDR to HDR brightness` | `sdrHdrRatioMap` from the stock display config (8x at 2 nits down to 1.5x at 500 nits). Ultra HDR photos and HDR video get brightness headroom. |
| `macan: Add Aperture zoom presets` | Logical back camera with the stock 0.6x, 1x and 2x steps instead of the physical lenses as aux cameras, which showed two 1x buttons and reopened the camera on every switch. |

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
| [512479](https://review.lineageos.org/c/LineageOS/android_packages_apps_Aperture/+/512479), [512054](https://review.lineageos.org/c/LineageOS/android_packages_apps_Aperture/+/512054), [512330](https://review.lineageos.org/c/LineageOS/android_packages_apps_Aperture/+/512330) | Aperture | Slow motion video. macan advertises 4K 120 fps and FHD/720p 240 fps in constrained high speed sessions. Testing. |
| [522653](https://review.lineageos.org/c/LineageOS/android_hardware_oplus/+/522653) | hardware/oplus | FusionLight waits for the sensor feature HAL. `ISensorFeature` is a lazy HAL that exits without clients, and FusionLight looked it up with `checkService`, so it often ran with unit calibration and auto brightness looped in dim light. |
| [524198](https://review.lineageos.org/c/LineageOS/android_hardware_oplus/+/524198) | hardware/oplus | eSIM switcher: on devices without an SN220, set the SIM type of the eSIM slot like stock instead of power cycling the UIM. Turning the eSIM off and on used to leave the slot absent until reboot. |


## Repos

What the build actually uses comes from [`macan.xml`](macan.xml) and
[`scripts/picks.sh`](scripts/picks.sh):

| Repo | Used | Notes |
|---|---|---|
| [cfernande1408/android_device_oneplus_macan](https://github.com/cfernande1408/android_device_oneplus_macan) (`lineage-24.0-oss`) | Yes | Device tree. |
| LineageOS sm8850-common, hardware/oplus, kernel, devicetrees and modules (`lineage-24.0`) | Yes | Plus the Gerrit picks listed above. |
| TheMuppets sm8850-common vendor | Yes | Common blobs. |
| [cfernande1408/proprietary_vendor_oneplus_macan](https://github.com/cfernande1408/proprietary_vendor_oneplus_macan) | No | Dropped from the manifest in October; macan blobs are extracted from the stock OTA. Outdated. |
| [cfernande1408/android_kernel_oneplus_sm8850-devicetrees](https://github.com/cfernande1408/android_kernel_oneplus_sm8850-devicetrees) (`lineage-24.0-macan`) | No | Where the ramoops and smem-mailbox fixes were first tested. smem-mailbox now comes from Gerrit 518815; ramoops was dropped. |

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

Get the full ColorOS OTA zip for CPH2769, version 17.0.1.200 (EX01), and
extract only the `macan` blobs (the common ones come from TheMuppets):

```bash
sudo apt install erofs-utils
cd device/oneplus/macan
./extract-files.py /path/to/CPH2769_17.0.1.200_EX01.zip --only-target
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

### Optional Wild 6.12.81 kernel

The pinned Wild KSUN/SUSFS port build and standalone package are documented in
[`wild-kernel/PORTING.md`](wild-kernel/PORTING.md). The AnyKernel ZIP is
available from the [Wild 6.12.81 release](https://github.com/ashwini215/local_manifests_macan/releases/tag/wild-op15r-6.12.81-r3).
This is a separate kernel build, not the kernel selected by the normal
`m bacon` flow, and it has not been boot-tested on the device.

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

- The zip flashes the EU firmware (17.0.1.200, Android 17), so ROM and
  firmware always match. Going back to a build with the Android 16
  firmware may not be possible. The Ace 6T is not supported.
- Updating between builds signed with the same keys needs no data wipe:
  sideload the ROM, reboot to recovery, sideload GApps again, reboot.

## Known issues

- Auto brightness can go up and down in a loop in dim light when USB is
  not connected. FusionLight often ran without the factory calibration,
  so it subtracted more screen leakage than there is as brightness
  rises. Fixed by Gerrit 522653 (in this build): calibration now loads
  at boot and after a sensors HAL restart. Confirming in dim light.
- Mobile data can drop for a few seconds when switching between 5G SA and
  LTE.

## TODO

| Item | Status |
|---|---|
| Checked on the 20261217 build: color mode seed (Natural 102, Pro 101, Saturated 100), touch rate 355 Hz with the setting on, MCS mixer paths load, NFC config, step sensor, offline camera service v3, no ADSP crash | Done |
| Checked on the 20261223 build: all three rear lenses (0.6x, 1x, 2x) and the front camera in photo and video in Aperture, 1080p 24 fps and 4K 60 fps, lens switching while recording, fingerprint enroll and unlock with the screen off and with AOD | Done |
| Pay with a bank card over NFC | To test |
| FusionLight: calibration loads at boot and after a sensors HAL restart. Gerrit [522653](https://review.lineageos.org/c/LineageOS/android_hardware_oplus/+/522653) got Verified -1 because it didn't reproduce on the 15T; replied with logs showing the race with the lazy `ISensorFeature` HAL (reproducible by restarting the sensors HAL) | Waiting for review |
| Checked on the 20261218 build: spatial audio shows up in Settings and the effect loads, Aperture shows 0.6x/1x/2x on the logical camera, Ultra HDR photos get a 4.9 HDR/SDR ratio | Done |
| Listen to spatial audio with headphones and to 5.1 video on the speaker | To test |
| Checked on the 20261223 build: turning the eSIM off and on in the switcher brings it back without a reboot (5/5 with a physical SIM, 4/4 without one, also after hot swapping the physical SIM). Follow up on Gerrit [524198](https://review.lineageos.org/c/LineageOS/android_hardware_oplus/+/524198) | Done |
| Test GCam 2x zoom and face detection focus | To test |
| Test the Aperture slow motion chain on macan (Gerrit [512479](https://review.lineageos.org/c/LineageOS/android_packages_apps_Aperture/+/512479), [512054](https://review.lineageos.org/c/LineageOS/android_packages_apps_Aperture/+/512054), [512330](https://review.lineageos.org/c/LineageOS/android_packages_apps_Aperture/+/512330)): 4K 120 fps and FHD/720p 240 fps, plus regular photo, video and lens switching, then report on Gerrit | To test |
| eSIM: check whether the eUICC supports multiple enabled profiles before declaring `android.hardware.telephony.euicc.mep` | To check |
| Audio: the MCS warnings are harmless. Stock has no `mcs_defs_alor_mtp_wcd9378.xml` either, and `native_audio_mode="false"` comes from the stock ODM `resourcemanager.xml` | Done |
| Audio: USB bit-perfect output. With the AIDL audio HAL the mix ports come from `audio_module_config_primary.xml`, not from the audio policy, and it already declares `bit_perfect_playback` (`BIT_PERFECT`) routed to `usb_device_out` and `usb_headset`, like stock. Test with a USB DAC | To test |
| Audio: aptX Adaptive and LHDCv5. Stock enables them through vendor props: `persist.vendor.qcom.bluetooth.a2dp_offload_cap` with `aptxadaptiver2`, `aptxadaptiver2_1_support`, `a2dp_offload_codec_extensibility`, `lossless_aptx_adaptive_le.enabled` and `persist.vendor.bluetooth.3rd.lhdcv5.support`. The AOSP stack only reads `persist.bluetooth.a2dp_offload.cap`, so aptX Adaptive has to come through codec extensibility. Check which props the build sets and test with aptX Adaptive headphones | To check |
| Audio: the TFA98xx amps always use container profile 0; check whether stock switches profiles per use case (calls, ringtone) in `mixer_paths.xml` | To check |
| Audio: `ACDB: No calibration found` for some subgraphs on playback | To check |
| Display: brightness thermal throttling from the stock limits, port of chandu078's Gerrit [514408](https://review.lineageos.org/c/LineageOS/android_device_oneplus_infiniti/+/514408). The skin thresholds of the thermal HAL (light 48C, severe 50C) fall in stock gears 11 and 12, which cap the brightness at 250 and 100 nits | Next build |
| Display: 144 and 165 Hz modes are exposed and the peak refresh rate selector offers them | Done |
| Camera: `ro.camerax.extensions.enabled=true` with no extensions provider shipped (sm8850-common) | Low priority |
| Camera: RAW, 10-bit output, constrained high speed, logical multi-camera and video stabilization modes 0/1/2 are advertised. OIS is not advertised, it's handled through vendor tags | Done |
| Battery: check cycle count and battery health show up (the driver exposes `cycle_count`, `charge_full`, `charge_full_design`) and measure overnight idle drain and wakeups | To check |
| Modem: capture `logcat -b radio` when data drops between 5G SA and LTE | To check |
| Modem: IMS registers, VoLTE works on LTE and 5G SA and VoWiFi on Wi-Fi. VoNR not checked yet | To check |
| GPS: dual frequency (L5/E5a), a single XTRA daemon, Galileo used in the fix, time to first fix 34 s cold and 2-3 s warm | Done |
| Gerrit: propose `persist.vendor.ssr.restart_level=ALL_ENABLE` for sm8850-common (ask LuK1337 first) | Planned |
| XDA: send the ColorOS 17 test build to the user whose Maps navigation crashes (same ADSP crash) | Planned |
| LHDCv5: AOSP encoder and the QTI Bluetooth HAL path are there, needs a test with LHDC headphones | To test |
| Check whether the camera blobs need the `libtinyxml2-v36` fixups on macan (the camera worked without them) | To check |
| `CameraHWConfiguration`: test with face detection (`fdSupport`) enabled | Low priority |
| Brighter doze level (infiniti `3dc4e0f`) | Done |
| `sdm_display_resolution_extn.xml` in vendor for the OSS HWC (infiniti `fdacbba`), adds the 1080x2378 scaling resolution | Next build |
| Aperture logical zoom presets (infiniti `8169b82`) | Done |
| NFC overlay (infiniti `a802f0b`): secure NFC and antenna location, same values as the stock `NfcResCommon_Sys` overlay | Next build |
| Display cutout from `ro.oplus.display.screenhole.positon` and status bar sized to the camera hole (infiniti `fa45b88`, `122174c`) | Next build |
| Rounded corners: the stock radius is 135 px, same as the tree. Content padding and corner masks (infiniti `48fa423`, `49f3fce`) only if the quick settings header gets clipped or the corners look jagged | To check |
| Recovery: QTI minui backend and xxhdpi density (infiniti `3971f92`, `3aafdb0`) | Next build |
| Plus Key: short press opens the assistant, long press cycles the ringer mode, configurable in Settings > System > Buttons (sm8850-common) | Done |
| Battery saver: CPU limits don't change (checked); check GPU and cpusets | Low priority |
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
- The XDA testers of the ColorOS 17 test build
- alonl (XDA) for tracking down the missing camera OEM layer
- [LineageOS](https://lineageos.org)
- [TheMuppets](https://github.com/TheMuppets) for the common vendor blobs
- OnePlus for the [kernel sources](https://github.com/OnePlusOSS)

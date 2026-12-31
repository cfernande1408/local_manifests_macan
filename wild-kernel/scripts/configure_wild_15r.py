#!/usr/bin/env python3
"""Set WildKernels OP15r feature options on the Lineage 6.12.81 GKI config."""

from pathlib import Path
import subprocess

from paths import ROOT

KERNEL = ROOT / "kernel/platform/kernel-6.12/common"
DEFCONFIG = KERNEL / "arch/arm64/configs/gki_defconfig"
CONFIG = KERNEL / "scripts/config"
SECURITY_KCONFIG = KERNEL / "security/Kconfig"

lines = SECURITY_KCONFIG.read_text().splitlines(keepends=True)
inside_lsm = False
in_help = False
for i, line in enumerate(lines):
    stripped = line.strip()
    if stripped == "config LSM":
        inside_lsm = True
        in_help = False
        continue
    if inside_lsm and stripped == "help":
        in_help = True
    if inside_lsm and not in_help and stripped.startswith("default ") and "baseband_guard" not in line:
        lines[i] = line.replace("selinux", "selinux,baseband_guard", 1)
    if inside_lsm and stripped.startswith("config "):
        inside_lsm = False
        in_help = False
SECURITY_KCONFIG.write_text("".join(lines))

ENABLE = [
    "KSU", "KSU_SUSFS", "KSU_SUSFS_HAS_MAGIC_MOUNT", "KSU_SUSFS_SUS_PATH",
    "KSU_SUSFS_SUS_MOUNT", "KSU_SUSFS_AUTO_ADD_SUS_KSU_DEFAULT_MOUNT",
    "KSU_SUSFS_AUTO_ADD_SUS_BIND_MOUNT", "KSU_SUSFS_SUS_KSTAT",
    "KSU_SUSFS_TRY_UMOUNT", "KSU_SUSFS_AUTO_ADD_TRY_UMOUNT_FOR_BIND_MOUNT",
    "KSU_SUSFS_SPOOF_UNAME", "KSU_SUSFS_ENABLE_LOG",
    "KSU_SUSFS_HIDE_KSU_SUSFS_SYMBOLS", "KSU_SUSFS_SPOOF_CMDLINE_OR_BOOTCONFIG",
    "KSU_SUSFS_OPEN_REDIRECT", "KSU_SUSFS_SUS_MAP", "KSU_SUSFS_PRIORITY_UID_FILTER",
    "BBG", "USBADB_GATE", "NTSYNC", "TCP_CONG_ADVANCED", "TCP_CONG_BBR",
    "NET_SCH_FQ", "NET_SCH_FQ_CODEL", "NET_SCH_CAKE", "NET_SCH_PIE", "NET_SCH_FQ_PIE",
    "IP_NF_TARGET_TTL", "IP6_NF_TARGET_HL", "IP6_NF_MATCH_HL", "IP_SET",
    "IP_SET_BITMAP_IP", "IP_SET_BITMAP_IPMAC", "IP_SET_BITMAP_PORT", "IP_SET_HASH_IP",
    "IP_SET_HASH_IPMARK", "IP_SET_HASH_IPPORT", "IP_SET_HASH_IPPORTIP",
    "IP_SET_HASH_IPPORTNET", "IP_SET_HASH_IPMAC", "IP_SET_HASH_MAC",
    "IP_SET_HASH_NETPORTNET", "IP_SET_HASH_NET", "IP_SET_HASH_NETNET",
    "IP_SET_HASH_NETPORT", "IP_SET_HASH_NETIFACE", "IP_SET_LIST_SET",
    "NETFILTER_XT_MATCH_ADDRTYPE", "NETFILTER_XT_SET", "IP6_NF_NAT",
    "IP6_NF_TARGET_MASQUERADE", "SYSVIPC", "DEVTMPFS", "PID_NS", "POSIX_MQUEUE",
    "IP_NF_TARGET_REJECT", "IP6_NF_TARGET_REJECT", "NETFILTER_XT_TARGET_LOG",
    "NETFILTER_XT_MATCH_RECENT", "USER_NS", "MACVLAN", "MQ_IOSCHED_ADIOS",
    "MQ_IOSCHED_DEFAULT_ADIOS", "TMPFS_XATTR", "TMPFS_POSIX_ACL", "CC_OPTIMIZE_FOR_PERFORMANCE",
    "OPTIMIZE_INLINING", "TRACEPOINTS", "RUST", "LTO_CLANG", "LTO_CLANG_NONE",
]

DISABLE = [
    "KSU_KPROBES_HOOK", "KSU_SUSFS_SUS_OVERLAYFS", "KSU_SUSFS_SUS_SU",
    "CC_OPTIMIZE_FOR_PERFORMANCE_O3", "LOCALVERSION_AUTO",
]

for symbol in ENABLE:
    subprocess.run([str(CONFIG), "--file", str(DEFCONFIG), "-e", symbol], check=True)
for symbol in DISABLE:
    subprocess.run([str(CONFIG), "--file", str(DEFCONFIG), "-d", symbol], check=True)

subprocess.run([
    str(CONFIG), "--file", str(DEFCONFIG), "--set-str", "USBADB_GATE_UDC_STATE",
    "/sys/class/udc/a600000.dwc3/state",
], check=True)
subprocess.run([str(CONFIG), "--file", str(DEFCONFIG), "--set-val", "IP_SET_MAX", "65534"], check=True)
subprocess.run([
    str(CONFIG), "--file", str(DEFCONFIG), "--set-str", "DEBLOAT_VENDOR_MODULES",
    "kernelsu,oplus_security_guard,oplus_qr_scan,oplus_score,oplus_vip_task,oplus_dns_cache,oplus_network_linkpower_module,oplus_data_module,oplus_secure_harden,oplus_security_keventupload,oplus_secure_guard_new,oplus_secure_guard,coresight_tpda,coresight_tgu,coresight_trace_noc,coresight_cti,coresight_qmi,coresight_dummy,coresight_remote_etm,coresight_tpdm,coresight_uetm,coresight_stm,coresight_tmc_sec,f_fs_ipc_log,qti_battery_debug,rdbg,stm_heartbeat,stm_p_ost,stm_core,stm_ftrace,stm_console,spmi_pmic_arb_debug",
], check=True)

# Wild's Droidspaces setup preserves the stock anonymous-device numbering for
# filesystems already enabled by the device config.
if "POSIX_MQUEUE" in ENABLE:
    mqueue = KERNEL / "ipc/mqueue.c"
    text = mqueue.read_text()
    wild_flags = ".fs_flags\t\t= FS_USERNS_MOUNT | FS_ANON_DEV_HIGH,"
    if wild_flags in text:
        text = text.replace(wild_flags, ".fs_flags\t\t= FS_USERNS_MOUNT,", 1)
        mqueue.write_text(text)
    elif ".fs_flags\t\t= FS_USERNS_MOUNT," not in text:
        raise SystemExit("Could not preserve stock mqueue anonymous-device numbering.")

if "DEVTMPFS" in ENABLE:
    devtmpfs = KERNEL / "drivers/base/devtmpfs.c"
    text = devtmpfs.read_text()
    wild_flags = "\t.fs_flags = FS_ANON_DEV_HIGH,\n"
    if wild_flags in text:
        text = text.replace(wild_flags, "", 1)
        devtmpfs.write_text(text)
    elif "FS_ANON_DEV_HIGH" in text:
        raise SystemExit("Could not preserve stock devtmpfs anonymous-device numbering.")

print(f"Configured {DEFCONFIG}")

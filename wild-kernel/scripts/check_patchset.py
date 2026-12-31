#!/usr/bin/env python3
"""Dry-run the 15R WildKernels feature patches against the common kernel."""

from pathlib import Path
import subprocess

from paths import ROOT

KERNEL = ROOT / "kernel/platform/kernel-6.12/common"
PATCHES = ROOT / "sources/kernel_patches"

FILES = [
    "oneplus/module_overlay/0001-module-Add-module-intercept-and-overlay-mechanism-android16-6.12.patch",
    "oneplus/0001-misc-oplus-sdp-900ma.patch",
    "common/unicode_bypass_fix_6.1-.patch",
    "common/adios/adios_ioscheduler_6.12.patch",
    "common/ntsync/ntsync_compat_android16-6.12.patch",
    "common/ntsync/ntsync_base.patch",
    "common/optimized_mem_operations.patch",
    "common/file_struct_8bytes_align.patch",
    "common/reduce_cache_pressure.patch",
    "common/mem_opt_prefetch.patch",
    "common/optimise_memcmp.patch",
    "common/minimise_wakeup_time.patch",
    "common/int_sqrt.patch",
    "common/reduce_gc_thread_sleep_time.patch",
    "common/add_timeout_wakelocks_globally.patch",
    "common/f2fs_reduce_congestion.patch",
    "common/reduce_freeze_timeout.patch",
    "common/clear_page_16bytes_align.patch",
    "common/add_limitation_scaling_min_freq.patch",
    "common/re_write_limitation_scaling_min_freq.patch",
    "common/adjust_cpu_scan_order.patch",
    "common/avoid_extra_s2idle_wake_attempts.patch",
    "common/disable_cache_hot_buddy.patch",
    "common/f2fs_enlarge_min_fsync_blocks.patch",
    "common/increase_ext4_default_commit_age.patch",
    "common/increase_sk_mem_packets.patch",
    "common/reduce_pci_pme_wakeups.patch",
    "common/silence_irq_cpu_logspam.patch",
    "common/silence_system_logspam.patch",
    "common/use_unlikely_wrap_cpufreq.patch",
    "common/schedutil_6.12.patch",
    "common/schedutil_6.12_f1b2fa48.patch",
    "common/fair_6.12.patch",
    "common/fair_6.12_d40d3f77.patch",
    "common/cpufreq_force_schedutil_6.12.patch",
    "common/rcu_unbound_6.12.patch",
    "common/kernfs_stackbuf_6.12.patch",
    "common/droidspaces/fix_sysvipc_kabi_a16-6.12.patch",
    "common/droidspaces/fix_anon_dev_order_6.12.patch",
    "common/droidspaces/0001-Return-ghost-task-if-task-is-null-and-is-requested-b.patch",
    "common/vendor_modules/0001-Support-conditional-vendor-modules-blacklisting-6.1-and-above.patch",
    "common/fake_config.patch",
]

for name in FILES:
    patch = PATCHES / name
    result = subprocess.run(
        ["patch", "--dry-run", "--batch", "-p1"],
        cwd=KERNEL,
        input=patch.read_bytes(),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    print(f"{'OK  ' if result.returncode == 0 else 'FAIL'} {name}")
    if result.returncode:
        print(result.stdout.decode(errors="replace").rstrip())

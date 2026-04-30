from __future__ import annotations

import os
import platform
import subprocess
import time
from pathlib import Path
from typing import Any

try:
    import psutil
except Exception:  # pragma: no cover
    psutil = None  # type: ignore


def _disk_usage() -> dict[str, Any]:
    if psutil is None:
        st = os.statvfs("/")
        total = st.f_blocks * st.f_frsize
        free = st.f_bavail * st.f_frsize
        used = total - free
        return {"/": {"total": total, "used": used, "free": free, "percent": round((used / total) * 100, 2) if total else 0}}
    disks: dict[str, Any] = {}
    seen: set[str] = set()
    for part in psutil.disk_partitions(all=False):
        mount = part.mountpoint
        if mount in seen or not Path(mount).exists():
            continue
        seen.add(mount)
        try:
            usage = psutil.disk_usage(mount)
        except Exception:
            continue
        disks[mount] = usage._asdict()
    if not disks:
        usage = psutil.disk_usage("/")
        disks["/"] = usage._asdict()
    return disks


def _run(cmd: list[str], timeout: float = 2.0) -> str:
    try:
        completed = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, timeout=timeout, check=False)
    except Exception:
        return ""
    return (completed.stdout or "").strip()


def _memory_usage() -> dict[str, Any]:
    if psutil is not None:
        try:
            vm = psutil.virtual_memory()._asdict()
            if "percent" in vm:
                return vm
        except Exception:
            pass

    total = 0
    available = 0
    if hasattr(os, "sysconf"):
        try:
            page_size = int(os.sysconf("SC_PAGE_SIZE"))
            phys_pages = int(os.sysconf("SC_PHYS_PAGES"))
            avail_pages = int(os.sysconf("SC_AVPHYS_PAGES"))
            total = page_size * phys_pages
            available = page_size * avail_pages
        except Exception:
            total = available = 0

    if total <= 0:
        out = _run(["sysctl", "-n", "hw.memsize"])
        try:
            total = int(out)
        except Exception:
            total = 0

    if total > 0 and available <= 0:
        vm_stat = _run(["vm_stat"])
        try:
            import re
            page_size_match = re.search(r"page size of (\d+) bytes", vm_stat)
            page_size = int(page_size_match.group(1)) if page_size_match else 4096
            free_match = re.search(r"Pages free:\s+(\d+)\.", vm_stat)
            speculative_match = re.search(r"Pages speculative:\s+(\d+)\.", vm_stat)
            free_pages = int(free_match.group(1)) if free_match else 0
            speculative_pages = int(speculative_match.group(1)) if speculative_match else 0
            available = (free_pages + speculative_pages) * page_size
        except Exception:
            available = 0

    used = max(0, total - available) if total else 0
    percent = round((used / total) * 100, 2) if total else 0
    return {"total": total, "available": available, "used": used, "percent": percent}


def collect_system_metrics() -> dict[str, Any]:
    boot_time = psutil.boot_time() if psutil else time.time()
    if psutil:
        net = psutil.net_io_counters()._asdict() if psutil.net_io_counters() else {}
        vm = _memory_usage()
        cpu_freq = psutil.cpu_freq()._asdict() if psutil.cpu_freq() else None
        try:
            temps = psutil.sensors_temperatures() or {}
        except Exception:
            temps = {}
        try:
            fans = psutil.sensors_fans() or {}
        except Exception:
            fans = {}
        load = os.getloadavg() if hasattr(os, "getloadavg") else None
        cpu = {"percent": psutil.cpu_percent(interval=0.0), "count": psutil.cpu_count(), "load_average": load, "frequency": cpu_freq}
    else:
        net, vm, temps, fans = {}, _memory_usage(), {}, {}
        cpu = {"percent": 0, "count": os.cpu_count(), "load_average": os.getloadavg() if hasattr(os, "getloadavg") else None, "frequency": None}
    return {
        "hostname": platform.node(),
        "platform": platform.platform(),
        "uptime_seconds": max(0, int(time.time() - boot_time)),
        "cpu": cpu,
        "memory": vm,
        "disk": _disk_usage(),
        "network": net,
        "temperature": temps or {"available": False, "message": "Temperature sensors unavailable on this host or require extra tooling."},
        "fan": fans or {"available": False, "message": "Fan sensors unavailable on this host or require extra tooling."},
    }

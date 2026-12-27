"""
Hat Windows selbst den Lauf beendet? Nachgesehen wird im Ereignisprotokoll „System“, nur lesend und ohne Adminrechte.

Nach jedem Start, dem kein ordentliches Herunterfahren vorausging, schreibt Windows das Ereignis 41 (Kernel-Power). Steht darin ein Code,
war es ein Bluescreen, bei Code 0 ging der PC einfach aus. Lässt sich nichts lesen, kommt keine Antwort.
"""
from __future__ import annotations

import datetime
import re
import subprocess
import sys

import guard

QUERY = "*[System[(EventID=41) and Provider[@Name='Microsoft-Windows-Kernel-Power'] and TimeCreated[@SystemTime>='{}']]]"
# Namen aus der Liste von Microsoft (Bug Check Code Reference), nur die häufigsten
NAMES = {0x0A: "IRQL_NOT_LESS_OR_EQUAL", 0x1A: "MEMORY_MANAGEMENT", 0x1E: "KMODE_EXCEPTION_NOT_HANDLED", 0x3B: "SYSTEM_SERVICE_EXCEPTION", 0x50: "PAGE_FAULT_IN_NONPAGED_AREA",
         0x7E: "SYSTEM_THREAD_EXCEPTION_NOT_HANDLED", 0x9F: "DRIVER_POWER_STATE_FAILURE", 0xD1: "DRIVER_IRQL_NOT_LESS_OR_EQUAL", 0xEF: "CRITICAL_PROCESS_DIED", 0x116: "VIDEO_TDR_FAILURE",
         0x124: "WHEA_UNCORRECTABLE_ERROR", 0x133: "DPC_WATCHDOG_VIOLATION", 0x139: "KERNEL_SECURITY_CHECK_FAILURE"}


def events(since: float) -> str:
    """Ereignisse als XML, älteste zuerst. Leer, wenn es nicht geht."""
    if sys.platform != "win32":
        return ""
    at = datetime.datetime.fromtimestamp(since, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    try:
        got = subprocess.run([guard.system("wevtutil.exe"), "qe", "System", "/q:" + QUERY.format(at), "/c:5", "/f:xml"], capture_output=True, timeout=8,
                             creationflags=subprocess.CREATE_NO_WINDOW)
        return got.stdout.decode("utf-8", "replace") if got.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError, ValueError):
        return ""


def read(xml: str) -> str:
    """Ein Satz zum ersten Ereignis, leer ohne eines."""
    for part in re.findall(r"<Event\b.*?</Event>", xml, re.S):
        code = re.search(r"Name=['\"]BugcheckCode['\"]>(\d+)<", part)
        at = re.search(r"SystemTime=['\"](\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)", part)
        if not code or not at:
            continue
        when = datetime.datetime.fromisoformat(at.group(1)).replace(tzinfo=datetime.timezone.utc).astimezone().strftime("%d.%m.%Y um %H:%M")
        n = int(code.group(1))
        if n:
            return f"Windows ist seit dem Start dieses Laufs mit einem Bluescreen abgestürzt: Code 0x{n:X}" + (f" ({NAMES[n]})" if n in NAMES else "") + f", Neustart am {when}"
        return f"Der PC ging seit dem Start dieses Laufs ohne Herunterfahren aus, z. B. Stromausfall oder Reset-Knopf. Neustart am {when}, einen Bluescreen hat Windows nicht vermerkt"
    return ""


def since(at: float) -> str:
    return read(events(at))

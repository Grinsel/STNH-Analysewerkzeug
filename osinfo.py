"""
Betriebssystem für den Bericht, z. B. „Windows 11 25H2“ oder „Linux: Fedora Linux 42, KDE, Stellaris via Proton“.

Gelesen werden nur Name und Version. Keine Rechnernamen, Seriennummern oder Benutzernamen.
"""
from __future__ import annotations

import os
import platform
import sys
from pathlib import Path

CHOICES = ("Windows 11 25H2", "Windows 11 24H2", "Windows 11 23H2", "Windows 10 22H2", "Linux, Stellaris native",
           "Linux, Stellaris via Proton")


def windows_name(build: int, version: str) -> str:
    """Die Registry nennt auch Windows 11 noch „Windows 10“, darum zählt die Build-Nummer."""
    return f"Windows {11 if build >= 22000 else 10} {version}".strip()


def linux_name(release: dict, desktop: str, stellaris: str) -> str:
    parts = [release.get("PRETTY_NAME") or " ".join(x for x in (release.get("NAME"), release.get("VERSION_ID")) if x) or "unknown distribution",
             desktop.split(":")[-1], f"Stellaris {stellaris}" if stellaris else ""]
    return "Linux: " + ", ".join(p for p in parts if p)


def stellaris_runs(game_root: Path | None) -> str:
    """Unter Linux: Liegt im Spielordner die Windows-Fassung, läuft sie über Proton."""
    if not game_root:
        return ""
    if (game_root / "stellaris.exe").is_file():
        return "via Proton"
    return "native" if (game_root / "stellaris").is_file() else ""


def detect(game_root: Path | None = None) -> str:
    """Leer, wenn sich nichts sicher sagen lässt."""
    try:
        if sys.platform == "win32":
            import winreg
            version = ""
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion") as k:
                for name in ("DisplayVersion", "ReleaseId"):        # ReleaseId: Windows 10 vor 20H2
                    try:
                        version = version or str(winreg.QueryValueEx(k, name)[0])
                    except OSError:
                        pass
            return windows_name(sys.getwindowsversion().build, version)
        if sys.platform.startswith("linux"):
            try:
                release = platform.freedesktop_os_release()
            except OSError:
                release = {}
            return linux_name(release, os.environ.get("XDG_CURRENT_DESKTOP", ""), stellaris_runs(game_root))
        if sys.platform == "darwin":
            return f"macOS {platform.mac_ver()[0]}".strip()
    except (OSError, AttributeError, ValueError):
        pass
    return ""

"""Application launcher — open, close, and manage applications."""

from __future__ import annotations

import logging
import shutil
import subprocess

import psutil

logger = logging.getLogger(__name__)

# Mapping of common app names to Linux executables
APP_ALIASES: dict[str, list[str]] = {
    "chrome": ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser"],
    "browser": ["google-chrome", "firefox", "chromium"],
    "firefox": ["firefox"],
    "spotify": ["spotify"],
    "vlc": ["vlc"],
    "files": ["nautilus", "thunar", "dolphin", "nemo"],
    "file manager": ["nautilus", "thunar", "dolphin", "nemo"],
    "terminal": ["gnome-terminal", "xterm", "konsole", "xfce4-terminal"],
    "editor": ["gedit", "kate", "nano", "vim"],
    "text editor": ["gedit", "kate", "mousepad"],
    "code": ["code", "codium"],
    "vscode": ["code", "codium"],
    "calculator": ["gnome-calculator", "kcalc", "galculator"],
    "libreoffice": ["libreoffice"],
    "writer": ["libreoffice --writer"],
    "calc": ["libreoffice --calc"],
    "impress": ["libreoffice --impress"],
    "settings": ["gnome-control-center", "xfce4-settings-manager"],
    "screenshot": ["gnome-screenshot", "xfce4-screenshooter", "scrot"],
}


def find_executable(app_name: str) -> str | None:
    """Find the first available executable for an app name."""
    # Direct match
    if shutil.which(app_name):
        return app_name

    # Check aliases
    lower = app_name.lower()
    candidates = APP_ALIASES.get(lower, [])
    for candidate in candidates:
        # Handle commands with arguments (e.g., "libreoffice --writer")
        exe = candidate.split()[0]
        if shutil.which(exe):
            return candidate

    return None


def launch_app(app_name: str) -> str:
    """Launch an application by name."""
    executable = find_executable(app_name)
    if executable is None:
        return f"Could not find application: {app_name}"

    try:
        subprocess.Popen(
            executable.split(),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        logger.info("Launched: %s", executable)
        return f"Launched {app_name}."
    except Exception as e:
        logger.exception("Failed to launch %s", app_name)
        return f"Failed to launch {app_name}: {e}"


def close_app(app_name: str) -> str:
    """Close a running application by name."""
    lower = app_name.lower()
    killed = []

    for proc in psutil.process_iter(["name", "cmdline"]):
        try:
            proc_name = (proc.info["name"] or "").lower()
            cmdline = " ".join(proc.info["cmdline"] or []).lower()

            if lower in proc_name or lower in cmdline:
                proc.terminate()
                killed.append(proc_name)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    if killed:
        return f"Closed: {', '.join(set(killed))}"
    return f"No running process found for: {app_name}"


def list_running_apps() -> list[dict[str, str | int]]:
    """List currently running GUI-like applications."""
    apps = []
    seen = set()

    for proc in psutil.process_iter(["pid", "name", "status"]):
        try:
            name = proc.info["name"] or ""
            if name and name not in seen and proc.info["status"] == "running":
                seen.add(name)
                apps.append(
                    {
                        "pid": proc.info["pid"],
                        "name": name,
                        "status": proc.info["status"],
                    }
                )
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    return apps


def get_system_info() -> dict[str, str | float]:
    """Get basic system information."""
    import platform

    mem = psutil.virtual_memory()
    disk = psutil.disk_usage("/")

    return {
        "os": platform.system(),
        "os_version": platform.version(),
        "hostname": platform.node(),
        "cpu_count": psutil.cpu_count(),
        "cpu_percent": psutil.cpu_percent(interval=0.5),
        "memory_total_gb": round(mem.total / (1024**3), 2),
        "memory_used_percent": mem.percent,
        "disk_total_gb": round(disk.total / (1024**3), 2),
        "disk_used_percent": round(disk.used / disk.total * 100, 1),
    }

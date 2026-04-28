"""File operations — open, list, search, preview, and delete files."""

from __future__ import annotations

import logging
import mimetypes
import shutil
import subprocess
from pathlib import Path

logger = logging.getLogger(__name__)


def list_files(
    directory: str, pattern: str = "*", recursive: bool = False
) -> list[dict[str, str | int]]:
    """List files in a directory, optionally filtered by glob pattern."""
    path = Path(directory).expanduser()
    if not path.exists():
        return []

    glob_fn = path.rglob if recursive else path.glob
    results = []

    for entry in glob_fn(pattern):
        try:
            stat = entry.stat()
            results.append(
                {
                    "name": entry.name,
                    "path": str(entry),
                    "size": stat.st_size,
                    "is_dir": entry.is_dir(),
                    "type": mimetypes.guess_type(entry.name)[0] or "unknown",
                }
            )
        except (OSError, PermissionError):
            continue

    return sorted(results, key=lambda x: (not x["is_dir"], x["name"]))


def open_file(file_path: str) -> str:
    """Open a file with the default system application."""
    path = Path(file_path).expanduser()
    if not path.exists():
        return f"File not found: {file_path}"

    try:
        subprocess.Popen(
            ["xdg-open", str(path)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return f"Opened: {path.name}"
    except Exception as e:
        return f"Failed to open {path.name}: {e}"


def preview_file(file_path: str, max_lines: int = 50) -> str:
    """Preview the contents of a text file."""
    path = Path(file_path).expanduser()
    if not path.exists():
        return f"File not found: {file_path}"

    mime_type = mimetypes.guess_type(path.name)[0] or ""
    if not mime_type.startswith("text/") and mime_type not in (
        "application/json",
        "application/xml",
        "application/javascript",
    ):
        return f"Cannot preview binary file: {path.name} ({mime_type})"

    try:
        with open(path) as f:
            lines = f.readlines()[:max_lines]
        content = "".join(lines)
        if len(lines) == max_lines:
            content += f"\n... (showing first {max_lines} lines)"
        return content
    except Exception as e:
        return f"Error reading {path.name}: {e}"


def delete_file(file_path: str) -> str:
    """Delete a file or directory (moves to trash if possible)."""
    path = Path(file_path).expanduser()
    if not path.exists():
        return f"Not found: {file_path}"

    try:
        # Try to use trash-cli if available
        result = subprocess.run(
            ["trash-put", str(path)],
            capture_output=True,
            text=True,
        )
        if result.returncode == 0:
            return f"Moved to trash: {path.name}"
    except FileNotFoundError:
        pass

    # Fall back to permanent deletion
    try:
        if path.is_dir():
            shutil.rmtree(path)
        else:
            path.unlink()
        return f"Deleted: {path.name}"
    except Exception as e:
        return f"Failed to delete {path.name}: {e}"


def search_files(directory: str, query: str, recursive: bool = True) -> list[str]:
    """Search for files by name in a directory."""
    path = Path(directory).expanduser()
    if not path.exists():
        return []

    results = []
    glob_fn = path.rglob if recursive else path.glob

    for entry in glob_fn(f"*{query}*"):
        results.append(str(entry))
        if len(results) >= 50:
            break

    return results


def get_file_info(file_path: str) -> dict[str, str | int]:
    """Get detailed info about a file."""
    path = Path(file_path).expanduser()
    if not path.exists():
        return {"error": f"File not found: {file_path}"}

    stat = path.stat()
    return {
        "name": path.name,
        "path": str(path.absolute()),
        "size": stat.st_size,
        "size_human": _human_size(stat.st_size),
        "type": mimetypes.guess_type(path.name)[0] or "unknown",
        "is_dir": path.is_dir(),
        "permissions": oct(stat.st_mode)[-3:],
    }


def create_directory(dir_path: str) -> str:
    """Create a directory (including parents)."""
    path = Path(dir_path).expanduser()
    try:
        path.mkdir(parents=True, exist_ok=True)
        return f"Created directory: {path}"
    except Exception as e:
        return f"Failed to create directory: {e}"


def _human_size(size_bytes: int) -> str:
    """Convert bytes to human-readable size."""
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} PB"

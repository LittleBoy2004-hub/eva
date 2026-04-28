"""System control plugin — app launching, file ops, media control."""

from __future__ import annotations

import json
import logging
from typing import TYPE_CHECKING, Any

from eva.core.plugin import Plugin
from eva.system_control import app_launcher, file_ops, media

if TYPE_CHECKING:
    from eva.core.engine import EvaEngine

logger = logging.getLogger(__name__)


class SystemControlPlugin(Plugin):
    """Plugin for controlling the operating system."""

    name = "system_control"
    description = "Launch apps, manage files, control media playback"
    version = "0.1.0"

    def initialize(self) -> None:
        logger.info("System control plugin initialized")

    def get_commands(self) -> dict[str, Any]:
        return {
            "open ": self._open,
            "close ": self._close,
            "launch ": self._open,
            "list files": self._list_files,
            "search files ": self._search_files,
            "preview ": self._preview,
            "delete ": self._delete,
            "file info ": self._file_info,
            "mkdir ": self._mkdir,
            "play ": self._play,
            "pause": lambda _: media.media_control("pause"),
            "resume": lambda _: media.media_control("play"),
            "stop": lambda _: media.media_control("stop"),
            "next track": lambda _: media.media_control("next"),
            "previous track": lambda _: media.media_control("previous"),
            "volume ": self._volume,
            "mute": lambda _: media.mute_toggle(),
            "youtube ": self._youtube,
            "now playing": lambda _: media.get_now_playing(),
            "system info": lambda _: self._system_info(),
            "running apps": lambda _: self._running_apps(),
        }

    def _open(self, args: str) -> str:
        # Check if it's a file path or an app name
        from pathlib import Path

        if Path(args).expanduser().exists():
            return file_ops.open_file(args)
        return app_launcher.launch_app(args)

    def _close(self, args: str) -> str:
        return app_launcher.close_app(args)

    def _list_files(self, args: str) -> str:
        directory = args.strip() or "~"
        files = file_ops.list_files(directory)
        if not files:
            return f"No files found in {directory}"
        lines = [f"  {'DIR' if f['is_dir'] else '   '} {f['name']}" for f in files[:30]]
        return f"Files in {directory}:\n" + "\n".join(lines)

    def _search_files(self, args: str) -> str:
        results = file_ops.search_files("~", args)
        if not results:
            return f"No files matching '{args}'"
        return f"Found {len(results)} files:\n" + "\n".join(f"  {r}" for r in results[:20])

    def _preview(self, args: str) -> str:
        return file_ops.preview_file(args)

    def _delete(self, args: str) -> str:
        return file_ops.delete_file(args)

    def _file_info(self, args: str) -> str:
        info = file_ops.get_file_info(args)
        return json.dumps(info, indent=2)

    def _mkdir(self, args: str) -> str:
        return file_ops.create_directory(args)

    def _play(self, args: str) -> str:
        from pathlib import Path

        if Path(args).expanduser().exists():
            return media.play_media(args)
        return media.play_youtube(args)

    def _volume(self, args: str) -> str:
        try:
            level = int(args.strip())
            return media.set_volume(level)
        except ValueError:
            return "Usage: volume <0-100>"

    def _youtube(self, args: str) -> str:
        return media.play_youtube(args)

    def _system_info(self) -> str:
        info = app_launcher.get_system_info()
        lines = [f"  {k}: {v}" for k, v in info.items()]
        return "System Info:\n" + "\n".join(lines)

    def _running_apps(self) -> str:
        apps = app_launcher.list_running_apps()
        if not apps:
            return "No running applications found."
        lines = [f"  [{a['pid']}] {a['name']}" for a in apps[:20]]
        return f"Running apps ({len(apps)} total):\n" + "\n".join(lines)


def create_plugin(engine: EvaEngine) -> SystemControlPlugin:
    return SystemControlPlugin(engine)

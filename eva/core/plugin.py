"""Plugin system for extensible functionality."""

from __future__ import annotations

import importlib
import logging
from abc import ABC, abstractmethod
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from eva.core.engine import EvaEngine

logger = logging.getLogger(__name__)


class Plugin(ABC):
    """Base class for all EVA plugins."""

    name: str = "unnamed_plugin"
    description: str = "No description"
    version: str = "0.1.0"

    def __init__(self, engine: EvaEngine) -> None:
        self.engine = engine
        self.config = engine.config
        self.events = engine.events
        self.enabled = True

    @abstractmethod
    def initialize(self) -> None:
        """Initialize the plugin (register event handlers, etc.)."""

    def shutdown(self) -> None:
        """Clean up resources when the plugin is unloaded."""

    def get_commands(self) -> dict[str, Callable[..., Any]]:
        """Return a mapping of command names to handler functions."""
        return {}

    def __repr__(self) -> str:
        return f"<Plugin: {self.name} v{self.version}>"


# Type alias for command handlers
Callable = type(lambda: None).__class__.__bases__[0]  # noqa: N816 — unused, see below


class PluginManager:
    """Discovers, loads, and manages plugins."""

    def __init__(self, engine: EvaEngine) -> None:
        self.engine = engine
        self._plugins: dict[str, Plugin] = {}

    def register(self, plugin: Plugin) -> None:
        """Register a plugin instance."""
        self._plugins[plugin.name] = plugin
        logger.info("Registered plugin: %s", plugin)

    def load_builtin_plugins(self) -> None:
        """Load all built-in EVA modules as plugins."""
        builtin_modules = [
            "eva.voice.plugin",
            "eva.system_control.plugin",
            "eva.web.plugin",
            "eva.ai_brain.plugin",
            "eva.productivity.plugin",
        ]
        for module_path in builtin_modules:
            try:
                module = importlib.import_module(module_path)
                if hasattr(module, "create_plugin"):
                    plugin = module.create_plugin(self.engine)
                    self.register(plugin)
                    plugin.initialize()
            except Exception:
                logger.exception("Failed to load built-in plugin from %s", module_path)

    def load_external_plugins(self, plugins_dir: str | Path | None = None) -> None:
        """Load plugins from an external directory."""
        if plugins_dir is None:
            plugins_dir = Path(self.engine.config.plugins_dir)
        plugins_dir = Path(plugins_dir)

        if not plugins_dir.exists():
            plugins_dir.mkdir(parents=True, exist_ok=True)
            return

        for plugin_path in plugins_dir.glob("*/plugin.py"):
            try:
                spec = importlib.util.spec_from_file_location(
                    f"eva_plugin_{plugin_path.parent.name}", plugin_path
                )
                if spec and spec.loader:
                    module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(module)
                    if hasattr(module, "create_plugin"):
                        plugin = module.create_plugin(self.engine)
                        self.register(plugin)
                        plugin.initialize()
            except Exception:
                logger.exception("Failed to load external plugin from %s", plugin_path)

    def get_plugin(self, name: str) -> Plugin | None:
        """Get a plugin by name."""
        return self._plugins.get(name)

    def get_all_commands(self) -> dict[str, Any]:
        """Collect commands from all loaded plugins."""
        commands: dict[str, Any] = {}
        for plugin in self._plugins.values():
            if plugin.enabled:
                commands.update(plugin.get_commands())
        return commands

    def shutdown_all(self) -> None:
        """Shut down all plugins gracefully."""
        for plugin in self._plugins.values():
            try:
                plugin.shutdown()
                logger.info("Shut down plugin: %s", plugin.name)
            except Exception:
                logger.exception("Error shutting down plugin: %s", plugin.name)

    @property
    def plugins(self) -> dict[str, Plugin]:
        """Return all registered plugins."""
        return dict(self._plugins)

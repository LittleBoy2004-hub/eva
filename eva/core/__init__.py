"""Core engine — plugin architecture, config, event bus."""

from eva.core.config import EvaConfig
from eva.core.engine import EvaEngine
from eva.core.events import EventBus
from eva.core.plugin import Plugin, PluginManager

__all__ = ["EvaConfig", "EvaEngine", "EventBus", "Plugin", "PluginManager"]

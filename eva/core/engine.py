"""EVA core engine — orchestrates all modules."""

from __future__ import annotations

import logging
from typing import Any

from rich.console import Console

from eva.core.config import EvaConfig
from eva.core.events import EventBus

logger = logging.getLogger(__name__)
console = Console()


class EvaEngine:
    """Central engine that manages configuration, events, plugins, and the main loop."""

    def __init__(self, config: EvaConfig | None = None) -> None:
        self.config = config or EvaConfig.load()
        self.events = EventBus()
        self.running = False
        self._conversation_history: list[dict[str, str]] = []

        # Plugin manager is imported here to avoid circular imports
        from eva.core.plugin import PluginManager

        self.plugin_manager = PluginManager(self)

    def initialize(self) -> None:
        """Initialize the engine and load all plugins."""
        console.print(f"[bold cyan]Initializing {self.config.name} v{self.config.version}...[/]")

        # Set up logging
        logging.basicConfig(
            level=getattr(logging, self.config.log_level.upper(), logging.INFO),
            format="%(asctime)s | %(name)s | %(levelname)s | %(message)s",
            datefmt="%H:%M:%S",
        )

        # Load plugins
        self.plugin_manager.load_builtin_plugins()
        self.plugin_manager.load_external_plugins()

        self.events.emit("engine.initialized", source="engine")
        console.print(f"[bold green]{self.config.name} is ready.[/]")

    def process_input(self, user_input: str) -> str:
        """Process user input and return a response."""
        user_input = user_input.strip()
        if not user_input:
            return ""

        self._conversation_history.append({"role": "user", "content": user_input})
        self.events.emit("input.received", data={"text": user_input}, source="engine")

        # Check for built-in commands first
        response = self._handle_builtin_command(user_input)
        if response is not None:
            self._conversation_history.append({"role": "assistant", "content": response})
            return response

        # Check plugin commands
        response = self._handle_plugin_command(user_input)
        if response is not None:
            self._conversation_history.append({"role": "assistant", "content": response})
            return response

        # Fall through to AI brain
        response = self._handle_ai_response(user_input)
        self._conversation_history.append({"role": "assistant", "content": response})
        return response

    def _handle_builtin_command(self, text: str) -> str | None:
        """Handle built-in system commands."""
        lower = text.lower().strip()

        if lower in ("exit", "quit", "bye", "goodbye", "shutdown"):
            self.running = False
            return f"Goodbye! {self.config.name} shutting down."

        if lower in ("help", "commands"):
            return self._get_help_text()

        if lower == "status":
            plugins = ", ".join(self.plugin_manager.plugins.keys()) or "None"
            return f"[{self.config.name} v{self.config.version}] Plugins: {plugins}"

        if lower == "history":
            if not self._conversation_history:
                return "No conversation history yet."
            lines = []
            for msg in self._conversation_history[-10:]:
                role = msg["role"].upper()
                lines.append(f"  [{role}] {msg['content'][:80]}")
            return "Recent history:\n" + "\n".join(lines)

        return None

    def _handle_plugin_command(self, text: str) -> str | None:
        """Route input to plugin command handlers."""
        all_commands = self.plugin_manager.get_all_commands()
        lower = text.lower()

        for cmd_name, handler in all_commands.items():
            if lower.startswith(cmd_name):
                args = text[len(cmd_name) :].strip()
                try:
                    result = handler(args)
                    if isinstance(result, str):
                        return result
                    return str(result) if result is not None else "Done."
                except Exception as e:
                    logger.exception("Error executing command '%s'", cmd_name)
                    return f"Error executing command: {e}"

        return None

    def _handle_ai_response(self, text: str) -> str:
        """Get a response from the AI brain plugin."""
        ai_plugin = self.plugin_manager.get_plugin("ai_brain")
        if ai_plugin is None:
            return "AI brain is not loaded. Please check your configuration."

        try:
            commands = ai_plugin.get_commands()
            if "think" in commands:
                return commands["think"](text)
            return "AI brain plugin has no 'think' command."
        except Exception as e:
            logger.exception("AI brain error")
            return f"I encountered an error: {e}"

    def _get_help_text(self) -> str:
        """Generate help text from all available commands."""
        lines = [
            f"=== {self.config.name} Commands ===",
            "",
            "Built-in:",
            "  help       — Show this help message",
            "  status     — Show system status",
            "  history    — Show conversation history",
            "  exit/quit  — Shut down EVA",
            "",
        ]

        all_commands = self.plugin_manager.get_all_commands()
        if all_commands:
            lines.append("Plugin commands:")
            for cmd_name in sorted(all_commands.keys()):
                lines.append(f"  {cmd_name}")
            lines.append("")

        lines.append("Anything else is sent to the AI brain for a response.")
        return "\n".join(lines)

    @property
    def conversation_history(self) -> list[dict[str, str]]:
        """Return conversation history."""
        return list(self._conversation_history)

    def clear_history(self) -> None:
        """Clear conversation history."""
        self._conversation_history.clear()

    def shutdown(self) -> None:
        """Gracefully shut down all plugins and the engine."""
        console.print(f"[bold yellow]Shutting down {self.config.name}...[/]")
        self.events.emit("engine.shutdown", source="engine")
        self.plugin_manager.shutdown_all()
        self.running = False
        console.print("[bold red]Goodbye![/]")

    def get_plugin_info(self) -> list[dict[str, Any]]:
        """Return information about loaded plugins."""
        info = []
        for name, plugin in self.plugin_manager.plugins.items():
            info.append(
                {
                    "name": name,
                    "description": plugin.description,
                    "version": plugin.version,
                    "enabled": plugin.enabled,
                }
            )
        return info

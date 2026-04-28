"""Event bus for inter-module communication."""

from __future__ import annotations

import logging
from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class Event:
    """An event that flows through the system."""

    name: str
    data: dict[str, Any] = field(default_factory=dict)
    source: str = "system"
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


EventHandler = Callable[[Event], None]


class EventBus:
    """Publish-subscribe event bus for decoupled module communication."""

    def __init__(self) -> None:
        self._handlers: dict[str, list[EventHandler]] = defaultdict(list)
        self._history: list[Event] = []

    def subscribe(self, event_name: str, handler: EventHandler) -> None:
        """Register a handler for a specific event type."""
        self._handlers[event_name].append(handler)
        logger.debug("Subscribed %s to event '%s'", handler.__name__, event_name)

    def unsubscribe(self, event_name: str, handler: EventHandler) -> None:
        """Remove a handler from a specific event type."""
        if handler in self._handlers[event_name]:
            self._handlers[event_name].remove(handler)

    def publish(self, event: Event) -> None:
        """Dispatch an event to all registered handlers."""
        self._history.append(event)
        logger.debug("Publishing event '%s' from '%s'", event.name, event.source)

        for handler in self._handlers.get(event.name, []):
            try:
                handler(event)
            except Exception:
                logger.exception(
                    "Error in handler %s for event '%s'", handler.__name__, event.name
                )

        # Also notify wildcard subscribers
        for handler in self._handlers.get("*", []):
            try:
                handler(event)
            except Exception:
                logger.exception("Error in wildcard handler %s", handler.__name__)

    def emit(self, name: str, data: dict[str, Any] | None = None, source: str = "system") -> None:
        """Convenience method to create and publish an event."""
        self.publish(Event(name=name, data=data or {}, source=source))

    @property
    def history(self) -> list[Event]:
        """Return event history."""
        return list(self._history)

    def clear_history(self) -> None:
        """Clear event history."""
        self._history.clear()

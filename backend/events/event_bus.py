"""event_bus.py
Observer + Singleton utility for decoupled domain events.
"""

from collections import defaultdict
from threading import RLock
from typing import Callable


class EventBus:
    """Simple in-process event bus implementing the Observer pattern."""

    def __init__(self):
        self._subscribers = defaultdict(list)
        self._lock = RLock()

    def subscribe(self, event_name: str, handler: Callable[[dict], None]):
        with self._lock:
            self._subscribers[event_name].append(handler)

    def publish(self, event_name: str, payload: dict | None = None):
        payload = payload or {}
        with self._lock:
            handlers = list(self._subscribers.get(event_name, []))

        for handler in handlers:
            handler(payload)


# Singleton instance used across the backend process.
_event_bus_instance = EventBus()


def get_event_bus() -> EventBus:
    """Return the process-wide event bus singleton."""
    return _event_bus_instance

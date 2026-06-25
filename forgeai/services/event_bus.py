import logging
from typing import Dict, List, Any, Callable

logger = logging.getLogger(__name__)

class EventBus:
    def __init__(self):
        self._subscribers: Dict[str, List[Callable[[Dict[str, Any]], None]]] = {}

    def subscribe(self, event_type: str, callback: Callable[[Dict[str, Any]], None]) -> None:
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        self._subscribers[event_type].append(callback)
        logger.info("EventBus: Subscribed to event '%s'", event_type)

    def publish(self, event_type: str, data: Dict[str, Any]) -> None:
        logger.info("EventBus: Publishing event '%s'", event_type)
        if event_type in self._subscribers:
            for callback in self._subscribers[event_type]:
                try:
                    callback(data)
                except Exception:
                    logger.exception("EventBus: Error executing callback for event '%s'", event_type)

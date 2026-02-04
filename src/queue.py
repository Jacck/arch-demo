"""In-process async queue - implements integration: inprocess_queue."""
import asyncio
from typing import Any, Callable, Coroutine, List
from collections import deque


class InProcessQueue:
    """Simple in-process async queue for event processing."""

    def __init__(self):
        self._queue: deque = deque()
        self._handlers: List[Callable[[Any], Coroutine]] = []
        self._running = False

    def register_handler(self, handler: Callable[[Any], Coroutine]) -> None:
        """Register an async handler for queue messages."""
        self._handlers.append(handler)

    async def enqueue(self, message: Any) -> None:
        """Add a message to the queue."""
        self._queue.append(message)
        if self._running:
            await self._process_one()

    async def _process_one(self) -> None:
        """Process a single message from the queue."""
        if self._queue:
            message = self._queue.popleft()
            for handler in self._handlers:
                await handler(message)

    async def start(self) -> None:
        """Start processing the queue."""
        self._running = True
        while self._queue:
            await self._process_one()

    def stop(self) -> None:
        """Stop processing the queue."""
        self._running = False

    def size(self) -> int:
        """Return current queue size."""
        return len(self._queue)


# Global queue instance
event_queue = InProcessQueue()

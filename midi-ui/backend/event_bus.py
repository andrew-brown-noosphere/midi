import asyncio
from typing import Callable, Any, Dict, List

class EventBus:
    def __init__(self):
        self.listeners: List[Callable[[Dict[str, Any]], asyncio.Future]] = []

    def subscribe(self, listener: Callable[[Dict[str, Any]], asyncio.Future]):
        self.listeners.append(listener)

    def unsubscribe(self, listener: Callable[[Dict[str, Any]], asyncio.Future]):
        if listener in self.listeners:
            self.listeners.remove(listener)

    async def publish(self, event: Dict[str, Any]):
        tasks = []
        for listener in self.listeners:
            try:
                tasks.append(asyncio.create_task(listener(event)))
            except Exception as e:
                print(f"Error scheduling listener: {e}")
        if tasks:
            # Wait for all listeners to finish
            await asyncio.gather(*tasks, return_exceptions=True)
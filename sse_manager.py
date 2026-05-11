import asyncio
import json
from typing import List
from fastapi import Request
from sse_starlette.sse import EventSourceResponse

class SSEManager:
    def __init__(self):
        self.queues: List[asyncio.Queue] = []

    async def subscribe(self, request: Request):
        queue = asyncio.Queue()
        self.queues.append(queue)
        try:
            while True:
                if await request.is_disconnected():
                    break
                data = await queue.get()
                yield {
                    "event": "message",
                    "id": "message_id",
                    "retry": 15000,
                    "data": json.dumps(data)
                }
        finally:
            self.queues.remove(queue)

    async def broadcast(self, message: dict):
        for queue in self.queues:
            await queue.put(message)

sse_manager = SSEManager()

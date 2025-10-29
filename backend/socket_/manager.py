from httpx import _status_codes
import websockets
import asyncio
from fastapi import WebSocket, status
class ConnectionManager:
    def __init__(self) -> None:
        self.active_connections: list[WebSocket] = []

    async def connect(self, client: WebSocket):
        await client.accept()
        self.active_connections.append(client)

    async def disconnect(self, client: WebSocket):
        if client in self.active_connections:
            self.active_connections.remove(client)
        try:
            await client.close(code=status.WS_1000_NORMAL_CLOSURE)
            print(f"DEBUG: Server closed connection with {client.client}")
        except RuntimeError as e:
            print(f"DEBUG: Error closing connection (might be already closed): {e}")
    async def clear(self):
        for client in self.active_connections:
            await client.close(code=status.WS_1000_NORMAL_CLOSURE)
        self.active_connections.clear()
    async def broadcast(self, message: dict):
        print(f"DEBUG: Attempting to broadcast message: {message}") 
        
        send_tasks = []
        for connection in self.active_connections:
            send_tasks.append(connection.send_json(message))
            
        await asyncio.gather(*send_tasks, return_exceptions=True)


manager = ConnectionManager()

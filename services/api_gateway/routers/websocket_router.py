from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import logging
from typing import List

logger = logging.getLogger(__name__)

router = APIRouter()

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        try:
            subprotocol = websocket.headers.get("sec-websocket-protocol")
            await websocket.accept(subprotocol=subprotocol)
            self.active_connections.append(websocket)
            logger.info(f"New client connected. Total: {len(self.active_connections)}")
        except Exception as e:
            logger.error(f"WebSocket Accept Error: {e}")

    def disconnect(self, websocket: WebSocket):
        try:
            self.active_connections.remove(websocket)
        except ValueError:
            pass  # Already removed, ignore
        logger.info(f"Client disconnected. Total: {len(self.active_connections)}")

    async def broadcast(self, message: dict):
        dead_connections = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.warning(f"Dead connection detected, removing: {e}")
                dead_connections.append(connection)
        # Clean up dead connections after iteration
        for dead in dead_connections:
            self.disconnect(dead)

manager = ConnectionManager()

@router.websocket("/live-updates")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        import asyncio
        import json
        while True:
            try:
                # Wait for a message from client OR timeout after 30s to send heartbeat
                data = await asyncio.wait_for(websocket.receive_text(), timeout=30.0)
                # Echo back a pong if client sends ping
                if data == "ping":
                    await websocket.send_text("pong")
            except asyncio.TimeoutError:
                # Send a heartbeat to keep the connection alive
                await websocket.send_json({"type": "heartbeat", "status": "ok"})
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket Error: {e}")
        manager.disconnect(websocket)

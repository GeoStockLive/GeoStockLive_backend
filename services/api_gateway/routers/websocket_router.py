from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import logging
from typing import List
import threading
import json
from kafka import KafkaConsumer
import asyncio

logger = logging.getLogger(__name__)
router = APIRouter()

# The main event loop reference — set when the first WS client connects
_loop: asyncio.AbstractEventLoop | None = None

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        try:
            logger.info(f"[WS] Incoming connection from: {websocket.client}")
            await websocket.accept()
            self.active_connections.append(websocket)
            logger.info(f"New client connected. Total: {len(self.active_connections)}")
        except Exception as e:
            logger.error(f"WebSocket Accept Error: {type(e).__name__} - {e}")

    def disconnect(self, websocket: WebSocket):
        try:
            self.active_connections.remove(websocket)
        except ValueError:
            pass
        logger.info(f"Client disconnected. Total: {len(self.active_connections)}")

    async def broadcast(self, message: dict):
        dead_connections = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.warning(f"Dead connection detected, removing: {e}")
                dead_connections.append(connection)
        for dead in dead_connections:
            self.disconnect(dead)

manager = ConnectionManager()

def consume_kafka_events(loop: asyncio.AbstractEventLoop):
    """Runs in a background thread. Uses the captured event loop to safely send to WS clients."""
    logger.info("[WS] Starting Kafka consumer for live events...")
    try:
        consumer = KafkaConsumer(
            'signals', 'risk_scores',
            bootstrap_servers='localhost:9092',
            value_deserializer=lambda m: json.loads(m.decode('utf-8')),
            auto_offset_reset='latest'
        )
        for message in consumer:
            data = message.value
            topic = message.topic

            if topic == 'signals':
                ws_payload = {"type": "live_signal", "data": data}
            elif topic == 'risk_scores':
                ws_payload = {"type": "risk_update", "data": data}
            else:
                ws_payload = {"type": "unknown", "data": data}

            # Safely schedule the coroutine on the main event loop from this thread
            if loop and not loop.is_closed():
                asyncio.run_coroutine_threadsafe(manager.broadcast(ws_payload), loop)
    except Exception as e:
        logger.error(f"[WS] Kafka consumer error: {e}")

@router.websocket("/live-updates")
async def websocket_endpoint(websocket: WebSocket):
    global _loop

    # Capture the running event loop on the first connection
    if _loop is None:
        _loop = asyncio.get_event_loop()
        logger.info("[WS] Event loop captured. Starting Kafka consumer thread...")
        threading.Thread(target=consume_kafka_events, args=(_loop,), daemon=True).start()

    print(f"[WS] Connection attempt from {websocket.client}")
    await manager.connect(websocket)
    try:
        while True:
            try:
                data = await asyncio.wait_for(websocket.receive_text(), timeout=30.0)
                if data == "ping":
                    await websocket.send_text("pong")
            except asyncio.TimeoutError:
                await websocket.send_json({"type": "heartbeat", "status": "ok"})
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket Error: {e}")
        manager.disconnect(websocket)

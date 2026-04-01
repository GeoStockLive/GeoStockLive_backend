import json
import asyncio
import logging
from kafka import KafkaConsumer
from services.api_gateway.config import KAFKA_BROKER, KAFKA_TOPICS
from services.api_gateway.routers.websocket_router import manager

logger = logging.getLogger(__name__)

class KafkaListener:
    def __init__(self):
        self.consumer = KafkaConsumer(
            *KAFKA_TOPICS,
            bootstrap_servers=KAFKA_BROKER,
            value_deserializer=lambda x: json.loads(x.decode('utf-8'))
        )

    async def listen(self):
        """
        Listens to Kafka and broadcasts events to all active WebSockets.
        """
        logger.info(f"Kafka Listener started on topics: {KAFKA_TOPICS}")
        
        # We run this in a loop, but KafkaConsumer is blocking.
        # Ideally we use aiokafka, but we can wrap this in a thread or run sync loop.
        for message in self.consumer:
            data = message.value
            topic = message.topic
            
            payload = {
                "type": "event_update" if topic == "events" else "signal_update",
                "topic": topic,
                "data": data
            }
            
            logger.info(f"Broadcasting from topic {topic}")
            await manager.broadcast(payload)
            await asyncio.sleep(0.1)

kafka_listener = KafkaListener()

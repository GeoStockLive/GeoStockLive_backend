import json
import asyncio
import logging
from services.utils.kafka_helper import create_consumer
from services.api_gateway.config import KAFKA_BROKER, KAFKA_TOPICS
from services.api_gateway.routers.websocket_router import manager

logger = logging.getLogger(__name__)

class KafkaListener:
    def __init__(self):
        self.consumer = None

    def get_consumer(self):
        if self.consumer is None:
            try:
                self.consumer = create_consumer(*KAFKA_TOPICS)
            except Exception as e:
                logger.error(f"Kafka Listener: Failed to initialize consumer: {e}")
                self.consumer = None
        return self.consumer

    async def listen(self):
        """
        Listens to Kafka and broadcasts events to all active WebSockets.
        """
        consumer = self.get_consumer()
        if not consumer:
            logger.error("Kafka Listener: Consumer not initialized. Listen aborted.")
            return

        logger.info(f"Kafka Listener started on topics: {KAFKA_TOPICS}")
        
        # We run this in a loop, but KafkaConsumer is blocking.
        # Ideally we use aiokafka, but we can wrap this in a thread or run sync loop.
        for message in consumer:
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

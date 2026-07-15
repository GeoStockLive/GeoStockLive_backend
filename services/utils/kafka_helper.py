import os
import json
import logging
from kafka import KafkaProducer, KafkaConsumer

logger = logging.getLogger(__name__)

def get_kafka_credentials():
    bootstrap_servers = os.getenv("KAFKA_BOOTSTRAP_SERVERS") or os.getenv("KAFKA_BROKER") or "localhost:9092"
    username = os.getenv("KAFKA_SASL_USERNAME")
    password = os.getenv("KAFKA_SASL_PASSWORD")
    
    config = {
        "bootstrap_servers": bootstrap_servers
    }
    
    if username and password:
        config.update({
            "security_protocol": os.getenv("KAFKA_SECURITY_PROTOCOL", "SASL_SSL"),
            "sasl_mechanism": os.getenv("KAFKA_SASL_MECHANISM", "PLAIN"),
            "sasl_plain_username": username,
            "sasl_plain_password": password
        })
        logger.info("Kafka Helper: Configured SASL/SSL credentials for remote broker.")
    else:
        logger.info("Kafka Helper: Configured local/plaintext connection.")
        
    return config

def create_producer(**kwargs):
    config = get_kafka_credentials()
    config.update(kwargs)
    if "value_serializer" not in config:
        config["value_serializer"] = lambda v: json.dumps(v).encode('utf-8')
    return KafkaProducer(**config)

def create_consumer(*topics, **kwargs):
    config = get_kafka_credentials()
    config.update(kwargs)
    if "value_deserializer" not in config:
        config["value_deserializer"] = lambda x: json.loads(x.decode('utf-8'))
    return KafkaConsumer(*topics, **config)

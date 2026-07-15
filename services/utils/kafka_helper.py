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
        
        # Support writing CA certificate dynamically if supplied
        ca_cert = os.getenv("KAFKA_CA_CERT")
        if ca_cert:
            try:
                ca_path = os.path.join(os.getcwd(), "ca.pem")
                with open(ca_path, "w", encoding="utf-8") as f:
                    f.write(ca_cert.strip())
                config.update({
                    "ssl_cafile": ca_path,
                    "ssl_check_hostname": False
                })
                logger.info("Kafka Helper: Written and configured KAFKA_CA_CERT (ca.pem).")
            except Exception as ex:
                logger.error(f"Kafka Helper: Failed to write KAFKA_CA_CERT: {ex}")
        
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

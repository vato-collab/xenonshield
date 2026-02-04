import json
import structlog
from typing import Optional

from ..core.config import settings

logger = structlog.get_logger()

kafka_producer = None
kafka_consumer = None
redis_client = None


async def init_kafka():
    global kafka_producer, kafka_consumer
    if not settings.kafka_enabled:
        return
    try:
        from aiokafka import AIOKafkaProducer

        kafka_producer = AIOKafkaProducer(bootstrap_servers=settings.kafka_brokers.split(","))
        await kafka_producer.start()
        logger.info("kafka_producer_started", brokers=settings.kafka_brokers)

        if settings.kafka_consumer_enabled:
            from aiokafka import AIOKafkaConsumer

            kafka_consumer = AIOKafkaConsumer(
                settings.kafka_consumer_topic,
                bootstrap_servers=settings.kafka_brokers.split(","),
                enable_auto_commit=True,
                auto_offset_reset="latest",
            )
            await kafka_consumer.start()
            logger.info("kafka_consumer_started", topic=settings.kafka_consumer_topic)
    except Exception as exc:  # noqa: BLE001
        logger.error("kafka_init_failed", error=str(exc))
        if kafka_producer:
            try:
                await kafka_producer.stop()
            except Exception:
                pass
        kafka_producer = None
        kafka_consumer = None


async def close_kafka():
    global kafka_producer, kafka_consumer
    if kafka_producer:
        await kafka_producer.stop()
        kafka_producer = None
    if kafka_consumer:
        await kafka_consumer.stop()
        kafka_consumer = None


def init_redis():
    global redis_client
    if not settings.redis_url:
        return
    try:
        import redis

        redis_client = redis.Redis.from_url(settings.redis_url, decode_responses=True)
        redis_client.ping()
        logger.info("redis_connected", url=settings.redis_url)
    except Exception as exc:  # noqa: BLE001
        logger.error("redis_init_failed", error=str(exc))
        redis_client = None


def close_redis():
    global redis_client
    if redis_client:
        try:
            redis_client.close()
        except Exception:
            pass
        redis_client = None


async def publish_kafka(message: dict, topic: Optional[str] = None) -> None:
    if not settings.kafka_enabled or kafka_producer is None:
        return
    try:
        target = topic or settings.kafka_alerts_topic
        await kafka_producer.send_and_wait(target, json.dumps(message).encode("utf-8"))
    except Exception as exc:  # noqa: BLE001
        logger.error("kafka_publish_failed", error=str(exc))


async def consume_kafka(handler) -> None:
    if not settings.kafka_consumer_enabled or kafka_consumer is None:
        return
    try:
        async for msg in kafka_consumer:
            try:
                payload = json.loads(msg.value.decode("utf-8"))
                await handler(payload)
            except Exception as exc:  # noqa: BLE001
                logger.error("kafka_message_failed", error=str(exc))
    except Exception as exc:  # noqa: BLE001
        logger.error("kafka_consume_failed", error=str(exc))


def cache_alert(message: dict) -> None:
    if redis_client is None:
        return
    try:
        redis_client.lpush("xenon:alerts", json.dumps(message))
        redis_client.ltrim("xenon:alerts", 0, 200)
    except Exception as exc:  # noqa: BLE001
        logger.error("redis_cache_failed", error=str(exc))


def cache_event(message: dict) -> None:
    if redis_client is None:
        return
    try:
        redis_client.lpush("xenon:events", json.dumps(message))
        redis_client.ltrim("xenon:events", 0, 200)
    except Exception as exc:  # noqa: BLE001
        logger.error("redis_cache_failed", error=str(exc))


def send_siem(message: dict) -> None:
    if not settings.siem_webhook_url:
        return
    logger.info("siem_webhook_stub", url=settings.siem_webhook_url, message=message)


def export_snowflake(message: dict) -> None:
    if not settings.snowflake_dsn:
        return
    logger.info("snowflake_export_stub", dsn=settings.snowflake_dsn, message=message)

import logging
from abc import ABC, abstractmethod

import pika

from src.config.settings import (
    EXCHANGE_NAME,
    EXCHANGE_TYPE,
    SENSOR_BINDING_PATTERN,
)
from src.connection.rabbitmq_connection import RabbitMQConnection
from src.models.sensor_reading import SensorReading

logger = logging.getLogger(__name__)


class BaseConsumer(ABC):
    """Abstract base class for all message consumers.

    Uses Template Method: run() defines the fixed algorithm
    (connect → declare → bind → consume), while subclasses
    only implement _process_reading() with their specific logic.
    """

    def __init__(self, queue_name: str):
        self._queue_name = queue_name
        self._connection = RabbitMQConnection()

    @abstractmethod
    def _process_reading(self, reading: SensorReading) -> None:
        """Subclasses implement their specific processing logic."""
        ...

    def _setup_infrastructure(self, channel: pika.channel.Channel) -> None:
        """Declares exchange, queue and binding. Idempotent operations."""
        channel.exchange_declare(
            exchange=EXCHANGE_NAME,
            exchange_type=EXCHANGE_TYPE,
            durable=True,
        )

        channel.queue_declare(
            queue=self._queue_name,
            durable=True,
        )

        channel.queue_bind(
            queue=self._queue_name,
            exchange=EXCHANGE_NAME,
            routing_key=SENSOR_BINDING_PATTERN,
        )

        logger.info(
            "Queue '%s' bound to exchange '%s' with pattern '%s'.",
            self._queue_name,
            EXCHANGE_NAME,
            SENSOR_BINDING_PATTERN,
        )

    def _on_message_received(
        self,
        channel: pika.channel.Channel,
        method: pika.spec.Basic.Deliver,
        properties: pika.spec.BasicProperties,
        body: bytes,
    ) -> None:
        """Callback invoked by RabbitMQ for each incoming message."""
        try:
            reading = SensorReading.from_json(body.decode("utf-8"))
            self._process_reading(reading)
            # Manual ACK: confirms successful processing
            channel.basic_ack(delivery_tag=method.delivery_tag)
        except Exception as error:
            logger.error(
                "Failed to process message: %s. Body: %s", error, body
            )
            # NACK: reject the message without requeuing to avoid loops
            channel.basic_nack(
                delivery_tag=method.delivery_tag, requeue=False
            )

    def run(self) -> None:
        """Template Method: defines the consumption algorithm."""
        with self._connection as rmq:
            channel = rmq.channel
            self._setup_infrastructure(channel)

            # Fair dispatch: deliver one message at a time per consumer
            channel.basic_qos(prefetch_count=1)

            channel.basic_consume(
                queue=self._queue_name,
                on_message_callback=self._on_message_received,
                auto_ack=False,
            )

            logger.info(
                "Consumer listening on queue '%s'. Press Ctrl+C to stop.",
                self._queue_name,
            )

            try:
                channel.start_consuming()
            except KeyboardInterrupt:
                channel.stop_consuming()
                logger.info("Consumer stopped by user.")

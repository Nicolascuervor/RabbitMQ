import logging
import time
from abc import ABC, abstractmethod

import pika

from src.config.settings import EXCHANGE_NAME, EXCHANGE_TYPE
from src.connection.rabbitmq_connection import RabbitMQConnection
from src.models.sensor_reading import SensorReading

logger = logging.getLogger(__name__)


class BaseProducer(ABC):
    """Abstract base class for all sensor producers.

    Implements the Template Method pattern: the run() method defines
    the fixed algorithm (connect → produce → publish → wait → repeat),
    while subclasses only implement _generate_reading() with their
    specific sensor logic.
    """

    def __init__(self, sensor_id: str, location: str, interval_seconds: int):
        self._sensor_id = sensor_id
        self._location = location
        self._interval_seconds = interval_seconds
        self._connection = RabbitMQConnection()

    @abstractmethod
    def _generate_reading(self) -> SensorReading:
        """Subclasses implement this to produce their specific reading."""
        ...

    @abstractmethod
    def _get_routing_key(self) -> str:
        """Subclasses define their routing key for the exchange."""
        ...

    def _declare_exchange(self, channel: pika.channel.Channel) -> None:
        """Ensures the exchange exists before publishing."""
        channel.exchange_declare(
            exchange=EXCHANGE_NAME,
            exchange_type=EXCHANGE_TYPE,
            durable=True,
        )
        logger.info(
            "Exchange '%s' (%s) declared.", EXCHANGE_NAME, EXCHANGE_TYPE
        )

    def _publish(
        self, channel: pika.channel.Channel, reading: SensorReading
    ) -> None:
        """Publishes a sensor reading to the exchange."""
        channel.basic_publish(
            exchange=EXCHANGE_NAME,
            routing_key=self._get_routing_key(),
            body=reading.to_json(),
            properties=pika.BasicProperties(
                content_type="application/json",
                delivery_mode=2,  # Persistent message: survives broker restart
            ),
        )
        logger.info(
            "[%s] Published: %s = %s %s",
            self._sensor_id,
            reading.sensor_type,
            reading.value,
            reading.unit,
        )

    def run(self) -> None:
        """Template Method: defines the production algorithm.

        Steps: connect → declare exchange → loop(generate → publish → wait)
        """
        with self._connection as rmq:
            channel = rmq.channel
            self._declare_exchange(channel)

            logger.info(
                "Sensor '%s' started. Publishing every %ds.",
                self._sensor_id,
                self._interval_seconds,
            )

            try:
                while True:
                    reading = self._generate_reading()
                    self._publish(channel, reading)
                    time.sleep(self._interval_seconds)
            except KeyboardInterrupt:
                logger.info("Sensor '%s' stopped by user.", self._sensor_id)

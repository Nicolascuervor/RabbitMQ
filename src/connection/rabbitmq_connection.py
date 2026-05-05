import logging

import pika

from src.config.settings import (
    RABBITMQ_HOST,
    RABBITMQ_PASSWORD,
    RABBITMQ_PORT,
    RABBITMQ_USER,
    RABBITMQ_VHOST,
)

logger = logging.getLogger(__name__)


class RabbitMQConnection:
    """Manages the lifecycle of a RabbitMQ connection and channel.

    Implements the Context Manager pattern to ensure resources
    are always released properly, even if an error occurs.
    """

    def __init__(self):
        self._connection: pika.BlockingConnection | None = None
        self._channel: pika.channel.Channel | None = None

    def _build_connection_parameters(self) -> pika.ConnectionParameters:
        credentials = pika.PlainCredentials(
            username=RABBITMQ_USER,
            password=RABBITMQ_PASSWORD,
        )
        return pika.ConnectionParameters(
            host=RABBITMQ_HOST,
            port=RABBITMQ_PORT,
            virtual_host=RABBITMQ_VHOST,
            credentials=credentials,
        )

    def open(self) -> pika.channel.Channel:
        """Opens a connection and creates a channel."""
        parameters = self._build_connection_parameters()
        self._connection = pika.BlockingConnection(parameters)
        self._channel = self._connection.channel()
        logger.info(
            "Connected to RabbitMQ at %s:%s (vhost: %s)",
            RABBITMQ_HOST,
            RABBITMQ_PORT,
            RABBITMQ_VHOST,
        )
        return self._channel

    def close(self) -> None:
        """Closes the channel and connection safely."""
        if self._channel and self._channel.is_open:
            self._channel.close()
        if self._connection and self._connection.is_open:
            self._connection.close()
        logger.info("RabbitMQ connection closed.")

    @property
    def channel(self) -> pika.channel.Channel:
        if self._channel is None or not self._channel.is_open:
            raise ConnectionError(
                "Channel is not available. Call open() first."
            )
        return self._channel

    # --- Context Manager support ---
    def __enter__(self) -> "RabbitMQConnection":
        self.open()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close()

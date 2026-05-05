import random

from src.config.settings import (
    HUMIDITY_INTERVAL_SECONDS,
    HUMIDITY_RANGE,
    HUMIDITY_ROUTING_KEY,
)
from src.models.sensor_reading import SensorReading
from src.producers.base_producer import BaseProducer


class HumiditySensor(BaseProducer):
    """Simulates a humidity sensor that publishes periodic readings."""

    def __init__(
        self,
        sensor_id: str = "hum-sensor-001",
        location: str = "Laboratorio A",
    ):
        super().__init__(
            sensor_id=sensor_id,
            location=location,
            interval_seconds=HUMIDITY_INTERVAL_SECONDS,
        )

    def _generate_reading(self) -> SensorReading:
        humidity = round(
            random.uniform(*HUMIDITY_RANGE), 1
        )
        return SensorReading(
            sensor_id=self._sensor_id,
            sensor_type="humidity",
            value=humidity,
            unit="%",
            location=self._location,
        )

    def _get_routing_key(self) -> str:
        return HUMIDITY_ROUTING_KEY

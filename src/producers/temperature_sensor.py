import random

from src.config.settings import (
    TEMPERATURE_INTERVAL_SECONDS,
    TEMPERATURE_RANGE,
    TEMPERATURE_ROUTING_KEY,
)
from src.models.sensor_reading import SensorReading
from src.producers.base_producer import BaseProducer


class TemperatureSensor(BaseProducer):
    """Simulates a temperature sensor that publishes periodic readings."""

    def __init__(
        self,
        sensor_id: str = "temp-sensor-001",
        location: str = "Laboratorio A",
    ):
        super().__init__(
            sensor_id=sensor_id,
            location=location,
            interval_seconds=TEMPERATURE_INTERVAL_SECONDS,
        )

    def _generate_reading(self) -> SensorReading:
        temperature = round(
            random.uniform(*TEMPERATURE_RANGE), 1
        )
        return SensorReading(
            sensor_id=self._sensor_id,
            sensor_type="temperature",
            value=temperature,
            unit="°C",
            location=self._location,
        )

    def _get_routing_key(self) -> str:
        return TEMPERATURE_ROUTING_KEY

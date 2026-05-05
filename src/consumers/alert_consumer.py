import logging

from src.config.settings import (
    ALERTS_QUEUE,
    HUMIDITY_ALERT_THRESHOLD,
    TEMPERATURE_ALERT_THRESHOLD,
)
from src.consumers.base_consumer import BaseConsumer
from src.models.sensor_reading import SensorReading

logger = logging.getLogger(__name__)

# Threshold mapping: sensor_type → (max_value, warning_message)
_ALERT_RULES: dict[str, tuple[float, str]] = {
    "temperature": (
        TEMPERATURE_ALERT_THRESHOLD,
        "ALERTA: Temperatura critica!",
    ),
    "humidity": (
        HUMIDITY_ALERT_THRESHOLD,
        "ALERTA: Humedad excesiva!",
    ),
}


class AlertConsumer(BaseConsumer):
    """Evaluates sensor readings against thresholds and emits alerts."""

    def __init__(self):
        super().__init__(queue_name=ALERTS_QUEUE)
        self._alert_count: int = 0

    def _process_reading(self, reading: SensorReading) -> None:
        rule = _ALERT_RULES.get(reading.sensor_type)

        if rule is None:
            logger.warning(
                "No alert rule for sensor type: %s", reading.sensor_type
            )
            return

        threshold, message = rule

        if reading.value > threshold:
            self._alert_count += 1
            self._emit_alert(reading, message, threshold)
        else:
            logger.debug(
                "[%s] %s %s - Normal.",
                reading.sensor_id,
                reading.value,
                reading.unit,
            )

    def _emit_alert(
        self,
        reading: SensorReading,
        message: str,
        threshold: float,
    ) -> None:
        print("\n" + "!" * 55)
        print(f"  ⚠️  {message}")
        print("!" * 55)
        print(f"  Sensor:    {reading.sensor_id}")
        print(f"  Ubicacion: {reading.location}")
        print(f"  Valor:     {reading.value} {reading.unit}")
        print(f"  Umbral:    {threshold} {reading.unit}")
        print(f"  Timestamp: {reading.timestamp}")
        print(f"  Alertas totales: {self._alert_count}")
        print("!" * 55)

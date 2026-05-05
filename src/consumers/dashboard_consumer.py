import logging
from collections import defaultdict

from src.config.settings import DASHBOARD_QUEUE
from src.consumers.base_consumer import BaseConsumer
from src.models.sensor_reading import SensorReading

logger = logging.getLogger(__name__)


class DashboardConsumer(BaseConsumer):
    """Displays a real-time summary of all sensor readings in the console."""

    def __init__(self):
        super().__init__(queue_name=DASHBOARD_QUEUE)
        self._readings_count: dict[str, int] = defaultdict(int)
        self._latest_values: dict[str, float] = {}
        self._value_sums: dict[str, float] = defaultdict(float)

    def _process_reading(self, reading: SensorReading) -> None:
        sensor_type = reading.sensor_type
        self._readings_count[sensor_type] += 1
        self._latest_values[sensor_type] = reading.value
        self._value_sums[sensor_type] += reading.value

        self._display_dashboard(reading)

    def _display_dashboard(self, reading: SensorReading) -> None:
        sensor_type = reading.sensor_type
        count = self._readings_count[sensor_type]
        average = self._value_sums[sensor_type] / count

        print("\n" + "=" * 55)
        print("  DASHBOARD - IoT Sensor Monitor")
        print("=" * 55)
        print(f"  Sensor:    {reading.sensor_id}")
        print(f"  Tipo:      {sensor_type}")
        print(f"  Ubicacion: {reading.location}")
        print(f"  Timestamp: {reading.timestamp}")
        print("-" * 55)
        print(f"  Lectura actual:  {reading.value} {reading.unit}")
        print(f"  Promedio:        {average:.1f} {reading.unit}")
        print(f"  Total lecturas:  {count}")
        print("=" * 55)

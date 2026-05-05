import json
from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass(frozen=True)
class SensorReading:
    """Immutable representation of a single sensor measurement.

    frozen=True makes instances immutable after creation,
    preventing accidental modifications during message transit.
    """

    sensor_id: str
    sensor_type: str
    value: float
    unit: str
    location: str
    timestamp: str = field(default_factory=lambda: (
        datetime.now(timezone.utc).isoformat()
    ))

    def to_json(self) -> str:
        """Serializes the reading to a JSON string for RabbitMQ."""
        return json.dumps({
            "sensor_id": self.sensor_id,
            "sensor_type": self.sensor_type,
            "value": self.value,
            "unit": self.unit,
            "location": self.location,
            "timestamp": self.timestamp,
        })

    @classmethod
    def from_json(cls, json_string: str) -> "SensorReading":
        """Deserializes a JSON string back into a SensorReading."""
        data = json.loads(json_string)
        return cls(
            sensor_id=data["sensor_id"],
            sensor_type=data["sensor_type"],
            value=data["value"],
            unit=data["unit"],
            location=data["location"],
            timestamp=data["timestamp"],
        )

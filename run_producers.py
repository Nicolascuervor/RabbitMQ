"""Entry point to start both sensor producers."""
import logging
import threading

from src.producers.humidity_sensor import HumiditySensor
from src.producers.temperature_sensor import TemperatureSensor

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)


def main() -> None:
    temp_sensor = TemperatureSensor()
    hum_sensor = HumiditySensor()

    # Each sensor runs in its own thread to publish concurrently
    temp_thread = threading.Thread(target=temp_sensor.run, daemon=True)
    hum_thread = threading.Thread(target=hum_sensor.run, daemon=True)

    temp_thread.start()
    hum_thread.start()

    print("\nBoth sensors are running. Press Ctrl+C to stop.\n")

    try:
        temp_thread.join()
        hum_thread.join()
    except KeyboardInterrupt:
        print("\nSensors stopped.")


if __name__ == "__main__":
    main()

import os


# --- RabbitMQ Connection ---
RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "localhost")
RABBITMQ_PORT = int(os.getenv("RABBITMQ_PORT", "5672"))
RABBITMQ_USER = os.getenv("RABBITMQ_USER", "guest")
RABBITMQ_PASSWORD = os.getenv("RABBITMQ_PASSWORD", "guest")
RABBITMQ_VHOST = os.getenv("RABBITMQ_VHOST", "/")

# --- Exchange ---
EXCHANGE_NAME = "sensor_data"
EXCHANGE_TYPE = "topic"

# --- Queues ---
DASHBOARD_QUEUE = "sensor.dashboard"
ALERTS_QUEUE = "sensor.alerts"

# --- Routing Keys ---
TEMPERATURE_ROUTING_KEY = "sensor.temperature"
HUMIDITY_ROUTING_KEY = "sensor.humidity"

# Binding pattern: "sensor.*" matches any key starting with "sensor."
SENSOR_BINDING_PATTERN = "sensor.*"

# --- Sensor Simulation ---
TEMPERATURE_INTERVAL_SECONDS = 2
HUMIDITY_INTERVAL_SECONDS = 3

TEMPERATURE_RANGE = (18.0, 45.0)
HUMIDITY_RANGE = (20.0, 95.0)

# --- Alert Thresholds ---
TEMPERATURE_ALERT_THRESHOLD = 35.0
HUMIDITY_ALERT_THRESHOLD = 80.0

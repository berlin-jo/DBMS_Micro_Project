
from cassandra.cluster import Cluster
from datetime import datetime, timezone
import random
import time

# Connect to Cassandra
cluster = Cluster(['127.0.0.1'], port=9042)
session = cluster.connect('iot_monitoring')

# Prepare insert query
query = session.prepare("""
INSERT INTO sensor_data (
    device_id,
    reading_date,
    reading_time,
    temperature,
    humidity,
    pressure,
    vibration
)
VALUES (?, ?, ?, ?, ?, ?, ?)
""")

# Three IoT devices
devices = [
    "DEVICE_001",
    "DEVICE_002",
    "DEVICE_003"
]

print("REAL-TIME IoT SENSOR MONITORING STARTED")
print("Generating data for all 3 devices every second...")
print("-" * 60)

try:
    while True:

        # Generate one record for every device
        for device_id in devices:

            now = datetime.now(timezone.utc)

            temperature = round(random.uniform(25, 40), 2)
            humidity = round(random.uniform(40, 80), 2)
            pressure = round(random.uniform(990, 1030), 2)
            vibration = round(random.uniform(0.1, 2.0), 2)

            session.execute(query, (
                device_id,
                now.date(),
                now,
                temperature,
                humidity,
                pressure,
                vibration
            ))

            print(
                f"{device_id} | "
                f"Temperature: {temperature} °C | "
                f"Humidity: {humidity}% | "
                f"Pressure: {pressure} hPa | "
                f"Vibration: {vibration}"
            )

        print("-" * 60)

        time.sleep(1)

except KeyboardInterrupt:
    print("\nSensor generation stopped.")

finally:
    cluster.shutdown()

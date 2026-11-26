
from cassandra.cluster import Cluster
import pandas as pd

DEVICE_IDS = [
    "DEVICE_001",
    "DEVICE_002",
    "DEVICE_003"
]

# Cassandra connection
cluster = Cluster(['127.0.0.1'], port=9042)
session = cluster.connect('iot_monitoring')

# Prepared query
query = session.prepare("""
SELECT device_id, reading_date, reading_time,
       temperature, humidity, pressure, vibration
FROM sensor_data
WHERE device_id = ?
AND reading_date = ?
LIMIT ?
""")


def get_sensor_data(device_id, reading_date, limit=200):

    rows = session.execute(
        query,
        (device_id, reading_date, limit)
    )

    records = [row._asdict() for row in rows]

    df = pd.DataFrame(records)

    if not df.empty:
        df["reading_time"] = pd.to_datetime(
            df["reading_time"], utc=True
        )

        df = df.sort_values(
            "reading_time"
        ).reset_index(drop=True)

    return df

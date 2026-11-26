import os

from dotenv import load_dotenv
from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS


load_dotenv()

INFLUXDB_URL = os.getenv("INFLUXDB_URL")
INFLUXDB_TOKEN = os.getenv("INFLUXDB_TOKEN")
INFLUXDB_ORG = os.getenv("INFLUXDB_ORG")
INFLUXDB_BUCKET = os.getenv("INFLUXDB_BUCKET")


def write_sensor_data(
    temperature,
    humidity,
    distance,
    soil_moisture,
    mq2,
    timestamp=None
):

    client = InfluxDBClient(
        url=INFLUXDB_URL,
        token=INFLUXDB_TOKEN,
        org=INFLUXDB_ORG
    )

    write_api = client.write_api(
        write_options=SYNCHRONOUS
    )

    point = (
        Point("sensor_data")
        .field("temperature", float(temperature))
        .field("humidity", float(humidity))
        .field("distance", float(distance))
        .field("soil_moisture", int(soil_moisture))
        .field("mq2", int(mq2))
    )

    if timestamp is not None:
        point = point.time(timestamp)

    write_api.write(
        bucket=INFLUXDB_BUCKET,
        org=INFLUXDB_ORG,
        record=point
    )

    client.close()


if __name__ == "__main__":

    print("=== INFLUXDB WRITE TEST ===")

    write_sensor_data(
        temperature=25.0,
        humidity=76.9,
        distance=259.9,
        soil_moisture=1024,
        mq2=0
    )

    print("InfluxDB write: PASS")
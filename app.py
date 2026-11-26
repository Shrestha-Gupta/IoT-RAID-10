from datetime import datetime
from threading import Lock

from flask import Flask, request, jsonify

from raid.writer import RAIDWriter
from raid.status import RAIDStatus
from raid.monitor import RAIDMonitor
from influx import write_sensor_data


app = Flask(__name__)

raid_writer = RAIDWriter()
raid_status = RAIDStatus()

# RAID write and rebuild must not run at the same time.
raid_io_lock = Lock()

# Continuous RAID monitoring
raid_monitor = RAIDMonitor(
    interval=2.0,
    io_lock=raid_io_lock
)


@app.route("/raid-status", methods=["GET"])
def raid_status_api():

    status = raid_status.get_status()

    return jsonify(status), 200


@app.route("/", methods=["GET"])
def home():

    return "IoT Storage Server Running"


@app.route("/sensor-data", methods=["POST"])
def sensor_data():

    data = request.get_json()

    if not data:

        return jsonify({
            "status": "error",
            "message": "No JSON data received"
        }), 400

    required_fields = [
        "temperature",
        "humidity",
        "distance",
        "soil_moisture",
        "mq2"
    ]

    for field in required_fields:

        if field not in data:

            return jsonify({
                "status": "error",
                "message": f"Missing field: {field}"
            }), 400

    timestamp = datetime.now().astimezone().isoformat(
        timespec="seconds"
    )

    sensor_record = {
        "timestamp": timestamp,
        "temperature": data["temperature"],
        "humidity": data["humidity"],
        "distance": data["distance"],
        "soil_moisture": data["soil_moisture"],
        "mq2": data["mq2"]
    }

    print()
    print("=== SENSOR DATA RECEIVED ===")

    print("Timestamp:", timestamp)
    print("Temperature:", data["temperature"])
    print("Humidity:", data["humidity"])
    print("Distance:", data["distance"])
    print("Soil Moisture:", data["soil_moisture"])
    print("MQ2:", data["mq2"])

    # ------------------------------------------------
    # RAID 10 STORAGE
    # ------------------------------------------------

    try:

        with raid_io_lock:

            raid_result = raid_writer.append_sensor_record(
                sensor_record
            )

        print("RAID Write: SUCCESS")
        print(
            "RAID File:",
            raid_result["filename"]
        )

        print(
            "Mirror Pair:",
            raid_result["mirror_pair"]
        )

        print(
            "Drive Result:",
            raid_result["result"]
        )

    except Exception as error:

        print("RAID Write: FAILED")
        print("RAID Error:", error)

        return jsonify({
            "status": "error",
            "message": "RAID write failed",
            "error": str(error)
        }), 500

    # ------------------------------------------------
    # INFLUXDB STORAGE
    # ------------------------------------------------

    try:

        write_sensor_data(
            temperature=data["temperature"],
            humidity=data["humidity"],
            distance=data["distance"],
            soil_moisture=data["soil_moisture"],
            mq2=data["mq2"],
            timestamp=datetime.fromisoformat(timestamp)
        )

        print("InfluxDB Write: SUCCESS")

    except Exception as error:

        print("InfluxDB Write: FAILED")
        print("InfluxDB Error:", error)

        return jsonify({
            "status": "error",
            "message": "InfluxDB write failed",
            "error": str(error)
        }), 500

    print("============================")

    return jsonify({
        "status": "success",
        "message": "Sensor data stored in RAID 10 and InfluxDB",
        "timestamp": timestamp,
        "raid_file": raid_result["filename"],
        "mirror_pair": raid_result["mirror_pair"]
    }), 200


if __name__ == "__main__":

    print("IoT Storage Server Running")
    print("Server: http://0.0.0.0:5000")

    # Start continuous RAID monitoring.
    raid_monitor.start()

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
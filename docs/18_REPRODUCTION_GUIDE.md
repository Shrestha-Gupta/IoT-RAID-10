# Complete Project Reproduction Guide

## 1. System architecture
NodeMCU ESP8266 -> WiFi -> Flask HTTP API -> Software RAID 10
and InfluxDB -> Grafana.

This project uses application-level RAID 10, not Windows
Storage Spaces or operating-system-level RAID.

## 2. Hardware
- Windows 11 laptop
- NodeMCU ESP8266
- DHT11 temperature and humidity sensor
- HC-SR04 ultrasonic sensor
- Resistive soil moisture sensor
- MQ2 smoke/gas sensor
- 16x2 I2C LCD
- Four USB pen drives and USB hub

## 3. Pin configuration
| Component | Signal | NodeMCU pin |
|---|---|---|
| DHT11 | DATA | D7 / GPIO13 |
| HC-SR04 | TRIG | D5 / GPIO14 |
| HC-SR04 | ECHO | D6 / GPIO12 |
| Soil moisture | AO | A0 |
| MQ2 | DO | D0 / GPIO16 |
| LCD | SDA | D2 / GPIO4 |
| LCD | SCL | D1 / GPIO5 |

LCD address: 0x27. All components require common ground.

Electrical safety: ESP8266 GPIO uses 3.3V logic.
Use appropriate voltage dividers or level shifters for
5V signals, including ultrasonic ECHO and LCD I2C.
Verify analog input limits and module supply requirements.
The original prototype wiring was not fully safety validated.

## 4. Software environment
Tested environment:
- Python 3.14.8
- Flask 3.1.3
- influxdb-client 1.50.0
- Arduino IDE 2.3.11
- ESP8266 board core 3.1.2
- InfluxDB 2.9.1
- Grafana 13.2.3

Install Python dependencies:
    py -3.14 -m pip install -r requirements.txt

Arduino board: NodeMCU 1.0 (ESP-12E Module).
Upload speed: 115200.
Serial monitor: 115200 baud.
Install DHT and LiquidCrystal_I2C libraries.
Select the actual COM port.
The tested CH340 driver version was 3.7.2022.1.

## 5. Storage preparation
Identify four distinct USB drives using Get-Disk and
Get-Partition in PowerShell.

Original configuration:
- D:\IoTRAID_TEST
- E:\IoTRAID_TEST
- F:\IoTRAID_TEST
- G:\IoTRAID_TEST

Create these directories only on verified USB drives.
Update raid/config.py if drive letters differ.
Never format existing drives or use the system disk.

Mirror pairs: D/E and F/G.
Odd sensor records are stored on D/E.
Even sensor records are stored on F/G.
Binary file chunk size: 1 MiB.
SHA-256 is used for integrity verification.
Metadata is stored in raid_metadata.json.

## 6. InfluxDB
Install and start InfluxDB 2.x.
Open http://localhost:8086.
Create an organization named IoT-Storage.
Create bucket iot_raid10_sensor_data.
Generate an appropriate API token.

Copy .env.example to .env and configure:
    INFLUXDB_URL=http://localhost:8086
    INFLUXDB_TOKEN=YOUR_PRIVATE_TOKEN
    INFLUXDB_ORG=IoT-Storage
    INFLUXDB_BUCKET=iot_raid10_sensor_data

Measurement: sensor_data.
Fields: temperature, humidity, distance, soil_moisture, mq2.
Never commit the real .env file.

## 7. Flask server
Start InfluxDB before Flask.
From the repository root run:
    py -3.14 -u -B app.py

Server port: 5000.
Endpoints:
- GET /
- POST /sensor-data
- GET /raid-status

See 10_API_DOCUMENTATION.md and openapi.yaml.

## 8. Network and firmware
Connect laptop and NodeMCU to the same 2.4 GHz network.
Use ipconfig to identify the laptop IPv4 address.
Allow TCP port 5000 through the appropriate firewall rule.
Do not disable the firewall.

Open espcode/nodemcu_sensors/led/led.ino.
Replace WiFi SSID, password and server IP placeholders.
Upload the firmware to NodeMCU.
Do not commit configured credentials.

The firmware sends five sensor fields and retrieves RAID
status. Its nominal delay is five seconds; actual sampling
interval also includes network and processing delays.

## 9. Grafana
Install and start Grafana.
Open http://localhost:3000.
Configure an InfluxDB data source using Flux.
URL: http://localhost:8086.
Organization: IoT-Storage.
Bucket: iot_raid10_sensor_data.
Enter the private InfluxDB token.

Import grafana/iot_raid10_dashboard.json.
Remap its original data source UID fg0efk6jn3ugwd to
the locally configured InfluxDB data source.
If necessary, edit the five panels manually.

Panels:
- Temperature
- Humidity
- Distance
- Soil Moisture
- MQ2 Smoke/Gas

Example Flux query:

    from(bucket: "iot_raid10_sensor_data")
      |> range(start: -1h)
      |> filter(fn: (r) => r._measurement == "sensor_data"
          and r._field == "temperature")
      |> aggregateWindow(every: 10s, fn: mean, createEmpty: false)

Replace temperature with the other field names as needed.
Set dashboard refresh to 5s.
The original dashboard export is preserved.
Import on a fresh installation remains to be tested.

## 10. Testing and recovery
Use isolated test directories and back up existing data
before running storage tests.

Verify:
- All four drives ONLINE and RAID HEALTHY.
- Sensor POST requests return HTTP 200.
- Odd and even records use the correct mirror pairs.
- Both mirrored copies match their metadata SHA-256.
- InfluxDB receives all five fields.
- Grafana displays the sensor measurements.

For a single-drive failure test, back up data first.
Pause the sensor device and safely eject one USB drive.
Keep Flask running so its monitor observes the transition.
Confirm DEGRADED status and resume test ingestion.
Pause ingestion before reconnecting the failed drive.
Verify drive identity and directory availability.
Wait for automatic rebuild and independently verify hashes.

Never disconnect both members of the same mirror pair.
HEALTHY status alone does not prove data integrity.

## 11. Experimental results
The verified recovery snapshot contained:
- 1546 unique sensor records.
- 3092 physical mirrored copies.
- 773 files per drive.
- Zero missing or unexpected files.
- Zero checksum, size or mirror-placement errors.
- 1453 pre-failure records preserved unchanged.

A separate binary-file test reconstructed a 5 MiB file
from five 1 MiB chunks with matching SHA-256.

These results describe the tested prototype, not a general
guarantee against data loss.

## 12. Troubleshooting
HTTP -1: Check WiFi, laptop IP, firewall and Flask.
HTTP 400: Check required JSON fields.
HTTP 500: Check RAID write errors and InfluxDB availability.
COM port error: Check CH340 driver and close serial monitor.
Distance -1: Check ultrasonic wiring and echo timeout.
Grafana no data: Check token, bucket, measurement,
data source mapping, field names and time range.
RAID OFFLINE: Check USB identity, drive letter and directory.

## 13. Startup and shutdown
Startup: USB drives -> InfluxDB -> Flask -> Grafana -> NodeMCU.
Shutdown: Pause NodeMCU, wait for pending writes, stop Flask,
then stop InfluxDB if required. Safely eject USB drives.

## 14. Known limitations
- Directory availability does not guarantee disk integrity.
- RAID metadata is not independently redundant.
- Metadata writes are not atomic.
- RAID and InfluxDB writes are not one transaction.
- InfluxDB downtime can leave missing database records.
- Automatic rebuild has limited retry and corruption handling.
- API authentication and strict sensor validation are absent.
- Flask development server is not production hardened.
- Sensor calibration and electrical safety require validation.
- Some existing test scripts are incomplete.
- Fresh-clone reproduction has not yet been verified.

RAID redundancy is not a substitute for independent backups.

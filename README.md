# IoT-Based Data Storage System Using Software-Based RAID 10

Windows-based academic prototype integrating ESP8266 sensor acquisition, application-level RAID 10, InfluxDB and Grafana. This is the restored local implementation, not the earlier `/api/data` implementation. It is not kernel RAID or a production storage service.

## Documentation index

- [Complete reproduction guide](docs/18_REPRODUCTION_GUIDE.md)
- [API reference](docs/10_API_DOCUMENTATION.md)
- [OpenAPI specification](docs/openapi.yaml)
- [Source code reference](docs/09_SOURCE_CODE_REFERENCE.md)
- [Final NodeMCU firmware](espcode/nodemcu_sensors/led/led.ino)
- [Grafana dashboard](grafana/iot_raid10_dashboard.json)
- [Example requests and responses](examples/)
- [AI assistant instructions](AGENTS.md)

## Architecture
```mermaid
flowchart LR
  S[Four sensor modules] --> N[NodeMCU ESP8266]
  N --> L[16x2 LCD]
  N -->|HTTP JSON| A[Flask port 5000]
  A --> R[RAID writer and metadata]
  R --> D[D and E mirror]
  R --> F[F and G mirror]
  A --> I[InfluxDB port 8086]
  I --> G[Grafana port 3000]
  A --> M[RAID monitor]
  M --> D
  M --> F
  A -->|RAID status| N
```

## Reference environment
Windows 11; Python 3.14.8; Flask 3.1.3; influxdb-client 1.50.0; python-dotenv 1.2.4; requests 2.34.2; Arduino IDE 2.3.11; ESP8266 core 3.1.2; InfluxDB 2.9.1; Grafana 13.2.3. Direct Python dependencies are pinned, not all transitive dependencies. Four independent USB drives, NodeMCU ESP-12E, DHT11, HC-SR04, resistive soil module, MQ2 and I2C LCD. Electrical verification and calibration remain pending; do not copy unverified power wiring blindly.

## Quick start (Windows PowerShell)
1. Clone the repository and enter its root. The main branch contains the restored implementation.
2. Verify four distinct removable disks and their letters using `Get-Disk` and `Get-Partition`. Never format disks or use C: for RAID. Configure `raid/config.py` to match the intended drives. For a fresh empty test only, create `IoTRAID_TEST` on each verified drive. Preserve existing metadata and files together; do not reset metadata on a populated array.
3. Install Python dependencies: `py -3.14 -m pip install -r requirements.txt`. Check with `py -3.14 -m pip check`.
4. Start InfluxDB 2.x (`.\influxd.exe` from its installation directory in a separate PowerShell window). Configure organization `IoT-Storage`, bucket `iot_raid10_sensor_data`, and a local token with required access. Check `http://localhost:8086/health`.
5. Copy `.env.example` to `.env` and fill the token locally. Never commit credentials.
6. From repository root run `py -3.14 -u -B app.py`. Keep this window running. Check `Invoke-RestMethod http://localhost:5000/raid-status` before starting the device.
7. Configure the final sketch `espcode/nodemcu_sensors/led/led.ino` , WiFi credentials and both server URLs with the current laptop IPv4 address. Use a 2.4 GHz network, NodeMCU 1.0 (ESP-12E Module), serial 115200. Install DHT and LiquidCrystal_I2C libraries; exact library versions still require confirmation. Verify voltage levels before connecting sensors. Upload only after checking wiring.
8. Start Grafana, configure a Flux InfluxDB source, import/remap the dashboard and enable refresh if desired. Confirm all five panels. The saved dashboard queries the last hour with 10-second mean aggregation; saved auto-refresh is off.

## API
| Method | Path | Purpose |
|---|---|---|
| GET | `/` | Server response |
| GET | `/raid-status` | Directory-based RAID status |
| POST | `/sensor-data` | Append sensor record and write InfluxDB |

See [API reference](docs/10_API_DOCUMENTATION.md), [OpenAPI specification](docs/openapi.yaml), [source reference](docs/09_SOURCE_CODE_REFERENCE.md), and [examples](examples/).

## Storage design
D/E mirror odd-numbered records; F/G mirror even-numbered records. Each sensor record is JSON, indexed by local metadata with SHA-256 and byte size. Generic file writing uses 1 MiB chunks. The monitor polls at a configured 2-second interval and copies all files from a surviving partner on reconnection, verifying source/target checksums. Health is based on directory existence, not disk identity or completed rebuild. Pause sensor transmission before reconnecting a failed drive; keep Flask running.

## Reference experiment (26 November 2026)
One drive D disconnected; writes continued in degraded mode. Reconnection triggered automatic resynchronization of 773 files in 26.354 s. Independent verification: 1,546 unique records, 3,092 physical copies, zero integrity errors; all 1,453 pre-failure backup records preserved. These results establish integrity of the tested stored RAID records only, not losslessness of all sensor transmissions or InfluxDB. Exact missing file count before rebuild was not captured. Earlier InfluxDB outage left entries pending backfill.

## Known limitations
Single metadata file, direct overwrite, no authentication or TLS, no complete input validation, no transactional dual-store write or idempotency, no automatic database backfill, directory-based health, rebuild races and no persistent rebuild retry, sequential read latency selection, five empty test placeholders. Do not expose Flask to the public internet. Keep firewall enabled. Never commit live metadata, passwords, tokens or backups. Fresh-clone reproduction and electrical safety verification are not yet complete.

## Hardware connections

| Component | Signal | NodeMCU |
|---|---|---|
| DHT11 | DATA | D7 |
| HC-SR04 | TRIG / ECHO | D5 / D6 |
| Soil sensor | AO | A0 |
| MQ2 | DO | D0 |
| LCD 0x27 | SDA / SCL | D2 / D1 |

Use common ground, verified supply voltages and suitable level conversion for 5 V signals. Do not reproduce the original unprotected ECHO connection.

## RAID operation

| Record | D | E | F | G |
|---|---|---|---|---|
| 1 | Copy | Copy | — | — |
| 2 | — | — | Copy | Copy |
| 3 | Copy | Copy | — | — |
| 4 | — | — | Copy | Copy |

HEALTHY means all directories present; DEGRADED means at least one missing with a survivor in each pair; FAILED means a whole pair is missing. The generic reader supports binary reconstruction and read failover; no HTTP read endpoint exists.

## Installation commands

```powershell
git clone https://github.com/Shrestha-Gupta/IoT-RAID-10.git
cd IoT-RAID-10
py -3.14 -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Configure the local token and verified disk paths before starting services. Start InfluxDB, Flask, Grafana and then the NodeMCU. Do not run two server instances against the same metadata.

## Sensor payload

```json
{"temperature":23.8,"humidity":65.9,"distance":254.81,"soil_moisture":1021,"mq2":1}
```

Temperature is Celsius, humidity relative percent, distance cm (-1 on timeout), soil raw ADC and MQ2 active-low digital indication. HTTP 500 can occur after RAID commit if the database fails; inspect before retrying.

## Monitoring

Use InfluxDB organization IoT-Storage, bucket iot_raid10_sensor_data and measurement sensor_data. Grafana displays five panels. Import the dashboard and remap its datasource UID. Example Flux:

```flux
from(bucket: "iot_raid10_sensor_data")
  |> range(start: -1h)
  |> filter(fn: (r) => r._measurement == "sensor_data" and r._field == "temperature")
  |> aggregateWindow(every: 10s, fn: mean, createEmpty: false)
```

## Testing and recovery

The tests directory contains 19 standalone scripts, including five empty placeholders. Read the source reference before running them. Use isolated storage for all write and rebuild tests. Back up data, pause sensor transmission, safely eject one drive, keep Flask running, verify degraded ingestion, pause transmission before reconnecting and verify hashes after recovery.

| Verified result | Value |
|---|---|
| Unique recovered records | 1546 |
| Physical copies | 3092 |
| Files per drive | 773 |
| Integrity errors in snapshot | 0 |
| Pre-failure records preserved | 1453 |
| Binary reconstruction | 5 MiB with matching SHA-256 |

## Troubleshooting and future work

HTTP -1: check LAN IP, WiFi and firewall. HTTP 500: check RAID and InfluxDB logs. Grafana no data: check bucket, token, datasource mapping and time range. COM errors: check CH340 driver and serial port ownership. Distance -1: check safe wiring and timeout.

Future improvements include redundant atomic metadata, persistent rebuild retries, database backfill, authentication, sensor calibration and safe electrical validation. Fresh-clone file completeness was verified; complete reproduction on different hardware remains untested. RAID redundancy does not replace backups.

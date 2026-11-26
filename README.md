# IoT-Based Data Storage System using Software-Defined RAID 10

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python" alt="Python">
  <img src="https://img.shields.io/badge/Flask-Backend-black?style=for-the-badge&logo=flask" alt="Flask">
  <img src="https://img.shields.io/badge/NodeMCU-ESP8266-red?style=for-the-badge&logo=arduino" alt="NodeMCU">
  <img src="https://img.shields.io/badge/InfluxDB-Time--Series%20DB-22ADF6?style=for-the-badge&logo=influxdb" alt="InfluxDB">
  <img src="https://img.shields.io/badge/Grafana-Monitoring-orange?style=for-the-badge&logo=grafana" alt="Grafana">
  <img src="https://img.shields.io/badge/RAID-10-success?style=for-the-badge" alt="RAID 10">
  <img src="https://img.shields.io/badge/OS-Windows%2011-0078D4?style=for-the-badge&logo=windows" alt="Windows 11">
</p>

<p align="center">
  <b>Reliable IoT Data Storage • Fault Tolerance • Real-Time Monitoring</b>
</p>

---

## 📌 Project Overview

This project presents an **IoT-based data storage and real-time monitoring system** designed to provide reliable local data storage, redundancy, fault tolerance, data integrity, and real-time visualization.

Environmental data is collected using sensors connected to a **NodeMCU ESP8266**. The NodeMCU transmits sensor readings over Wi-Fi using HTTP POST requests to a **Flask server running on Windows 11**.

The Flask server contains a **Python-based software-defined RAID 10 prototype** that implements core RAID 10 concepts including:

- Data striping
- Data mirroring
- Drive failure detection
- Degraded operation
- Read failover
- Drive rebuild and resynchronization
- SHA-256 integrity verification
- Drive health monitoring
- Read optimization

Sensor measurements are simultaneously stored in **InfluxDB** and visualized through a **Grafana dashboard**.

---

## 🏗️ System Architecture

```text
                         ┌──────────────────────┐
                         │      DHT11 Sensor     │
                         │ Temperature / Humidity│
                         └──────────┬───────────┘
                                    │
                         ┌──────────▼───────────┐
                         │    HC-SR04 Sensor    │
                         │      Distance        │
                         └──────────┬───────────┘
                                    │
                                    ▼
                         ┌──────────────────────┐
                         │ Soil AO / MQ2 DO     │
                         └──────────┬───────────┘
                                    ▼
                         ┌──────────────────────┐
                         │  NodeMCU ESP8266     │
                         │                      │
                         │ Sensor Acquisition   │
                         │ Wi-Fi Communication  │
                         └──────────┬───────────┘
                                    │
                              HTTP POST / JSON
                                    │
                                    ▼
                         ┌──────────────────────┐
                         │    Flask Server      │
                         │      Windows 11      │
                         └──────────┬───────────┘
                                    │
                    ┌───────────────┴────────────────┐
                    │                                │
                    ▼                                ▼
        ┌──────────────────────┐          ┌──────────────────────┐
        │ Software-Defined     │          │      InfluxDB        │
        │       RAID 10        │          │  Time-Series Storage │
        └──────────┬───────────┘          └──────────┬───────────┘
                   │                                 │
          ┌────────┴────────┐                        │
          │                 │                        │
          ▼                 ▼                        │
      ┌───────┐         ┌───────┐                    │
      │ D ↔ E │         │ F ↔ G │                    │
      │Mirror │         │Mirror │                    │
      │ Pair 1│         │ Pair 2│                    │
      └───────┘         └───────┘                    │
                                                    │
                                                    ▼
                                          ┌──────────────────────┐
                                          │       Grafana        │
                                          │  Real-Time Dashboard │
                                          └──────────────────────┘
```

---

The NodeMCU also drives a 16×2 I2C LCD and polls Flask for RAID status. The two backend writes are sequential, not transactional.

## 🔄 Data Flow

```text
Sensors
   │
   ▼
NodeMCU ESP8266
   │
   │ Wi-Fi
   ▼
HTTP POST Request
   │
   ▼
Flask Server
   │
   ├──────────────► Python Software-Defined RAID 10
   │                         │
   │                         ├── Striping
   │                         ├── Mirroring
   │                         ├── Failure Detection
   │                         ├── Degraded Mode
   │                         ├── Failover
   │                         ├── Rebuild
   │                         └── Integrity Verification
   │
   └──────────────► InfluxDB
                            │
                            ▼
                          Grafana
```

---

# 🔧 Hardware Used

| Component | Purpose |
|---|---|
| **NodeMCU ESP8266** | IoT controller and Wi-Fi communication |
| **DHT11** | Temperature and humidity measurement |
| **HC-SR04** | Distance measurement |
| **Soil Moisture Sensor** | Raw analog soil moisture measurement |
| **MQ2** | Digital smoke/gas indication |
| **16×2 I2C LCD** | Sensor readings and RAID status |
| **USB Hub** | Connect four independent USB drives |
| **4 USB Storage Drives** | RAID 10 prototype storage |
| **Windows 11 Laptop** | Server and RAID prototype host |

---

## Hardware connections

| Component | Signal | NodeMCU |
|---|---|---|
| DHT11 | DATA | D7 |
| HC-SR04 | TRIG / ECHO | D5 / D6 |
| Soil sensor | AO | A0 |
| MQ2 | DO | D0 |
| LCD 0x27 | SDA / SCL | D2 / D1 |

Use common ground, verified supply voltages and suitable level conversion for 5 V signals. Do not reproduce the original unprotected ECHO connection.


---

# 💻 Software & Technologies

| Technology | Role |
|---|---|
| **Python** | RAID engine and backend logic |
| **Flask** | REST API server |
| **Arduino IDE** | NodeMCU programming |
| **InfluxDB** | Time-series sensor storage |
| **Grafana** | Real-time visualization |
| **HTTP / JSON** | NodeMCU-server communication |
| **Windows 11** | Prototype host operating system |
| **SHA-256** | Data integrity verification |

---

# 💾 RAID 10 Configuration

The prototype uses four physical storage drives organized into two mirror pairs.

```text
                 SOFTWARE-DEFINED RAID 10

                       RAID 10
                          │
             ┌────────────┴────────────┐
             │                         │
             ▼                         ▼
       Mirror Pair 1             Mirror Pair 2
          D ↔ E                     F ↔ G
             │                         │
             └────────────┬────────────┘
                          │
                       Striping
```

### Stripe Distribution

```text
Stripe 0  →  D + E
Stripe 1  →  F + G
Stripe 2  →  D + E
Stripe 3  →  F + G
Stripe 4  →  D + E
Stripe 5  →  F + G
```

Each stripe is mirrored across both members of its respective mirror pair.

---

# ⚙️ RAID Features

## 1. Data Striping

Logical data is distributed between the two mirror pairs.

```text
Stripe 0 → D/E
Stripe 1 → F/G
Stripe 2 → D/E
Stripe 3 → F/G
```

This provides the striping behavior associated with RAID 0.

---

## 2. Data Mirroring

Each stripe is written to both drives in its mirror pair.

```text
        D
        │
        │ Mirror
        ▼
        E
```

Similarly:

```text
        F
        │
        │ Mirror
        ▼
        G
```

This provides redundancy similar to RAID 1.

---

## 3. Drive Failure Detection

The system monitors the configured storage drives.

Possible drive states:

```text
ONLINE
OFFLINE
```

Possible RAID states:

```text
HEALTHY
DEGRADED
FAILED
```

---

## 4. Degraded Mode

If one drive in a mirror pair becomes unavailable, the surviving drive continues serving the data.

Example:

```text
D → OFFLINE
E → ONLINE

F → ONLINE
G → ONLINE

RAID → DEGRADED
```

The system can continue receiving and storing sensor data.

---

## 5. Read Failover

The standalone optimized reader measures both mirror members sequentially and selects the faster measured read. This does not establish an end-to-end speed improvement.

Historical example test (earlier prototype):

```text
D latency = 0.3042 ms
E latency = 0.0586 ms

Selected drive = E
```

If the selected drive becomes unavailable, the other mirror member can be used.

---

## 6. Rebuild & Resynchronization

When a failed drive becomes available again, missing data can be rebuilt from its surviving mirror member.

```text
Before Failure

D  <──────────>  E


D becomes unavailable

D  OFFLINE
E  ONLINE


After D is restored

E  ────────────► D
      Rebuild
```

The automatic monitor polls at a configured two-second interval and copies all regular files from the surviving partner, verifying source and target hashes. REBUILDING describes the recovery process, not an API status. HEALTHY only means configured directories exist.

---

## 7. SHA-256 Integrity Verification

SHA-256 checksums are used to verify rebuilt data.

```text
Source File
     │
     ▼
SHA-256 Checksum
     │
     ▼
Target File
     │
     ▼
SHA-256 Checksum
     │
     ▼
Compare
     │
 ┌───┴────┐
 │        │
Match   Mismatch
 │        │
 ▼        ▼
Valid   Failed
```

A rebuild is considered successful only when the source and target checksums match.

---

## 8. Drive Health Monitoring

The system continuously checks drive availability and determines the overall RAID state.

Example:

```text
D : ONLINE
E : ONLINE
F : ONLINE
G : ONLINE

RAID : HEALTHY
```

After a drive failure:

```text
D : OFFLINE
E : ONLINE
F : ONLINE
G : ONLINE

RAID : DEGRADED
```

---

## 9. Record-level striping and metadata

Odd-numbered JSON records are stored on D/E; even-numbered records on F/G. Generic binary files use 1 MiB chunks. Each record is indexed by SHA-256 and byte size in local metadata. The monitor and Flask writer share a lock.

---

# 📡 IoT Communication

The NodeMCU sends sensor readings to the Flask server in JSON format.

Example:

```json
{
  "temperature": 27.20,
  "humidity": 77.60,
  "distance": 36.31,
  "soil_moisture": 1021,
  "mq2": 1
}
```

The request is sent using:

```text
HTTP POST
```

API endpoint:

```text
POST /sensor-data
```

---

# 🖥️ Flask Backend

The Flask server acts as the central backend of the system.

### Main Responsibilities

- Receive sensor data
- Check incoming JSON for required fields (no strict type/range validation)
- Store sensor data in InfluxDB
- Store sensor records through the RAID engine
- Monitor drive health
- Determine RAID status
- Return system status

### API Endpoints

| Endpoint | Method | Purpose |
|---|---|---|
| `/` | GET | Server information |
| `/sensor-data` | POST | Receive sensor data |
| `/raid-status` | GET | Get RAID and drive status |

---

# 📊 InfluxDB

InfluxDB is used as the time-series database.

The following values are stored:

- Temperature
- Humidity
- Distance
- Soil moisture (raw ADC)
- MQ2 (0 detected, 1 not detected)

Measurement:

```text
sensor_data
```

Example fields:

```text
temperature
humidity
distance
soil_moisture
mq2
```

InfluxDB acts as the data source for Grafana.

---

# 📈 Grafana Dashboard

The project includes a Grafana dashboard named:

```text
IoT RAID10
```

The dashboard provides real-time visualization of:

### 🌡️ Temperature

Unit:

```text
°C
```

### 💧 Humidity

Unit:

```text
%
```

### 🌱 Soil Moisture

Raw ADC reading, not a calibrated percentage.

### 🔥 MQ2 Smoke/Gas

Digital active-low indication, not a calibrated gas concentration.

### 📏 Distance

Unit:

```text
cm
```

```text
              IoT RAID10

     ┌────────────────────────────────────┐
     │          Temperature               │
     │             27.20 °C               │
     │             ─────────               │
     └────────────────────────────────────┘

     ┌────────────────────────────────────┐
     │             Humidity               │
     │              77.60 %               │
     │             ─────────               │
     └────────────────────────────────────┘

     ┌────────────────────────────────────┐
     │             Distance               │
     │             36.31 cm               │
     │             ─────────               │
     └────────────────────────────────────┘
```

---

# 🧪 Live System Test

The complete physical system was tested using the NodeMCU and connected sensors. The following earlier three-field example is retained as historical evidence; the current firmware sends five fields.

### Example Live Reading

| Parameter | Value |
|---|---:|
| Temperature | **27.20 °C** |
| Humidity | **77.60 %** |
| Distance | **36.31 cm** |
| HTTP Response | **200** |
| InfluxDB | **Success** |
| RAID Status | **HEALTHY** |
| Mirror Pair | **F + G** |
| Successful Drives | **F, G** |
| Transmission Interval | **5 seconds** |

### NodeMCU Output

```text
Temperature: 27.20 °C
Humidity: 77.60 %
Distance: 36.31 cm

Sending JSON:
{"temperature":27.20,"humidity":77.60,"distance":36.31}

HTTP Response Code: 200
Server Response: success
```

---

# 🚨 RAID Failure Test

A physical drive failure test was performed by temporarily disconnecting the **D drive**.

### Before Failure

```text
D : ONLINE
E : ONLINE
F : ONLINE
G : ONLINE

RAID : HEALTHY
```

### After Disconnecting D

```text
D : OFFLINE
E : ONLINE
F : ONLINE
G : ONLINE

RAID : DEGRADED
```

Despite the drive failure:

- NodeMCU continued transmitting data
- Flask server remained operational
- HTTP requests continued returning `200`
- The surviving mirror drive E remained available
- Other RAID operations continued

This successfully demonstrated **fault-tolerant degraded operation**.

---

# 🔄 Recovery & Rebuild Test

After reconnecting the failed D drive, the rebuild process was executed.

```text
Drive Failure
      │
      ▼
DEGRADED State
      │
      ▼
Drive Reconnected
      │
      ▼
REBUILDING
      │
      ▼
Data Resynchronization
      │
      ▼
SHA-256 Verification
      │
      ▼
REBUILD COMPLETED
      │
      ▼
HEALTHY
```

### Result

| Verified recovery snapshot (26 November 2026) | Result |
|---|---:|
| Unique records | 1,546 |
| Physical mirrored copies | 3,092 |
| Files per drive | 773 |
| Pre-failure records preserved | 1,453 |
| Missing, unexpected, checksum or size errors | 0 |

A separate 5 MiB binary reconstruction test passed SHA-256 verification. The exact number of files missing before rebuild was not captured. These results do not establish that all sensor samples or InfluxDB points were preserved.


```text
Automatic rebuild completed successfully.
Rebuild integrity verification passed successfully.
```

Therefore, the complete recovery cycle was successfully demonstrated:

```text
FAILURE
   ↓
DEGRADED
   ↓
RECOVERY
   ↓
REBUILD
   ↓
INTEGRITY VERIFICATION
   ↓
HEALTHY
```

---

# 🧪 Testing

The project includes 19 standalone scripts for different RAID operations; five are empty placeholders (test_writer, test_latency, test_degraded_multiple, test_multi_rebuild, test_rebuild_integrity). The table describes prototype capabilities, not a passing automated test suite.

```text
tests/
│
├── test_stripe.py
├── test_degraded_mode.py
├── test_raid10_write.py
├── test_drives.py
├── test_metadata.py
├── test_raid_write.py
├── test_raid_read.py
├── test_failover.py
├── test_health.py
├── test_rebuild.py
├── test_checksum.py
├── test_writer.py
├── test_degraded_write.py
├── test_degraded_multiple.py
├── test_multi_rebuild.py
├── test_rebuild_integrity.py
├── test_auto_rebuild.py
├── test_latency.py
└── test_optimized_read.py
```

### Tested Capabilities

| Feature | Tested |
|---|:---:|
| Drive Detection | ✅ |
| RAID Metadata | ✅ |
| Striping | ✅ |
| Mirroring | ✅ |
| RAID Read | ✅ |
| Read Failover | ✅ |
| Drive Health | ✅ |
| Degraded Mode | ✅ |
| Degraded Writes | ✅ |
| Rebuild | ✅ |
| Automatic Rebuild | ✅ |
| SHA-256 Verification | ✅ |
| Read Optimization | ✅ |

---

# 📁 Project Structure

```text
IoT_RAID/
│
├── app.py
├── influx.py
├── requirements.txt
├── .env.example
├── README.md
├── AGENTS.md
├── .gitignore
│
├── raid/
│   ├── __init__.py
│   ├── config.py
│   ├── metadata.py
│   ├── drive.py
│   ├── stripe.py
│   ├── mirror.py
│   ├── writer.py
│   ├── reader.py
│   ├── checksum.py
│   ├── health.py
│   ├── rebuild.py
│   ├── rebuild_manager.py
│   ├── monitor.py
│   └── status.py
│
├── tests/
│   ├── test_stripe.py
├── test_degraded_mode.py
├── test_raid10_write.py
├── test_drives.py
│   ├── test_metadata.py
│   ├── test_raid_write.py
│   ├── test_raid_read.py
│   ├── test_failover.py
│   ├── test_health.py
│   ├── test_rebuild.py
│   ├── test_checksum.py
│   ├── test_writer.py
│   ├── test_degraded_write.py
│   ├── test_degraded_multiple.py
│   ├── test_multi_rebuild.py
│   ├── test_rebuild_integrity.py
│   ├── test_auto_rebuild.py
│   ├── test_latency.py
│   └── test_optimized_read.py
│
├── docs/
│   ├── 09_SOURCE_CODE_REFERENCE.md
│   ├── 10_API_DOCUMENTATION.md
│   ├── 18_REPRODUCTION_GUIDE.md
│   └── openapi.yaml
├── examples/
├── grafana/
│   └── iot_raid10_dashboard.json
└── espcode/
    └── nodemcu_sensors/led/led.ino
```

---

# 📝 Implementation Note

The original/reference architecture of the project was designed around:

```text
ESP32
   ↓
Raspberry Pi
   ↓
Linux mdadm RAID 10
   ↓
InfluxDB
   ↓
Grafana
```

The current working prototype uses:

```text
NodeMCU ESP8266
   ↓
Windows 11 Laptop
   ↓
Python Software-Defined RAID 10
   ↓
InfluxDB
   ↓
Grafana
```

The change was made because a Raspberry Pi/Linux environment was not available within the project's hardware and budget constraints.

The current implementation is therefore an **application-level/software-defined RAID 10 prototype**, not a kernel-level `mdadm` RAID implementation.

The prototype reproduces the important RAID 10 behaviors required for demonstrating:

- Striping
- Mirroring
- Redundancy
- Fault detection
- Degraded operation
- Read failover
- Rebuild
- Resynchronization
- Data integrity verification

---

# 💽 Storage Configuration

The four physical drives currently used are approximately:

| Drive | Capacity | Filesystem |
|---|---:|---|
| D | 8 GB nominal | FAT32 |
| E | 8 GB nominal | FAT32 |
| F | 8 GB nominal | FAT32 |
| G | 8 GB nominal | FAT32 |

### RAID Pairing

```text
Mirror Pair 1
D ↔ E

Mirror Pair 2
F ↔ G
```

Because the drives have unequal capacities, the smallest usable member limits the effective capacity of each mirror pair.

The current implementation is primarily intended to demonstrate **RAID functionality, redundancy, failure handling, recovery, and integrity verification**, rather than maximum storage utilization.

---

# 🔐 Security

Sensitive configuration values are stored in `.env`.

Example:

```text
INFLUXDB_URL=http://localhost:8086
INFLUXDB_TOKEN=<your-token>
INFLUXDB_ORG=IoT-Storage
INFLUXDB_BUCKET=iot_raid10_sensor_data
```

The `.env` file is excluded from Git using `.gitignore`.

> Never commit API tokens, passwords, or other secrets to the repository.

---

# 📋 Tested software versions

Windows 11, Python 3.14.8, Flask 3.1.3, influxdb-client 1.50.0, python-dotenv 1.2.4, requests 2.34.2, Arduino IDE 2.3.11, ESP8266 core 3.1.2, InfluxDB 2.9.1 and Grafana 13.2.3.

# 🚀 Installation

## 1. Clone the Repository

```bash
git clone https://github.com/Shrestha-Gupta/IoT-RAID-10.git
cd IoT-RAID-10
```

## 2. Install Dependencies

```bash
py -3.14 -m pip install -r requirements.txt
```

Main dependencies:

```text
Flask
influxdb-client
python-dotenv
```

## 3. Configure InfluxDB

Start InfluxDB locally.

Default address:

```text
http://localhost:8086
```

Create:

```text
Organization: IoT-Storage
Bucket: iot_raid10_sensor_data
```

Copy .env.example to .env and configure the required credentials locally. Verify four distinct USB disks with Get-Disk and Get-Partition. Configure raid/config.py and create IoTRAID_TEST directories only on verified empty test storage. Never format disks or reset live metadata.

---

# ▶️ Running the System

## Start InfluxDB

Start the local InfluxDB server and verify:

```text
http://localhost:8086
```

## Start Flask

From the project directory:

```bash
py -3.14 -u -B app.py
```

The server listens on:

```text
http://0.0.0.0:5000
```

## Start NodeMCU

Open the final sketch at espcode/nodemcu_sensors/led/led.ino. Select NodeMCU 1.0 (ESP-12E Module), upload and serial speed 115200, install DHT and LiquidCrystal_I2C libraries, and validate voltage levels before upload. Use the same 2.4 GHz network and actual laptop IPv4 address. Keep the firewall enabled.

Configure the Wi-Fi and server address:

```cpp
// Configure WIFI_SSID and WIFI_PASSWORD in the final sketch.
// Replace YOUR_SERVER_IP in both /sensor-data and /raid-status URLs.
```

Open the Serial Monitor and verify sensor readings.

## Open Grafana

```text
http://localhost:3000
```

Open the:

```text
IoT RAID10
```

dashboard. Configure Flux datasource for organization IoT-Storage and bucket iot_raid10_sensor_data; import the saved dashboard and remap its datasource UID. The five panels use 10-second mean aggregation over the last hour; enable 5s refresh if desired.

---

# 🧰 Useful Test Commands

Run tests from the project directory only with isolated disposable storage and metadata. Some tests overwrite metadata or files. Never run them on live data.

### RAID Write

```bash
py -3.14 -m tests.test_raid_write
```

### RAID Health

```bash
py -3.14 -m tests.test_health
```

### Failover

```bash
py -3.14 -m tests.test_failover
```

### Automatic Rebuild

```bash
py -3.14 -m tests.test_auto_rebuild
```

### Rebuild Integrity

```bash
# Empty placeholder: independent checksum verification is required
```

### Optimized Read

```bash
py -3.14 -m tests.test_optimized_read
```

---

# ✅ Current System Status

| Component | Status |
|---|:---:|
| NodeMCU ESP8266 | ✅ Working |
| DHT11 | ✅ Working |
| HC-SR04 | ✅ Working |
| Flask Server | ✅ Working |
| Python RAID 10 | ✅ Working |
| RAID Striping | ✅ Tested |
| RAID Mirroring | ✅ Tested |
| Failure Detection | ✅ Tested |
| Degraded Mode | ✅ Tested |
| Read Failover | ✅ Tested |
| Automatic Rebuild | ✅ Tested |
| SHA-256 Verification | ✅ Tested |
| InfluxDB | ✅ Working |
| Grafana | ✅ Working |
| Real-Time Dashboard | ✅ Working |

---

# ⚠️ Current Limitations

### 1. Application-Level RAID

The current RAID implementation operates at the application/file level.

It is not a kernel-level block-device RAID implementation such as Linux `mdadm`.

### 2. Windows-Based Prototype

The current implementation runs on Windows 11 instead of the Raspberry Pi/Linux reference architecture.

### 3. USB Storage

The prototype depends on physically connected USB storage devices.

### 4. Unequal Drive Capacities

The nominal 8 GB drives have slightly different actual capacities. Balanced usable capacity is limited by the smaller members; approximately 14.96 GiB before application overhead in the tested setup.

### 5. Laptop Dependency

The current prototype requires the Windows laptop to remain powered and connected.

### 6. Network Dependency

NodeMCU requires network connectivity to communicate with the Flask server.

### 7. Prototype Scalability

Further optimization is required before using the system as a large-scale production storage platform.

---

### 8. Reliability and safety boundaries

Metadata is a single non-atomic JSON file. RAID and InfluxDB writes are not transactional; missing database points after downtime require backfill. No authentication, TLS, strict input validation or persistent rebuild retry. Electrical safety and sensor calibration remain pending. The original HC-SR04 ECHO connection lacked a divider; do not reproduce it. Fresh-clone file completeness passed, but full reproduction on new hardware remains untested.

---

# 🔮 Future Scope

## Hardware & Storage

- Raspberry Pi deployment
- Linux-based implementation
- `mdadm` RAID 10 integration
- Equal-capacity storage drives
- Higher-capacity storage
- Dedicated NAS-style hardware

## Monitoring

- Dedicated RAID monitoring dashboard
- Storage usage monitoring
- Rebuild progress monitoring
- Drive health visualization
- Performance monitoring
- Automatic alerts

## Security

- User authentication
- Role-based access
- Encryption
- Secure communication
- Access logging

## IoT Expansion

- Calibrated soil moisture and gas sensing
- Water level
- Air quality
- Light intensity
- Pressure
- Additional environmental sensors

## Intelligence

- Sensor anomaly detection
- Predictive maintenance
- Drive failure prediction
- AI/ML-based analysis

## Connectivity

- Cloud synchronization
- Mobile application
- Remote monitoring
- Notification services

---

# 📚 Research Contribution

The project combines multiple technologies into a unified IoT storage architecture:

```text
┌───────────────────────────────┐
│       IoT Data Collection     │
└───────────────┬───────────────┘
                │
                ▼
┌───────────────────────────────┐
│     NodeMCU ESP8266           │
└───────────────┬───────────────┘
                │
                ▼
┌───────────────────────────────┐
│       Flask Backend           │
└───────────────┬───────────────┘
                │
                ▼
┌───────────────────────────────┐
│  Software-Defined RAID 10     │
│                               │
│ Striping + Mirroring          │
│ Failover + Rebuild            │
│ Integrity + Health Monitoring │
└───────────────┬───────────────┘
                │
                ▼
┌───────────────────────────────┐
│          InfluxDB             │
└───────────────┬───────────────┘
                │
                ▼
┌───────────────────────────────┐
│           Grafana             │
│      Real-Time Monitoring     │
└───────────────────────────────┘
```

---

# 🏁 Conclusion

The developed prototype demonstrates an IoT-based data storage system combining:

- NodeMCU ESP8266
- Environmental sensors
- Flask backend
- Python software-defined RAID 10
- InfluxDB
- Grafana
- SHA-256 integrity verification

The system successfully demonstrates:

```text
Sensor Data Collection
        ↓
Wi-Fi Transmission
        ↓
Flask Processing
        ↓
RAID 10 Storage
        ↓
InfluxDB
        ↓
Grafana Visualization
```

The RAID implementation successfully demonstrates:

```text
Striping
   ↓
Mirroring
   ↓
Failure Detection
   ↓
Degraded Operation
   ↓
Read Failover
   ↓
Drive Recovery
   ↓
Automatic Rebuild
   ↓
SHA-256 Verification
   ↓
Healthy RAID
```

The physical drive failure test demonstrated that sensor data processing continues even when one RAID drive becomes unavailable.

After reconnecting the failed drive, the rebuild process successfully restored the missing data and passed integrity verification.

The project therefore provides a functional proof-of-concept for **reliable, redundant, fault-tolerant local IoT data storage with real-time monitoring**.

---

# 🔗 Documentation & References

| Resource | Link |
|---|---|
| Reproduction guide | [Open](docs/18_REPRODUCTION_GUIDE.md) |
| API reference | [Open](docs/10_API_DOCUMENTATION.md) |
| OpenAPI specification | [Open](docs/openapi.yaml) |
| Source reference | [Open](docs/09_SOURCE_CODE_REFERENCE.md) |
| Firmware | [Open](espcode/nodemcu_sensors/led/led.ino) |
| Grafana dashboard | [Open](grafana/iot_raid10_dashboard.json) |
| Sensor request | [Open](examples/sensor_request.json) |
| Healthy response | [Open](examples/raid_healthy.json) |
| Degraded response | [Open](examples/raid_degraded.json) |
| Illustrative success response | [Open](examples/sensor_success_illustrative.json) |
| AI instructions | [Open](AGENTS.md) |
| Environment template | [Open](.env.example) |

---

# 🔗 Repository

**GitHub:**  
https://github.com/Shrestha-Gupta/IoT-RAID-10

---

<p align="center">
  <b>IoT Data • Reliable Storage • RAID 10 • Real-Time Monitoring</b>
</p>

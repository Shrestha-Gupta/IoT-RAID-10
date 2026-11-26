# REST API reference

Source: restored `app.py` and `influx.py`. Base URL on server: `http://localhost:5000`; device reference LAN URL `http://10.116.132.227:5000` (example from actual setup, replace after network changes). Flask binds 0.0.0.0:5000, debug off. No authentication or TLS; trusted isolated LAN only. The monitor starts only when app.py is executed directly.

## GET /
Returns HTTP 200, plain string `IoT Storage Server Running` (Flask default text/html). Does not prove database or disk health.

## GET /raid-status
Returns HTTP 200 JSON even for DEGRADED or FAILED. Keys: `drive_status` (D/E/F/G mapped to ONLINE/OFFLINE), `failed_drives` (list), `status` (HEALTHY, DEGRADED, FAILED). HEALTHY means all configured directories exist; DEGRADED means at least one missing but each pair has a surviving member; FAILED means both members of a pair missing. Does not verify checksums, disk identity, database health or rebuild completion. See examples/raid_healthy.json and examples/raid_degraded.json.

## POST /sensor-data
Content-Type: application/json. All five keys required. Recommended client contract:

| Field | JSON type | Meaning | Influx type |
|---|---|---|---|
| temperature | number | Celsius | float |
| humidity | number | Relative humidity percent | float |
| distance | number | cm; -1 on ultrasonic timeout | float |
| soil_moisture | integer | raw ADC, not percent | integer |
| mq2 | integer | 0 detected, 1 not detected (module logic) | integer |

Server only checks presence and truthiness of the payload, not these types/ranges. Extra keys ignored. Timestamp supplied by client ignored; server assigns offset-aware local ISO 8601 at second precision. Sensor values are written as supplied to RAID JSON, then converted for InfluxDB. A conversion error can occur after RAID commit.

### Example request
```json
{"temperature":23.8,"humidity":65.9,"distance":254.81,"soil_moisture":1021,"mq2":1}
```
Values reflect reference readings; example response timestamp and filename are illustrative, not a captured response.

### Success (200)
```json
{"status":"success","message":"Sensor data stored in RAID 10 and InfluxDB","timestamp":"2026-11-26T22:30:00+05:30","raid_file":"sensor_record_001547.json","mirror_pair":["D","E"]}
```
Odd records go to D/E, even to F/G. A surviving member is sufficient for RAID append success. HTTP 200 does not guarantee both mirrors were written or all drives healthy. InfluxDB writes measurement `sensor_data` synchronously after RAID write; no rollback.

### Errors
| HTTP | Response / condition | Implication |
|---|---|---|
| 400 | `{"status":"error","message":"No JSON data received"}` | Falsy parsed JSON |
| 400 | `{"status":"error","message":"Missing field: humidity"}` | First missing required key (example) |
| 400 | Flask-generated error | Malformed JSON |
| 415 | Flask-generated error | Unsupported content type |
| 405 | Flask-generated error | Unsupported HTTP method |
| 500 | `{"status":"error","message":"RAID write failed","error":"..."}` | RAID exception; partial files possible |
| 500 | `{"status":"error","message":"InfluxDB write failed","error":"..."}` | RAID already appended; database write failed or outcome uncertain |
| 500 | Flask-generated error | Unexpected exception, including some invalid JSON shapes |

Framework-generated errors need not be JSON. Error strings vary by environment. No automatic retry/backfill or deduplication. Do not blindly retry a failed POST: inspect RAID metadata and database first. Same-second points with identical measurement/tag set can collide in InfluxDB.

## PowerShell tests
Read-only:
```powershell
Invoke-RestMethod http://localhost:5000/
Invoke-RestMethod http://localhost:5000/raid-status | ConvertTo-Json -Depth 5
```
Write test (creates a real record in both stores; use a dedicated test setup, not live data):
```powershell
$body = @{temperature=23.8;humidity=65.9;distance=254.81;soil_moisture=1021;mq2=1} | ConvertTo-Json
Invoke-RestMethod -Uri http://localhost:5000/sensor-data -Method Post -ContentType 'application/json' -Body $body
```
Negative tests (expected 400, no valid record):
```powershell
curl.exe -i -X POST http://localhost:5000/sensor-data -H 'Content-Type: application/json' -d '{}'
```
For missing humidity use a JSON file with the other four keys and `curl.exe -i -X POST http://localhost:5000/sensor-data -H 'Content-Type: application/json' --data-binary '@missing-humidity.json'`. GET `/sensor-data` should return 405. Do not deliberately stop the live database for a negative test without a backup and recovery plan.

## Verification
Check response, expected mirror files, metadata SHA-256 and byte size, then query InfluxDB at the exact timestamp. Grafana mean aggregation is not an exact record verification. See source reference for internal algorithms. OpenAPI describes intended numeric request contract; it is not runtime validation.

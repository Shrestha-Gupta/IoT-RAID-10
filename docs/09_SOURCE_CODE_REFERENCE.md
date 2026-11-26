# Source code reference — IoT RAID 10

Reference: working Python source archive supplied on 26 November 2026. This is an application-level RAID implementation, not an operating-system block device. All paths are relative to repository root unless stated. This reference describes existing behavior, not proposed fixes.

## Execution and dependency graph

`app.py` → `RAIDWriter`, `RAIDStatus`, `RAIDMonitor`, `influx.write_sensor_data`. Writer → mirror, stripe, checksum, metadata. Status → health. Monitor → health, checksum, configuration. Reader → mirror, checksum, metadata. Standalone rebuild manager → health, rebuilder. The standalone reader and rebuild manager are not invoked by the Flask endpoints.

Run from the repository root: `py -3.14 -u -B app.py`. Python 3.14.8 reference environment; pinned direct dependencies Flask 3.1.3, influxdb-client 1.50.0, python-dotenv 1.2.4, requests 2.34.2. The last is not imported by the production modules. Transitive versions are not locked.

## app.py

Global objects: Flask app, writer, status, shared threading.Lock, monitor configured for 2 seconds. Import constructs these objects; only direct execution starts the daemon monitor and Flask on 0.0.0.0:5000, debug disabled.

- `home()` — GET `/`; returns plain string `IoT Storage Server Running`.
- `raid_status_api()` — GET `/raid-status`; returns status dictionary as JSON, HTTP 200 even when degraded or failed.
- `sensor_data()` — POST `/sensor-data`; reads JSON, rejects falsy payload with 400 and missing required fields with 400. Required keys: temperature, humidity, distance, soil_moisture, mq2. Creates server-local offset-aware ISO timestamp at second precision. Stores six-key record under shared lock, then writes to InfluxDB outside lock. RAID exception returns 500 with message `RAID write failed`; Influx exception returns 500 with message `InfluxDB write failed`. Both include exception string. Success returns status, message, timestamp, raid_file, mirror_pair and HTTP 200. No authentication, schema/range validation, transactional rollback or idempotency. Flask may independently reject malformed JSON or unsupported content type.

## influx.py

Loads dotenv at import; reads INFLUXDB_URL, INFLUXDB_TOKEN, INFLUXDB_ORG, INFLUXDB_BUCKET. `write_sensor_data(temperature, humidity, distance, soil_moisture, mq2, timestamp=None)` constructs client and synchronous write API, writes measurement `sensor_data` with first three fields cast to float and last two to int; optional timestamp passed to Point.time; closes client after successful write. Returns None; exceptions propagate; close is not in finally. Direct execution writes a real dummy point (25.0,76.9,259.9,1024,0); do not run against production bucket casually. Same measurement/tag set and second timestamp can collide.

## raid/config.py

RAID_LEVEL=10; DRIVES maps D/E/F/G to `D:\IoTRAID_TEST` etc.; MIRROR_PAIRS=[('D','E'),('F','G')]; CHUNK_SIZE=1048576 bytes; METADATA_FILE=Path('raid_metadata.json'). Drive letters are machine-specific. Metadata path depends on current working directory. Never point configuration at unrelated storage.

## raid/drive.py — Drive

`__init__(drive_id,path)` stores identifier and Path. `exists()` and `is_directory()` return filesystem booleans; `is_available()` combines both; `status()` returns ONLINE/OFFLINE; `__repr__()` returns formatted identifier/path/status. No physical identity or writeability verification.

## raid/health.py — DriveHealth

`__init__()` references configured DRIVES. `check_drive(drive_id)` returns ONLINE if configured path exists and is directory, otherwise OFFLINE; unknown ID raises KeyError. `check_all()` returns ID-to-status dict. `failed_drives()` returns offline ID list. No SMART, filesystem integrity or USB identity check.

## raid/status.py — RAIDStatus

`__init__()` creates DriveHealth. `get_status()` returns status, drive_status and failed_drives. FAILED if any pair has both members offline; DEGRADED if any member offline otherwise; HEALTHY if all paths present. HEALTHY does not certify synchronization or checksum validity.

## raid/checksum.py — ChecksumManager

`calculate(data)` accepts bytes-like input, returns SHA-256 hexadecimal digest. `verify(data,expected_checksum)` returns equality boolean. No authentication or keyed integrity protection.

## raid/metadata.py — RAIDMetadata

`__init__(metadata_file=METADATA_FILE)` stores Path. `default_metadata()` returns raid_level, drives (string paths), mirror_pairs (lists), status INITIALIZING, checksums empty dict. `save(metadata)` overwrites JSON directly, UTF-8 indent 4; returns None. `load()` returns parsed object or None if absent; malformed JSON propagates. `initialize()` overwrites with defaults and returns them. Never initialize an existing live dataset: this resets numbering/checksums and may cause subsequent overwrites. No atomic save, redundancy or recovery journal. Status field is not continuously updated.

## raid/stripe.py — StripeManager

`__init__(chunk_size=CHUNK_SIZE)` stores size. `split_data(data)` returns slices of up to chunk_size bytes; empty data yields empty list. `get_drive_for_chunk(chunk_index,drives)` returns drives[index modulo length]; empty drives invalid. `create_stripe_map(data,drives)` returns list of chunk_index, drive, size dictionaries. This helper maps individual drive labels; production writer instead maps chunks to mirror pairs.

## raid/mirror.py — MirrorManager

`__init__()` copies configured paths. `get_mirror_pair(drive_id)` returns pair tuple or None. `get_available_members(pair)` returns IDs with existing directories. `write_to_pair(pair,filename,data)` writes bytes with wb (overwrite) independently to each member, returns ID-to-SUCCESS/OFFLINE/FAILED map; OSError becomes FAILED. `read_from_pair(pair,filename)` returns first readable (bytes,drive_id), or (None,None); no checksum check. File names are internal trusted inputs, not sanitized arbitrary user paths.

## raid/writer.py — RAIDWriter

`__init__()` creates mirror, stripe, checksum, metadata managers.

`write(filename,data)` splits bytes into 1 MiB chunks, selects pair by zero-based index modulo pair count, names each `<filename>.chunk<index>`, computes SHA-256, writes both copies, stores digest in metadata.checksums and returns list of chunk_index, mirror_pair, filename, size, checksum, result. Saves metadata even if both writes fail; caller must inspect results. No lock inside this method.

`append_sensor_record(record)` loads or initializes metadata, defaults sensor_record_count=0 and sensor_records={}. Next number=count+1; filename `sensor_record_000001.json` etc.; odd records D/E, even F/G. Serializes JSON indent 4 to UTF-8 bytes, hashes exact bytes, writes pair. Raises IOError if neither member succeeds; otherwise increments count, records record_number, mirror_pair (list), checksum, size, saves metadata. Returns record_number, filename, mirror_pair (tuple), checksum, result (per-drive map). One surviving write is sufficient. No rollback if metadata save fails. Flask supplies external lock.

## raid/reader.py — RAIDReader

`__init__()` creates mirror, checksum, metadata managers. `read(filename,chunk_count)` loads metadata, reads each numbered chunk from corresponding pair, requires stored digest, verifies digest, concatenates bytes; returns (bytes, list of chunk_index, mirror_pair, drive, size, checksum, checksum_verified). Raises IOError for absent metadata, unreadable chunk, missing digest or mismatch. Does not retry alternate mirror after checksum mismatch. Caller supplies chunk count. No sensor-record-specific reader endpoint.

`read_from_drive(drive_id,filename)` returns bytes or None on absent file/OSError. `failover_read(pair,filename)` returns first readable (bytes,drive) or (None,None). `optimized_read(pair,filename)` sequentially times reads on each available member using perf_counter, selects minimum measured latency, returns (bytes,drive,{drive:seconds}) or (None,None,{}). Neither helper verifies checksums. Reading both sequentially does not establish lower end-to-end latency.

## raid/rebuild.py — RAIDRebuilder

`__init__()` copies paths. `get_mirror_partner(drive_id)` returns partner ID or None. `rebuild_file(failed_drive,filename)` copies partner bytes to target using wb; returns False for unknown drive, missing source/target path or OSError, True on successful copy. No checksum verification. Not the live automatic monitor.

## raid/rebuild_manager.py — RAIDRebuildManager

`__init__()` creates health and rebuilder. `rebuild_drive(failed_drive,filenames)` returns filename-to-boolean results. `auto_rebuild(failed_drive,filenames)` returns WAITING with empty results if target offline; otherwise REBUILD_COMPLETE if all results true, REBUILD_PARTIAL otherwise, with drive and results. Empty list counts as complete. Requires explicit invocation and filenames; not used by Flask.

## raid/monitor.py — RAIDMonitor

`__init__(interval=2.0,io_lock=None)` creates health, checksum, Event, optional shared Lock, thread=None, initial status snapshot. `_mirror_partner(drive_id)` returns partner or None. `_raid_state(status)` returns FAILED/DEGRADED/HEALTHY. `_print_status(status)` prints fixed D/E/F/G status and aggregate state.

`_files_for_rebuild(source_drive)` returns top-level regular files or empty list. `_verify_sha256(source_file,target_file)` returns hash equality, False on read OSError. `_rebuild_drive(failed_drive)` resolves partner, checks paths, lists files before lock, then copies every source file to target under lock, verifies source vs target SHA-256, prints per-file latency in milliseconds and totals; returns None. No metadata-based source validation, deletion of extras, persistent retry or generation tracking. Empty source can report complete. Timing includes loop and lock wait, excludes initial enumeration. Do not reconnect both members of a failed pair without establishing authoritative source.

`_measure_drive_latency(drive_id)` chooses newest file by mtime, times read, returns milliseconds or None for unavailable/empty/read failure. `print_latency(status)` prints measurements and minimum per pair; unmeasured members labeled OFFLINE even if directory exists. `check_once()` detects ONLINE→OFFLINE and OFFLINE→ONLINE transitions, logs failure (hardcoded DEGRADED label), invokes rebuild on recovery, prints latency, updates snapshot. `run()` prints initial state, waits interval and repeats, logs exceptions. `start()` starts daemon thread unless already alive. `stop()` sets event and joins up to two seconds; does not interrupt active copy. Actual poll period includes work duration. Restarting loses transition history. Pause ingestion before reconnection to avoid file-list race; keep Flask running. Verify all metadata hashes independently after rebuild.

## raid/__init__.py

Empty package marker.

## Tests and safe execution

The 19 test files are standalone scripts, not a comprehensive automated test suite. Run from root with `py -3.14 -m tests.test_checksum` (namespace package) or equivalent. Use isolated disposable storage and metadata for any write/rebuild test; never run metadata initialization against live data. Most scripts print PASS/FAIL rather than assert or set failure exit codes.

| Script | Behavior / prerequisite |
|---|---|
| test_checksum | Hash fixed bytes and detect modified bytes; no disk writes |
| test_stripe | 10-byte chunks of alphabet; expected D,E,D; no disk writes |
| test_drives | Print configured path availability |
| test_health | All drives online expected |
| test_metadata | Initializes/overwrites metadata and reloads it; destructive to existing metadata |
| test_raid_write | Writes mirror_test.txt to D/E |
| test_raid10_write | Writes alphabet to sensor_data.chunk0 in D/E; updates metadata |
| test_raid_read | Reads previous alphabet chunk with metadata checksum |
| test_failover | Reads alphabet chunk from first available D/E member |
| test_optimized_read | Times both alphabet copies, checks data and selected member |
| test_degraded_mode | Expects only D offline |
| test_degraded_write | Writes degraded_sensor_data.chunk0 with D offline, E success |
| test_rebuild | Copies degraded_sensor_data.chunk0 from E to D |
| test_auto_rebuild | Explicitly invokes standalone manager for same file |
| test_degraded_multiple, test_latency, test_multi_rebuild, test_rebuild_integrity, test_writer | Empty placeholders; no tests implemented |

## Verification boundary

Source inspection and syntax parsing are not a fresh hardware reproduction test. Previously observed post-rebuild verification: 1546 metadata records, 3092 matching physical copies, 1453 original backup records unchanged, zero integrity errors. This does not prove no sensor samples were missed or no InfluxDB entries were lost. Exact pre-rebuild missing-file count and initial transition log remain unconfirmed. Electrical validation, sensor calibration, fresh clone test and database backfill remain pending.

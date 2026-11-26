# AGENTS.md

## Project instructions for AI coding assistants

Read README.md and the following files before modifying code:
- docs/18_REPRODUCTION_GUIDE.md
- docs/09_SOURCE_CODE_REFERENCE.md
- docs/10_API_DOCUMENTATION.md
- docs/openapi.yaml

The actual implementation uses Windows, NodeMCU ESP8266,
four USB drives, Flask, application-level RAID 10,
InfluxDB and Grafana.

Do not substitute Raspberry Pi, ESP32, Linux mdadm or
Windows Storage Spaces for the implemented architecture.

Preserve the five sensor fields and current API contract.
Treat raid/config.py as the source of storage configuration.
Verify physical drive identity before storage operations.

Never commit real credentials, .env, live RAID metadata,
sensor archives, database backups or configured firmware.

Do not format disks or run destructive tests on live data.
Do not assume HEALTHY status proves checksum integrity.
Document observed results separately from expected results.

For reproduction, follow the guide sequentially and verify
each subsystem before proceeding. Report unresolved errors
rather than claiming successful reproduction.

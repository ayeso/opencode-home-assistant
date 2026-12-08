---
name: ha-diagnostics
description: >-
  Diagnose Home Assistant errors, inspect automation execution traces (`ha-api trace`),
  lint YAML & fuzzy-check broken entity references (`ha-api lint`), hunt unavailable
  entities, and audit SQLite recorder bloat. Activate when debugging issues or running health checks.
---

# Home Assistant Diagnostics, Trace Debugging & Health Audit Skill

## 1. Debugging "Why Didn't My Automation Run?" (`ha-api trace`)
Never guess why an automation failed or didn't trigger — inspect its real Home Assistant execution trace over WebSocket!
```bash
# List recent execution runs across all automations:
ha-api trace

# Inspect full step-by-step trace, condition evaluations, and errors for one automation:
ha-api trace automation.living_room_motion
```
Look at:
- `script_execution`: `"finished"` (ran completely), `"failed_conditions"` (blocked by a `conditions:` check), `"aborted"` / `"error"`.
- `steps`: Shows which `condition/0` returned `"result": false` or which action threw an error!

## 2. Semantic YAML + Broken Entity Reference Audit (`ha-api lint`)
Scan `automations.yaml`, `scripts.yaml`, `scenes.yaml`, or packages for stale/renamed `entity_id`s and legacy schema mistakes:
```bash
ha-api lint /homeassistant/automations.yaml
ha-api lint /homeassistant/scripts.yaml
ha-api check
```

## 3. Targeted Integration & Error Log Inspection
```bash
# Full automated health report:
/root/.config/opencode/skills/ha-diagnostics/scripts/ha_health_report.sh

# Filter recent Core errors by integration (e.g. zha, mqtt, esphome, tuya, zwave_js):
ha-api logs --tail 50 | grep -i "<integration>"
ha-api logs --tail 30 --level error
```

## 4. Offline / Unavailable Entities & Recorder DB Bloat
```bash
# List all unavailable/unknown entities (excluding stateless button/event entities):
awk -F'\t' '($2 == "unavailable" || $2 == "unknown") && $1 !~ /^(button|input_button|event|scene)\./ { printf "%-42s %-12s %s\n", $1, $2, $3 }' /tmp/ha_entity_cache.tsv

# Audit home-assistant_v2.db size and chattiest sensors slowing down history graphs:
ls -lh /homeassistant/home-assistant_v2.db* 2>/dev/null
sqlite3 -readonly /homeassistant/home-assistant_v2.db \
  "SELECT sm.entity_id, COUNT(*) AS rows FROM states s JOIN states_meta sm ON s.metadata_id = sm.metadata_id GROUP BY s.metadata_id ORDER BY rows DESC LIMIT 15;" 2>/dev/null || true
```
If noisy power/uptime sensors are bloating the DB, recommend targeted `recorder: exclude:` rules in `configuration.yaml`.

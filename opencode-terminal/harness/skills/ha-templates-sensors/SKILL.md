---
name: ha-templates-sensors
description: >-
  Author, test, and hot-reload modern Home Assistant `template:` sensors, binary
  sensors, trigger-based template entities, `availability:` guards, and advanced
  Jinja2 templates. Activate whenever the user needs calculated sensors, aggregated
  room counts, custom status badges, or Jinja2 expressions.
---

# Home Assistant Modern Template Sensors & Jinja2 Skill

## 1. Always Use Modern `template:` Syntax (Never Legacy `platform: template`)
Legacy `sensor: - platform: template` is deprecated. Always use top-level `template:` in `/homeassistant/configuration.yaml` (or an included `templates.yaml` / package file).

## 2. Production Recipes

### A. Aggregated Room / Lights Count & Power Sum Sensor (with `availability:`)
> **CRITICAL:** Always include `availability:` on numeric/energy template sensors! Without it, when source sensors read `unavailable` at startup, `float(0)` drops the total to `0` and corrupts long-term statistics & Energy Dashboard graphs!
```yaml
template:
  - sensor:
      - name: "Lights Currently On"
        unique_id: "lights_currently_on_count"
        icon: mdi:lightbulb-multiple
        unit_of_measurement: "lights"
        state: >
          {{ states.light
             | rejectattr('attributes.entity_id', 'defined')
             | selectattr('state', 'eq', 'on')
             | list | count }}

      - name: "Total House Power"
        unique_id: "total_house_power_watts"
        device_class: power
        state_class: measurement
        unit_of_measurement: "W"
        availability: >
          {{ has_value('sensor.hvac_power') and has_value('sensor.kitchen_power') }}
        state: >
          {{ (states('sensor.hvac_power') | float(0)
              + states('sensor.kitchen_power') | float(0)) | round(1) }}

  - binary_sensor:
      - name: "Anyone Home"
        unique_id: "anyone_home_occupancy"
        device_class: occupancy
        state: >
          {{ states('zone.home') | int(0) > 0
             or is_state('input_boolean.guest_mode', 'on') }}
```

### B. Trigger-Based Template Sensor (Remembers Last Event / Timestamp Across Restarts!)
Trigger-based template entities automatically restore their state after Home Assistant restarts:
```yaml
template:
  - triggers:
      - trigger: state
        entity_id: binary_sensor.front_door
        from: "off"
        to: "on"
    sensor:
      - name: "Front Door Last Opened"
        unique_id: "front_door_last_opened_ts"
        device_class: timestamp
        state: "{{ now().isoformat() }}"
```

## 3. Essential Home Assistant Jinja2 Filters & Functions
- `states('sensor.x')` / `is_state('light.x', 'on')` / `state_attr('climate.x', 'current_temperature')`
- `has_value('sensor.x')` — `True` only when entity exists and is neither `unknown` nor `unavailable`!
- `area_entities('living_room')` / `area_name('light.desk')` / `device_entities(device_id)`
- `now()` / `today_at("07:30")` / `as_timestamp(states('sensor.ts'))` / `time_since(states.binary_sensor.door.last_changed)`
- `expand('group.family') | selectattr('state', 'eq', 'home') | map(attribute='name') | list | join(', ')`

## 4. Test Live & Hot-Reload Without Core Restart
1. Always test your Jinja2 expression against live state BEFORE writing it to YAML:
   ```bash
   ha-api template '{{ states.light | selectattr("state", "eq", "on") | list | count }}'
   ```
2. After saving YAML, validate and hot-reload templates cleanly:
   ```bash
   ha-api lint /homeassistant/configuration.yaml
   ha-api check
   ha-api call template.reload '{}'
   ```

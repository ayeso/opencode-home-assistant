---
name: ha-helpers
description: >-
  Create, list, and control Home Assistant Helpers (input_boolean, input_select,
  input_number, input_text, input_datetime, timer, counter) either LIVE via
  WebSocket (`ha-api helper-create`) with zero YAML edits, or via YAML packages.
  Activate whenever an automation or dashboard needs virtual toggles, modes, sliders, or timers.
---

# Home Assistant Helpers Skill (Live WebSocket + YAML)

## 1. Preferred Method: Create Storage Helpers Live via WebSocket (Zero Restart!)
You can create UI-editable Storage helpers directly through `ha-api helper-create` without touching `configuration.yaml`! They become immediately available as entities in Home Assistant:

```bash
# List existing UI/Storage helpers:
ha-api helper-list

# 1. Toggle Helper (input_boolean):
ha-api helper-create input_boolean "Guest Mode" '{"icon": "mdi:account-multiple"}'
# -> Creates entity: input_boolean.guest_mode

# 2. Dropdown Mode Selector (input_select):
ha-api helper-create input_select "House Mode" '{"icon": "mdi:home-variant", "options": ["Home", "Away", "Sleep", "Movie", "Vacation"]}'
# -> Creates entity: input_select.house_mode

# 3. Numeric Slider / Threshold (input_number):
ha-api helper-create input_number "Target Living Temp" '{"min": 16, "max": 26, "step": 0.5, "unit_of_measurement": "°C", "mode": "slider", "icon": "mdi:thermometer"}'

# 4. Countdown Timer (timer):
ha-api helper-create timer "Bathroom Exhaust Timer" '{"duration": "00:15:00", "icon": "mdi:fan-clock", "restore": true}'

# 5. Time / Schedule Input (input_datetime):
ha-api helper-create input_datetime "Morning Wake Time" '{"has_date": false, "has_time": true, "icon": "mdi:alarm"}'

# 6. Event Counter (counter):
ha-api helper-create counter "Coffee Brews Today" '{"initial": 0, "step": 1, "icon": "mdi:coffee"}'
```

## 2. Alternative: YAML Helpers (For Git-Tracked Packages)
If the user manages helpers in `/homeassistant/configuration.yaml` or `/homeassistant/packages/*.yaml`:
```yaml
input_boolean:
  guest_mode:
    name: "Guest Mode"
    icon: mdi:account-multiple

input_select:
  house_mode:
    name: "House Mode"
    options: ["Home", "Away", "Night", "Movie"]
    icon: mdi:home-variant
```
Then validate and hot-reload without restarting Core:
```bash
ha-api check
ha-api reload helpers
```

## 3. Controlling Helpers via `ha-api`
```bash
ha-api toggle input_boolean.guest_mode
ha-api call input_select.select_option '{"entity_id": "input_select.house_mode", "option": "Movie"}'
ha-api call input_number.set_value '{"entity_id": "input_number.target_living_temp", "value": 21.5}'
ha-api call timer.start '{"entity_id": "timer.bathroom_exhaust_timer"}'
```

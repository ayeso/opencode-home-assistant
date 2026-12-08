---
name: ha-zigbee-zwave-mqtt-esphome
description: >-
  Build automations and configs for Zigbee (ZHA & Zigbee2MQTT smart buttons/remotes/dials),
  Z-Wave JS scene controllers, MQTT sensors/switches/triggers, and ESPHome YAML
  (`/homeassistant/esphome/*.yaml`). Activate whenever working with ZHA, Z2M, Z-Wave, MQTT, or ESPHome.
---

# Zigbee (ZHA / Z2M), Z-Wave JS, MQTT & ESPHome Skill

## 1. Identify Which Protocol Integration the User Runs
Check active integrations and entities before writing button/sensor triggers:
```bash
ha-api services | grep -E "^(zha|mqtt|zwave_js|esphome):"
ha-api states --compact event.
```

## 2. Smart Remotes, Scene Switches & Wireless Buttons

### A. Modern `event.*` Entities (Zigbee2MQTT 2.0+ / Matter / HomeKit / Shelly)
Modern integrations expose stateless `event.<device>_action` entities:
```yaml
triggers:
  - trigger: state
    entity_id: event.office_button_action
    not_from:
      - "unavailable"
      - "unknown"
conditions:
  - condition: template
    value_template: "{{ state_attr('event.office_button_action', 'event_type') == 'double' }}"
```

### B. ZHA (`zha_event`) Wireless Button Trigger
```yaml
triggers:
  - trigger: event
    event_type: zha_event
    event_data:
      device_ieee: "00:15:8d:00:01:23:45:67"
      command: "toggle"
```

### C. Zigbee2MQTT Direct MQTT Topic Trigger
```yaml
triggers:
  - trigger: mqtt
    topic: "zigbee2mqtt/office_button/action"
    payload: "single"
```

### D. Z-Wave JS Central Scene Trigger (`zwave_js_value_notification`)
```yaml
triggers:
  - trigger: event
    event_type: zwave_js_value_notification
    event_data:
      command_class: 91
      property_key: "001"
      value: "KeyPressed"
```

## 3. Custom MQTT Entities (`mqtt:` Top-Level Key)
Never use legacy `sensor: - platform: mqtt`. Always place MQTT entities under top-level `mqtt:`:
```yaml
mqtt:
  sensor:
    - name: "Garage Soil Moisture"
      unique_id: "mqtt_garage_soil_moisture"
      state_topic: "garden/garage/moisture"
      unit_of_measurement: "%"
      device_class: moisture
      state_class: measurement
      value_template: "{{ value_json.moisture | float(0) }}"
```
Reload live via `ha-api call mqtt.reload '{}'`.

## 4. ESPHome Configs (`/homeassistant/esphome/`)
Inspect `/homeassistant/esphome/*.yaml` when adding GPIO sensors, Bluetooth proxies (`esp32_ble_tracker:` + `bluetooth_proxy: active: true`), or LD2410 mmWave presence sensors. Never overwrite Wi-Fi/API encryption keys — always preserve `!secret` references!

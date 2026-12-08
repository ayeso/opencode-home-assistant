---
name: ha-packages-organization
description: >-
  Organize, split, and modularize Home Assistant YAML configurations into clean,
  self-contained `packages/` (`homeassistant: packages: !include_dir_named packages`)
  bundling helpers, template sensors, scripts, and automations per feature or room.
  Activate when building multi-part smart-home features or cleaning up configuration.yaml.
---

# Home Assistant Packages & Modular YAML Architecture Skill

## Why Packages Are Ideal for Complex Smart-Home Features
When a feature needs **helpers + template sensors + scripts + automations** working together (for example, a complete Smart Laundry monitor, EV Charging controller, or Room Climate suite), placing everything in a single `/homeassistant/packages/<feature>.yaml` file keeps the user's setup clean, self-documented, and easy to toggle or remove!

## Step 1: Check Whether `packages:` Is Already Enabled
```bash
grep -n -C 4 "packages" /homeassistant/configuration.yaml
```
If not yet enabled, add `packages: !include_dir_named packages` under `homeassistant:` in `/homeassistant/configuration.yaml` and create `/homeassistant/packages/`:
```yaml
homeassistant:
  packages: !include_dir_named packages
```

## Step 2: Author a Self-Contained Feature Package (`/homeassistant/packages/<feature>.yaml`)
With `!include_dir_named packages`, the filename (e.g. `smart_laundry.yaml`) becomes the package name, and the file's top-level keys are standard HA integration domains:
```yaml
# /homeassistant/packages/smart_laundry.yaml
input_boolean:
  laundry_notifications:
    name: "Laundry Alerts Enabled"
    icon: mdi:washing-machine-alert

template:
  - binary_sensor:
      - name: "Washer Running"
        unique_id: "pkg_washer_running"
        device_class: running
        delay_off: "00:03:00"
        state: "{{ states('sensor.washer_power') | float(0) > 12 }}"

automation:
  - id: "pkg_laundry_washer_done"
    alias: "Laundry - Notify When Washer Stops"
    mode: single
    triggers:
      - trigger: state
        entity_id: binary_sensor.washer_running
        from: "on"
        to: "off"
    conditions:
      - condition: state
        entity_id: input_boolean.laundry_notifications
        state: "on"
    actions:
      - action: notify.notify
        data:
          title: "Washer Complete"
          message: "Time to move clothes to the dryer!"
```

## Step 3: Validate & Reload Safely
1. Run `ha-api lint /homeassistant/packages/<feature>.yaml` and `ha-api check`.
2. If `packages:` was already in `configuration.yaml`, hot-reload via `ha-api reload all`! (Only the very first addition of `homeassistant: packages:` requires a one-time Core restart after user confirmation).

---
name: ha-automations
description: >-
  Design, write, refactor, validate, hot-reload, and trace-debug Home Assistant
  automations (HA 2024.10+ triggers/conditions/actions, trigger IDs, choose/sequence,
  wait_for_trigger, repeat, hysteresis, presence, and schedules). Activate whenever
  the user asks to create, edit, or fix an automation.
---

# Home Assistant Automations Engineering Skill

Follow this deterministic workflow whenever creating, updating, or debugging Home Assistant automations.

## Step 1: Discover Real Entities & Include Layout
Never guess entity IDs!
```bash
# 1. Discover rooms and matching entities:
ha-api areas
ha-api states --compact <keyword>

# 2. Check how automations are included in configuration.yaml:
grep -E "^automation" /homeassistant/configuration.yaml
```
- `!include automations.yaml` -> append/edit list items (`- id: ...`) in `/homeassistant/automations.yaml`.
- `!include_dir_merge_list automations/` -> create `/homeassistant/automations/<topic>.yaml` as a list (`- id: ...`).
- `!include_dir_list automations/` -> create `/homeassistant/automations/<slug>.yaml` as a single mapping (`id: ...`, NO leading `-`).

## Step 2: Choose the Right `mode:`
- `mode: single` — Ignore new triggers while running (schedules, notifications).
- `mode: restart` — Reset timer/sequence on re-trigger (**essential** for motion-activated lights!).
- `mode: queued` — Run triggers sequentially (`max: 10`).
- `mode: parallel` — Run independent instances concurrently (`max: 10`).

## Step 3: Production-Grade HA 2024.10+ Recipes

### Recipe 1: Motion + Illuminance/Sun Light with `mode: restart` (`choose` + `sequence:`)
> **CRITICAL SCHEMA RULE:** Inside `choose:` items, the action list key MUST be `sequence:` (NEVER `actions:`)!
```yaml
- id: "motion_light_living_room"
  alias: "Living Room - Motion Activated Lighting"
  description: "Turns on living room lights on motion after sunset and turns off after 10 min clear"
  mode: restart
  triggers:
    - trigger: state
      entity_id: binary_sensor.living_room_motion
      from: "off"
      to: "on"
      id: "motion_detected"
    - trigger: state
      entity_id: binary_sensor.living_room_motion
      from: "on"
      to: "off"
      for:
        minutes: 10
      id: "motion_cleared"
  conditions: []
  actions:
    - choose:
        - conditions:
            - condition: trigger
              id: "motion_detected"
            - condition: sun
              after: sunset
              before: sunrise
          sequence:
            - action: light.turn_on
              target:
                entity_id: light.living_room
              data:
                brightness_pct: 65
        - conditions:
            - condition: trigger
              id: "motion_cleared"
          sequence:
            - action: light.turn_off
              target:
                entity_id: light.living_room
```

### Recipe 2: Smart Appliance Cycle Done (Power Hysteresis — Washer / Dryer / Dishwasher)
```yaml
- id: "washer_cycle_complete"
  alias: "Laundry - Washing Machine Finished Alert"
  description: "Notifies when washer power rises above 15W then stays below 3W for 3 minutes"
  mode: single
  triggers:
    - trigger: numeric_state
      entity_id: sensor.washer_power
      above: 15
      for:
        minutes: 2
  actions:
    - wait_for_trigger:
        - trigger: numeric_state
          entity_id: sensor.washer_power
          below: 3
          for:
            minutes: 3
      timeout:
        hours: 4
      continue_on_timeout: false
    - action: notify.notify
      data:
        title: "🧺 Laundry Ready"
        message: "The washing machine cycle has finished."
```

### Recipe 3: Door/Window Left Open Alert with `repeat` Until Closed
```yaml
- id: "garage_door_left_open_reminder"
  alias: "Security - Garage Door Open Reminder"
  description: "Sends reminder every 15m while garage stays open"
  mode: restart
  triggers:
    - trigger: state
      entity_id: cover.garage_door
      to: "open"
      for:
        minutes: 15
  actions:
    - repeat:
        while:
          - condition: state
            entity_id: cover.garage_door
            state: "open"
        sequence:
          - action: notify.notify
            data:
              title: "Garage Door Open"
              message: "Garage door is still open."
          - delay:
              minutes: 15
```

## Step 4: Lint, Check Config, Hot-Reload & Trace
Always run all three checks after writing or editing an automation:
```bash
ha-api lint /homeassistant/automations.yaml
ha-api check
ha-api reload automations
```
If debugging why an existing automation didn't run or stopped at a condition, inspect its real execution trace:
```bash
ha-api trace automation.<slug>
```

---
name: ha-scripts-scenes-blueprints
description: >-
  Create reusable parameterized Home Assistant scripts (`fields:`, `sequence:`),
  dynamic state-snapshot scenes (`scene.create` before movie/alert/window events),
  and reusable automation blueprints (`/homeassistant/blueprints/automation/local/`).
  Activate when building scripts, scenes, routines, or blueprints.
---

# Home Assistant Scripts, Dynamic Scenes & Blueprints Skill

## 1. Reusable Parameterized Scripts (`/homeassistant/scripts.yaml`)
Note: `scripts.yaml` is a **top-level dictionary** keyed by script slug (NOT a `- id:` list like `automations.yaml`!). Inside scripts, the steps key is `sequence:`.

```yaml
announce_smart_alert:
  alias: "Smart Alert Announcement"
  description: "Sends push notification and flashes an indicator light briefly"
  icon: mdi:bullhorn
  mode: queued
  fields:
    title:
      name: "Alert Title"
      required: true
      example: "Washer Finished"
      selector:
        text:
    message:
      name: "Message"
      required: true
      selector:
        text:
    indicator_light:
      name: "Optional Indicator Light"
      required: false
      selector:
        entity:
          domain: light
  sequence:
    - action: notify.notify
      data:
        title: "{{ title }}"
        message: "{{ message }}"
    - if:
        - condition: template
          value_template: "{{ indicator_light is defined and indicator_light != '' }}"
      then:
        - action: scene.create
          data:
            scene_id: before_alert_flash
            snapshot_entities:
              - "{{ indicator_light }}"
        - action: light.turn_on
          target:
            entity_id: "{{ indicator_light }}"
          data:
            flash: short
        - delay: "00:00:04"
        - action: scene.turn_on
          target:
            entity_id: scene.before_alert_flash
```
Validate and hot-reload scripts:
```bash
ha-api lint /homeassistant/scripts.yaml
ha-api check
ha-api reload scripts
```

## 2. Dynamic `scene.create` State Snapshots (Movie Mode / Window Open / Doorbell)
Whenever temporarily changing lights, media volume, or HVAC (e.g., dimming lights when TV starts playing, or turning off AC when a window opens), snapshot current states with `scene.create` so you can restore the exact prior state later:
```yaml
- action: scene.create
  data:
    scene_id: living_room_pre_movie
    snapshot_entities:
      - light.living_room_main
      - light.living_room_accent
# ... later when TV pauses/stops:
- action: scene.turn_on
  target:
    entity_id: scene.living_room_pre_movie
  data:
    transition: 2
```

## 3. Authoring Custom Automation Blueprints
Save custom blueprints under `/homeassistant/blueprints/automation/local/<slug>.yaml` using `!input` selectors:
```yaml
blueprint:
  name: "Motion-Activated Light with Sun Guard"
  description: "Turns on target lights on motion when sun is below horizon"
  domain: automation
  input:
    motion_entity:
      name: "Motion Sensor"
      selector:
        entity:
          filter:
            - domain: binary_sensor
              device_class: motion
    light_target:
      name: "Target Lights"
      selector:
        target:
          entity:
            - domain: light
    no_motion_wait:
      name: "Wait Time (minutes)"
      default: 5
      selector:
        number:
          min: 1
          max: 60
          unit_of_measurement: minutes

mode: restart
max_exceeded: silent

triggers:
  - trigger: state
    entity_id: !input motion_entity
    from: "off"
    to: "on"

conditions:
  - condition: state
    entity_id: sun.sun
    state: "below_horizon"

actions:
  - action: light.turn_on
    target: !input light_target
  - wait_for_trigger:
      - trigger: state
        entity_id: !input motion_entity
        from: "on"
        to: "off"
    timeout:
      minutes: !input no_motion_wait
  - action: light.turn_off
    target: !input light_target
```
Reload automations (`ha-api reload automations`) so the blueprint appears immediately in the Home Assistant UI!

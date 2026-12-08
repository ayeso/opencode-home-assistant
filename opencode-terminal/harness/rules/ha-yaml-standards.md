# Home Assistant Modern YAML (2024.10+ / 2025+) & Jinja2 Standards

## 1. Modern Automation & Script Syntax (Mandatory)
Home Assistant 2024.10+ standardized plural top-level keys and explicit `trigger:` / `action:` keys. Always author new YAML using modern syntax:

| Legacy (Avoid) | Modern HA Standard (Always Use) |
| :--- | :--- |
| `trigger:` (top-level) | `triggers:` (top-level list) |
| `- platform: state` | `- trigger: state` |
| `condition:` (top-level) | `conditions:` (top-level list) |
| `action:` (top-level) | `actions:` (top-level list) |
| `- service: light.turn_on` | `- action: light.turn_on` |
| `choose: [{conditions: ..., actions: ...}]` | `choose: [{conditions: ..., sequence: ...}]` *(CRITICAL: inside `choose` & `default`, the key is ALWAYS `sequence:`, never `actions:`!)* |

Always include a unique snake_case `id:`, clear `alias:`, `description:`, and explicit `mode:` (`single`, `restart`, `queued`, or `parallel`).

## 2. File Inclusion Patterns (`!include*`)
Always inspect `/homeassistant/configuration.yaml` first to see how files are included:
- `automation: !include automations.yaml` -> Top-level YAML list (`- id: ...`).
- `automation: !include_dir_list automations/` -> One single mapping per `.yaml` file (`id: ...`, NO leading `-`).
- `automation: !include_dir_merge_list automations/` -> Each `.yaml` file is a YAML list (`- id: ...`).
- `script: !include scripts.yaml` -> Top-level dictionary mapping (`my_script_slug: { alias: ..., sequence: [...] }`).
- `homeassistant: packages: !include_dir_named packages/` -> Each file `packages/<topic>.yaml` contains domain keys (`automation:`, `script:`, `template:`, `input_boolean:`).

## 3. Safe Jinja2 Templating Rules
- **Safe State Access** (never crash during startup or when Zigbee/Wi-Fi devices go `unavailable`):
  - ✅ `states('sensor.temperature')`
  - ✅ `is_state('binary_sensor.motion', 'on')`
  - ✅ `state_attr('climate.thermostat', 'current_temperature')`
  - ✅ `has_value('sensor.power')` (checks state is neither `unknown` nor `unavailable`)
  - ❌ `states.sensor.temperature.state` (throws `UndefinedError` if entity is missing at boot)
- **Type Conversions Always Require Defaults**:
  - ✅ `{{ states('sensor.power') | float(0) > 100 }}`
  - ✅ `{{ states('sensor.battery') | int(100) < 20 }}`
  - ❌ `{{ states('sensor.power') | float > 100 }}`
- **Live Verification**:
  - Test any non-trivial Jinja2 expression against live state with `ha-api template '<jinja2>'` and validate edited YAML files with `ha-api lint <file>` + `ha-api check`.

## 4. Modern Lovelace `sections` & `tile` Rules
- In `type: sections` views, every item in `sections:` must be `{ type: grid, cards: [...] }`, with section titles placed as `{ type: heading, heading: "Section Title", heading_style: title }` as the first card.
- Check `ha-api resources` before using any `custom:*` HACS card (`custom:mushroom-*`, `custom:bubble-card`, `custom:mini-graph-card`, `custom:apexcharts-card`). If not installed, use built-in `tile`, `heading`, `gauge`, `history-graph`, `statistic`, `entities`, `button`, `markdown`, `picture-entity`, `weather-forecast`, and `media-control` cards.

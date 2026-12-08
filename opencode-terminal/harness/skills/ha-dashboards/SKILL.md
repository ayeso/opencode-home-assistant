---
name: ha-dashboards
description: >-
  Automatically design, build, normalize, and publish Home Assistant Lovelace
  dashboards live via WebSocket (`sections` + `grid` + `heading` + `tile` cards,
  room subviews, conditional alert banners, gauges, graphs, and HACS custom card
  detection). Activate whenever the user asks to create or edit a dashboard or UI view.
---

# Home Assistant Lovelace Dashboards Architect Skill

Build polished, responsive, mobile-friendly Home Assistant 2024.3+ / 2025+ **Sections & Tile** dashboards using real entities from the user's home — published **live into the Home Assistant sidebar without restarting Core**.

## Step 1: Discover Rooms, Entities & Installed HACS Cards
Never guess entity IDs or assume HACS custom cards exist!
```bash
# 1. One-shot smart home inventory (areas, HACS resources, existing dashboards):
ha-api context-pack

# 2. Or inspect specific entity domains / installed frontend modules:
ha-api states --compact light
ha-api states --compact climate
ha-api states --compact sensor
ha-api resources
ha-api dashboard-list
```
> **HACS Custom Card Rule:** Only use `custom:mushroom-*`, `custom:bubble-card`, `custom:mini-graph-card`, or `custom:apexcharts-card` if they appear in `ha-api resources`. Otherwise, use Home Assistant's native `sections`, `tile`, `heading`, `gauge`, `history-graph`, `statistic`, `weather-forecast`, `media-control`, and `button` cards — they look modern and work everywhere out of the box!

## Step 2: Modern `sections` + `grid` + `heading` + `tile` Architecture
In modern Home Assistant Lovelace:
- Each view has `type: sections` and `max_columns: 3` (or `4` for wide overview screens).
- Top-of-page quick sensors go in `badges:`.
- Each section inside `sections:` MUST have `type: grid` and `cards: [...]`, starting with a `type: heading` card (`heading_style: title`).
- Room drill-down pages use `subview: true` paired with heading card `tap_action: { action: navigate, navigation_path: /smart-home/living-room }`!

### Complete Multi-Tab + Conditional Alert Banner Template (`/tmp/smart-home.yaml`)
```yaml
views:
  - title: "Overview"
    path: "overview"
    icon: mdi:home-assistant
    type: sections
    max_columns: 3
    badges:
      - type: entity
        entity: sensor.outdoor_temperature
      - type: entity
        entity: sun.sun
    sections:
      - type: grid
        cards:
          # Conditional alert card: only appears when a door/leak/problem is active!
          - type: tile
            entity: binary_sensor.front_door
            name: "Front Door Open"
            color: amber
            visibility:
              - condition: state
                entity: binary_sensor.front_door
                state: "on"
          - type: heading
            heading: "Lighting"
            heading_style: title
            icon: mdi:lightbulb-group
          - type: tile
            entity: light.living_room
            name: "Living Room"
            features:
              - type: light-brightness
          - type: tile
            entity: light.kitchen
            name: "Kitchen"

      - type: grid
        cards:
          - type: heading
            heading: "Climate & Comfort"
            heading_style: title
            icon: mdi:thermostat
          - type: tile
            entity: climate.living_room
            grid_options:
              columns: 12
              rows: 2
            features:
              - type: target-temperature
              - type: climate-hvac-modes
                hvac_modes:
                  - heat
                  - cool
                  - heat_cool
                  - "off"
          - type: history-graph
            hours_to_show: 24
            entities:
              - entity: sensor.living_room_temperature
                name: "Indoor Temp"

      - type: grid
        cards:
          - type: heading
            heading: "Security & Media"
            heading_style: title
            icon: mdi:shield-home
          - type: tile
            entity: lock.front_door
          - type: tile
            entity: cover.garage_door
            features:
              - type: cover-open-close
          - type: media-control
            entity: media_player.living_room_tv
```

### Supported Native `tile` Card `features:` Quick Reference
- **Lights**: `{ type: light-brightness }`, `{ type: light-color-temp }`
- **Climate**: `{ type: target-temperature }`, `{ type: climate-hvac-modes, hvac_modes: [heat, cool, "off"] }`, `{ type: climate-preset-modes, preset_modes: [...] }`
- **Covers / Blinds / Garage**: `{ type: cover-open-close }`, `{ type: cover-position }`
- **Fans**: `{ type: fan-speed }`
- **Alarm Panels**: `{ type: alarm-modes, modes: [armed_home, armed_away, disarmed] }`
- **Vacuums**: `{ type: vacuum-commands, commands: [start_pause, return_home] }`

## Step 3: Validate Entities & Publish Live Over WebSocket
1. Lint entity IDs against live Home Assistant states first:
   ```bash
   ha-api lint /tmp/smart-home.yaml
   ```
2. Create the sidebar dashboard (`url-path` must contain a hyphen `-`, e.g. `smart-home`, `energy-hub`, `climate-rooms`):
   ```bash
   ha-api dashboard-create smart-home "Smart Home" mdi:home-automation
   ```
3. Publish live (automatically normalizes `sections`, backs up any previous version to `/data/backups/`, and saves over WebSocket with zero restart):
   ```bash
   ha-api dashboard-save smart-home /tmp/smart-home.yaml
   ```
4. To inspect and modify an existing live dashboard instead of replacing it from scratch:
   ```bash
   ha-api dashboard-get smart-home > /tmp/existing.yaml
   # edit /tmp/existing.yaml
   ha-api dashboard-save smart-home /tmp/existing.yaml
   ```

## Step 4: AI-Configurable Device Viewport Screenshot & Layout Audit (`ha-api screenshot`)
Whenever designing for a specific **tablet, wall panel, phone, or monitor** — or solving layout issues — pass the exact device preset or CSS pixel dimensions (`--size WxH`) to `ha-api screenshot`!

```bash
# Built-in tablet / wall-panel / phone presets (run `ha-api screenshot --list-devices` to list all):
ha-api screenshot smart-home --device ipad-air --orientation landscape
ha-api screenshot smart-home --device fire-hd-10 --kiosk --dark
ha-api screenshot smart-home --device nspanel-pro --kiosk
ha-api screenshot smart-home --device iphone-pro-max --orientation portrait

# Or pass ANY custom CSS viewport resolution + scale factor for any device model:
ha-api screenshot smart-home --size 1280x800 --scale 1.5 --kiosk

# Default Desktop (1440x900) + Mobile (390x844) dual check:
ha-api screenshot smart-home --both
```
- **Remember CSS Pixels vs Hardware Pixels**: High-DPI tablets/phones render Lovelace layouts in **CSS pixels** (`hardware_px / deviceScaleFactor` — e.g. a `2360x1640` Retina iPad Air uses `--size 1180x820 --scale 2`, and a `1920x1200` 1.5x Android tablet uses `--size 1280x800 --scale 1.5`).
- **Single-Screen Wall-Tablet Fit**: Check `audit.fitsSingleScreen` and `audit.verticalOverflowPx` in the output! For wall tablets (`--kiosk`), adjust `max_columns` (`2`, `3`, or `4`), compact `tile` features, and room `subview: true` drill-down pages so `fitsSingleScreen: true` (`verticalOverflowPx == 0`).
- Always use your `read` tool on the generated `/tmp/ha-screenshots/*.png` image(s) to visually inspect alignment, column balance, and any `hui-error-card` issues!

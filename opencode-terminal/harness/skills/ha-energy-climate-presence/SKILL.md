---
name: ha-energy-climate-presence
description: >-
  Configure Home Assistant Energy Dashboard sensors (W to kWh Riemann sum
  integration, `total_increasing`, `utility_meter` daily/monthly tariffs), smart
  HVAC/thermostat schedules & window-open cutoffs, and Home/Away/Sleep/Guest
  presence state machines. Activate for energy, solar, power, climate, or occupancy tasks.
---

# Home Assistant Energy, Smart Climate & Presence Skill

## 1. Energy Dashboard Requirements (`sensor` -> `kWh`)
Home Assistant's **Energy Dashboard** ONLY accepts sensors with:
- `device_class: energy` (or `gas` / `water`)
- `unit_of_measurement: kWh` (or `Wh`)
- `state_class: total_increasing` (or `total`)

If a smart plug only exposes instantaneous power in Watts (`W`, `device_class: power`), convert it into cumulative `kWh` using the `integration` (Riemann sum) platform with `method: left` (essential for spiky square-wave loads so idle gaps aren't overestimated!):
```yaml
sensor:
  - platform: integration
    source: sensor.office_pc_power
    name: "Office PC Energy"
    unique_id: "office_pc_energy_kwh"
    unit_of_measurement: kWh
    unit_prefix: k
    round: 3
    method: left

utility_meter:
  daily_office_energy:
    source: sensor.office_pc_energy
    name: "Office Energy Daily"
    cycle: daily
  monthly_office_energy:
    source: sensor.office_pc_energy
    name: "Office Energy Monthly"
    cycle: monthly
```

## 2. Smart Climate / HVAC Best Practices
Before writing climate automations or dashboard cards, ALWAYS inspect supported `hvac_modes` and `preset_modes`:
```bash
ha-api state climate.<thermostat>
```
Key patterns:
- **Window/Door Open Cutoff**: Wait 60–90 seconds (`for: "00:01:30"`), snapshot `climate.<room>` via `scene.create`, set `hvac_mode: "off"`, and restore the snapshot when all windows close for 30 seconds.
- **Away Eco Setback**: Trigger on `zone.home` changing to `"0"` for `15` minutes (unless `input_boolean.guest_mode` is `"on"`), and set `climate.set_preset_mode` (`away` / `eco`) or setback temperature.

## 3. Multi-Sensor House Mode State Machine (`Home` / `Away` / `Sleep` / `Guest`)
1. Create live Storage helpers first:
   ```bash
   ha-api helper-create input_select "House Mode" '{"options":["Home","Away","Sleep","Guest","Vacation"],"icon":"mdi:home-account"}'
   ha-api helper-create input_boolean "Guest Mode" '{"icon":"mdi:account-multiple"}'
   ```
2. Drive transitions cleanly in one `mode: queued` automation using trigger `id:`s (`everyone_left`, `someone_arrived`, `bedtime`, `morning`) so lighting, climate, locks, and alarm automations simply check `is_state('input_select.house_mode', 'Away')` instead of duplicating person trackers everywhere!

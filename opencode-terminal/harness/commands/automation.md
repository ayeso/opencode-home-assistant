---
description: Automatically discover entities, write a modern Home Assistant automation, validate, and hot-reload
---
Create or update a Home Assistant automation for the user's request:

**User Request:** $ARGUMENTS

### Pre-Fetched Configuration Entry
!`grep -E "^(automation|script|scene)" /homeassistant/configuration.yaml 2>/dev/null || true`

### Instructions
1. Discover the exact entity IDs involved using `ha-api states --compact <keyword>` or `ha-api areas` (never guess entity IDs).
2. Check existing automations in `/homeassistant/automations.yaml` (or the included automation directory) so `id` and `alias` do not collide.
3. Write modern Home Assistant 2024.10+ YAML syntax (`triggers:`, `conditions:`, `actions:`, safe `states('...')` / `is_state('...')` Jinja2).
4. Validate with `ha-api check` and hot-reload immediately with `ha-api reload automations`.
5. Report the automation alias, trigger(s), condition(s), and action(s) clearly.

---
description: Validate Home Assistant YAML and hot-reload automations, scripts, scenes, or helpers
---
Configuration validation and hot-reload result (target: `${ARGUMENTS:-all}`):

**Config Check:**
```json
!`ha-api check 2>&1 || true`
```

**Reload Result:**
```json
!`ha-api reload ${1:-all} 2>&1 || true`
```

Report whether validation passed and what was reloaded. If `ha-api check` reported any errors, inspect the offending YAML file and offer or apply the fix.

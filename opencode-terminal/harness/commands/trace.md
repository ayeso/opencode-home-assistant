---
description: Inspect real Home Assistant automation execution traces and diagnose why an automation failed or didn't fire
---
Inspect the following live Home Assistant automation execution trace output for `${ARGUMENTS:-recent automations}`:

```json
!`ha-api trace $ARGUMENTS 2>&1 || true`
```

1. Explain clearly when the automation last triggered, which trigger/branch ran, whether any condition evaluated to `false` (`failed_conditions`), or if an action errored.
2. If an issue is found, inspect the automation's YAML in `/homeassistant/automations.yaml` (or included automation files), fix it, validate with `ha-api lint` + `ha-api check`, and hot-reload with `ha-api reload automations`.

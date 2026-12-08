---
description: Instantly toggle a Home Assistant entity (light, switch, helper, cover, lock)
---
Toggle requested for `$ARGUMENTS`.

Execution result:
```json
!`ha-api toggle $ARGUMENTS 2>&1 || true`
```

Confirm the new state concisely in one sentence (if `$ARGUMENTS` was a friendly name instead of an `entity_id`, look it up via `ha-api states --compact` and toggle the matching entity).

---
description: Show compact live status of matching Home Assistant entities
---
Summarize the following live Home Assistant entity states concisely for the user (highlighting any `unavailable` or `unknown` entities if present):

```text
!`ha-api states --compact $ARGUMENTS 2>&1 | head -n 60 || true`
```

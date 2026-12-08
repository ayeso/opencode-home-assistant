---
description: Run a Home Assistant health audit (config check, unavailable entities, recent error logs)
---
Analyze this live Home Assistant diagnostic snapshot and provide a concise health summary with actionable fixes for any errors or unavailable entities:

```text
!`/root/.config/opencode/skills/ha-diagnostics/scripts/ha_health_report.sh 2>&1 || ha-api logs --tail 30 --level error 2>&1 || true`
```

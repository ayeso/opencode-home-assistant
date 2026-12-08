---
description: Automatically discover entities and create/publish a live Lovelace Sections dashboard
---
Build and publish a Home Assistant Lovelace dashboard for the user's request:

**User Request:** $ARGUMENTS

### Pre-Fetched Live Home Context
**Areas & Entities:**
!`ha-api areas 2>/dev/null | head -n 60 || true`

**Existing Dashboards:**
!`ha-api dashboard-list 2>/dev/null || true`

### Instructions
1. Verify any additional entity IDs needed with `ha-api states --compact <keyword>` (never guess entity IDs).
2. Write a modern Home Assistant Lovelace configuration (top-level `views:` list using `type: sections` and `type: tile` cards) to `/tmp/generated-dashboard.yaml`.
3. Create or select the target sidebar dashboard (`url-path` must contain a hyphen `-`, e.g. `smart-overview` or `room-controls`) via `ha-api dashboard-create <url-path> "<Title>" <mdi:icon>`.
4. Publish it live with `ha-api dashboard-save <url-path> /tmp/generated-dashboard.yaml` and summarize the created views and cards.

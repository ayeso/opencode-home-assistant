# Changelog

## 1.0.4

- Made `ha-api screenshot` and `/inspect-dashboard` viewport dimensions dynamically configurable by the AI for any tablet, wall display, phone, or monitor: added `--size <WxH>` (custom CSS viewport), `--device <preset>` (25+ presets including `ipad-air`, `ipad-pro-13`, `fire-hd-10`, `galaxy-tab-s9`, `nspanel-pro`, `nest-hub`, `echo-show-15`, `iphone-pro-max`, `ultrawide`), `--orientation landscape|portrait`, `--scale`, `--kiosk` (hides HA sidebar for wall panels), `--dark`/`--light`, and single-screen wall-tablet overflow measurement (`fitsSingleScreen` + `verticalOverflowPx`).

## 1.0.3

- Fixed mobile keyboard IME word-duplication / deleted-text replay bug in the Home Assistant Companion App by hardening `.xterm-helper-textarea` (`beforeinput` predictive replacement blocker + buffer flush) AND adding a docked **`💬` Mobile Prompt Compose Bar** where swipe-typing, autocorrect, Backspace, and voice dictation work natively.
- Enabled **Multimodal Image & Screenshot Input**:
  - Added **`📷` Upload Image** toolbar/composer button + desktop **`Ctrl+V` / `Cmd+V` clipboard screenshot paste** backed by `ingress-proxy.js`, inserting `@/tmp/opencode-uploads/...` directly into OpenCode.
  - Enabled `"attachment": true` and `"modalities": { "input": ["text", "image"], "output": ["text"] }` (`llm_vision: true`) in `opencode.json`.
- Added **Autonomous Live Dashboard Visual Inspection (`ha-api screenshot` & `/inspect-dashboard`)**: uses headless Chromium CDP + `ha_access_token` to capture live `1440x900` Desktop and `390x844` Mobile PNGs plus a Shadow DOM pixel geometry & error-card layout audit.

## 1.0.2

- Fixed Bun / JavaScriptCore OOM kills (`exit 137`) on memory-constrained Home Assistant hosts by dynamically computing `BUN_JSC_forceRAMSize` from `/proc/meminfo` (`MemAvailable`) instead of letting Bun size its GC heap against total host RAM (`MemTotal`), setting `MALLOC_ARENA_MAX=2`, and displaying live `MemAvailable` in the startup banner.
- Added `COLORTERM=truecolor` and `xterm-256color` overrides in `tmux` so OpenCode's OpenTUI renders cleanly without blank-screen stalls.

## 1.0.1

- Fixed OpenCode startup OOM (`Killed`) on `/homeassistant` by setting `"snapshot": false`, `"lsp": false`, and `"watcher.ignore"` in `opencode.json`, purging stale `/data/.local/share/opencode/snapshot` packfiles, and seeding `.ignore` so OpenCode never attempts to git-snapshot or index multi-gigabyte `home-assistant_v2.db`, `.tar` backups, `deps/`, `tts/`, or `www/community/` bundles in RAM.
- Added configurable multi-backend support (`auto`, `strata`, `llamacpp`, `both`) with `Qwen3.8-Flash-Next` reasoning support and `llama.cpp` `/props` context clamping.
- Expanded Home Assistant harness to 12 skills, 3 specialized agents, 8 slash commands, WebSocket trace/helper/resource tools, and post-edit fuzzy entity linting.

## 1.0.0

- Ported Home Assistant AI terminal add-on from Google Antigravity (`agy`) to **OpenCode CLI (`opencode`)** with first-class **local `llama.cpp` (`llama-server`)** support.
- Added **`llama-sync`** CLI & startup auto-discovery: automatically queries `/v1/models` and `/health` on your main machine's `llama.cpp` server, registers all loaded GGUF models under `@ai-sdk/openai-compatible`, and generates `~/.config/opencode/opencode.json` with configurable context window (`llm_context_window`) and output limits.
- Upgraded **`ha-api`** with live Home Assistant WebSocket Lovelace dashboard commands (`dashboard-list`, `dashboard-get`, `dashboard-create`, `dashboard-save`) so your local LLM can create and publish new UI dashboards directly into the Home Assistant sidebar from YAML or JSON without restarting Core.
- Ported the Home Assistant Harness into `~/.config/opencode/`:
  - `AGENTS.md` + `rules/ha-yaml-standards.md` tuned for local LLMs and zero-bloat entity lookups (`/tmp/ha_entity_cache.tsv`).
  - Native OpenCode safety plugin (`plugins/ha-harness.js`) + shell hooks (`pre_edit_backup.sh`, `post_edit_check.sh`, `session_start.sh`) for automatic timestamped YAML backups, `.storage/core.*` & `secrets.yaml` protection, and post-edit `yamllint`/`jq` validation.
  - 6 specialized Home Assistant skills (`ha-dashboards`, `ha-automations`, `ha-device-control`, `ha-diagnostics`, `ha-helpers`, `ha-notifications`) plus OpenCode slash commands (`/dashboard`, `/automation`, `/status`, `/toggle`, `/reload`, `/health`).

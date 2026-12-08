# Home Assistant Add-on: OpenCode Terminal (Local LLM)

## Overview

**OpenCode Terminal (Local LLM)** embeds the open-source **OpenCode CLI (`opencode`)** inside Home Assistant via Ingress, pre-wired to your local **`llama.cpp` (`llama-server`)** endpoint and a specialized **Home Assistant Harness** (`~/.config/opencode/`). It can automatically discover your real rooms and entities, create live Lovelace dashboards in your sidebar, author and hot-reload automations, and diagnose errors without sending smart-home data to the cloud.

## Connecting Your Main Machine's `llama.cpp` Server

1. On your main machine, run `llama-server` with LAN binding (`--host 0.0.0.0`) and Jinja tool-calling (`--jinja`):
   ```bash
   llama-server -m /path/to/model.gguf --host 0.0.0.0 --port 8080 --jinja -c 32768
   ```
2. In the add-on **Configuration** tab, set `llm_base_url` to `http://<MAIN_MACHINE_IP>:8080/v1`.
3. Leave `llm_model` empty (`""`) to automatically detect the loaded GGUF model from `/v1/models` on startup.
4. If you switch GGUF models later without restarting the add-on, run `llama-sync` in the terminal (or `!llama-sync` inside OpenCode) and use `/models` to select it.

## Configuration Options

| Option | Default | Description |
| :--- | :--- | :--- |
| `llm_base_url` | `http://192.168.1.100:8080/v1` | OpenAI-compatible URL of your `llama-server` (also supports Ollama `:11434/v1`, LM Studio `:1234/v1`, or vLLM). |
| `llm_model` | `""` | Optional model ID override. Leave blank to auto-discover from `/v1/models`. |
| `llm_context_window` | `32768` | Context size (`-c`) of your `llama-server` so OpenCode compacts sessions before overflowing KV cache. |
| `llm_max_output_tokens` | `8192` | Max output tokens per completion. |
| `llm_api_key` | `""` | Optional API key if `--api-key` is enabled on `llama-server`. |
| `auto_launch_opencode` | `true` | Automatically start `opencode` when opening the web terminal. |
| `opencode_auto_update` | `false` | Check for OpenCode CLI updates on add-on startup. |
| `use_tmux` | `true` | Persist terminal sessions in `tmux` across tab closes/refreshes. |
| `working_directory` | `/homeassistant` | Default working directory. |
| `permission_mode` | `auto` | `auto` (autonomous file edits & commands with safety plugin active), `accept-edits`, or `ask`. Press `Tab` in OpenCode to toggle `Build` vs `Plan` mode. |
| `enable_safety_hooks` | `true` | Enable `ha-harness.js` safety plugin (secret/registry guards, backups, and post-edit YAML/JSON syntax validation). |
| `auto_backup_before_edit` | `true` | Save timestamped backups to `/data/backups/YYYY-MM-DD/` before editing files or dashboards. |

## Built-in CLI Helpers (`ha-api` & `llama-sync`)

```bash
# Sync models from your main machine's llama-server
llama-sync

# Discover rooms/areas and compact entity states
ha-api areas
ha-api states --compact light

# Create and publish a live Lovelace dashboard (zero Core restart!)
ha-api dashboard-list
ha-api dashboard-create smart-home "Smart Home" mdi:home-automation
ha-api dashboard-save smart-home /tmp/smart-home.yaml

# Validate YAML configuration and hot-reload automations
ha-api check
ha-api reload automations
```

## Built-in Slash Commands & Agents Inside OpenCode

- `/inventory`: Generates a Smart Home Context Pack (rooms, entity domains, installed HACS custom cards, dashboards) and proposes tailored automations & dashboards.
- `/dashboard <description>`: Discovers your areas/entities, checks HACS resources, lints entity IDs, and publishes a live Lovelace `sections` dashboard.
- `/automation <description>`: Discovers matching entities, writes modern HA 2024.10+ YAML, runs semantic/entity lint, and hot-reloads.
- `/trace [automation.<slug>]`: Inspects real Home Assistant WebSocket execution traces to explain why an automation failed or didn't fire.
- `/health`: Runs a full Home Assistant diagnostic health & DB bloat audit.
- `/status [filter]`: Shows compact entity states.
- `/toggle <entity_id>`: Toggles a device or helper immediately.
- `/reload [target]`: Validates configuration and hot-reloads automations/scripts/helpers.

**Specialized Agents:** Press `Tab` to use `ha-architect` (end-to-end helper + automation + dashboard builder), or invoke `@ha-dashboard-designer` and `@ha-debugger`.

## Restoring Automatic Backups

Before OpenCode modifies any existing file in `/homeassistant` or overwrites a live Lovelace dashboard via `ha-api dashboard-save`, a timestamped backup is saved under `/data/backups/<YYYY-MM-DD>/`.

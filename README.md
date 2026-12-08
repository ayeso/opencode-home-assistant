# <img src="opencode-terminal/icon.png" width="36" height="36" align="top" alt="OpenCode Icon" /> OpenCode (Local LLM) for Home Assistant (`opencode-home-assistant`)

[![Home Assistant Add-on](https://img.shields.io/badge/Home%20Assistant-Add--on-41BDF5?logo=home-assistant)](https://www.home-assistant.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Run **OpenCode CLI (`opencode`)** directly inside your Home Assistant sidebar — powered 100% locally by **`llama.cpp` (`llama-server`)** running on your main machine!

Ported from [`AssafMiron/antigravity-home-assistant`](https://github.com/AssafMiron/antigravity-home-assistant) to replace cloud-only Google Antigravity (`agy`) with open-source **OpenCode** + **local OpenAI-compatible inference (`llama.cpp`, Ollama, LM Studio, or vLLM)**, and upgraded with **live Home Assistant WebSocket dashboard publishing** so your local LLM can create and update Lovelace dashboards and automations automatically without restarting Home Assistant.

Development of this project was AI-assisted.

---

## ✨ Key Features

- **🦙 Native Local `llama.cpp` Integration (`llama-sync`)**:
  - Point `llm_base_url` at your main machine (e.g. `http://192.168.1.50:8080/v1`).
  - Automatically queries `/v1/models` on startup (and via `llama-sync` anytime you swap GGUF models) and generates `~/.config/opencode/opencode.json` using `@ai-sdk/openai-compatible` with configurable `llm_context_window` limits so OpenCode compacts context before overflowing your `llama.cpp` KV cache.
- **📊 Live Automatic Dashboard Creation (Zero Core Restart)**:
  - Built-in `ha-api dashboard-list`, `ha-api dashboard-get`, `ha-api dashboard-create`, `ha-api dashboard-save`, and `ha-api resources` commands talk directly to Home Assistant's Supervisor WebSocket (`lovelace/dashboards/create`, `lovelace/config/save`, and `lovelace/resources`).
  - Automatically checks which HACS custom cards exist, auto-normalizes Lovelace `sections` (`type: grid` + `type: heading`), backs up the previous layout, and publishes **live into your Home Assistant sidebar** immediately!
- **⚡ Deep Home Assistant Intelligence (`ha-api context-pack`, `trace`, `helper-create`, `lint`)**:
  - **12 Built-in Home Assistant Skills**: Automations, Lovelace Dashboards, Live Storage Helpers, Modern `template:` Sensors & Jinja2, Scripts/Dynamic Scenes/Blueprints, Energy/Climate/Presence, Zigbee (ZHA/Z2M)/Z-Wave/MQTT/ESPHome, Assist Voice Sentences, Modular `packages/`, Notifications, Device Control, and Diagnostics.
  - **3 Specialized OpenCode Agents** (`ha-architect`, `@ha-dashboard-designer`, `@ha-debugger`) tuned to `temperature: 0.15` for crisp local GGUF YAML generation.
  - **Live WebSocket Helpers & Automation Traces**: Create `input_boolean`, `input_select`, `input_number`, `timer`, and `counter` helpers live via `ha-api helper-create`, and debug failed automations with real execution traces via `ha-api trace`!
- **🛡️ Self-Healing Safety Plugin (`ha-harness.js`) & Fuzzy Entity Linter**:
  - Automatically creates timestamped backups in `/data/backups/<YYYY-MM-DD>/` before modifying any file.
  - Blocks accidental reads/leaks of `secrets.yaml` and prevents direct corruption of live `.storage/core.*` registries.
  - Runs `ha-api lint` automatically after every YAML/JSON edit — catching HA 2024.10+ schema bugs (like `choose` `sequence:` vs `actions:`), unsafe Jinja2, and nonexistent `entity_id`s (with fuzzy suggestions from `/tmp/ha_entity_cache.tsv`) so local LLMs self-correct immediately!
- **🖥️ Embedded Web Terminal via Ingress (`ttyd` + `tmux`)**:
  - Persistent `tmux` session (50,000-line scrollback), mobile single-finger touch scrolling, per-device zoom, OSC 52 clipboard, and floating shortcut toolbar (`Ctrl+P`, `Tab`, `Esc`).

---

## 🖥️ Step 1: Prepare `llama.cpp` on Your Main Machine

For OpenCode to reach `llama-server` over your home network **and** invoke tools (`bash`, `read`, `write`, `edit`) to build dashboards and automations automatically:

1. Bind `llama-server` to your LAN (`--host 0.0.0.0`) instead of `127.0.0.1`.
2. Enable Jinja chat templates (`--jinja`) so native OpenAI tool-calling works cleanly.
3. Give the model at least a `32768` token context window (`-c 32768` or `-c 65536`).

```powershell
# Example on your main Windows / Linux / macOS machine:
llama-server `
  -m D:\models\Qwen3-Coder-30B-A3B-Q4_K_M.gguf `
  --host 0.0.0.0 `
  --port 8080 `
  --jinja `
  -c 32768
```

> **Firewall note (Windows):** Make sure Windows Defender Firewall allows inbound TCP port `8080` on your **Private** (home LAN) network profile, and verify from another machine with `curl http://<YOUR_MAIN_PC_IP>:8080/v1/models`.

*(Recommended tool-calling GGUF models for OpenCode + Home Assistant YAML: **Qwen3-Coder-30B-A3B**, **Qwen2.5-Coder-14B/32B**, **Gemma 4 26B/31B**, **Devstral**, or **GLM-4.5-Air**).*

---

## 🚀 Step 2: Install the Add-on in Home Assistant

### Option A: Local Add-on Copy (Fastest — No GitHub Push Needed)
1. Enable the **Samba share** or **Advanced SSH & Web Terminal** add-on in Home Assistant.
2. Copy the `opencode-terminal` folder into your Home Assistant `/addons/` directory so the path is:
   ```text
   /addons/opencode-terminal/config.yaml
   ```
3. In Home Assistant, go to **Settings → Add-ons → Add-on Store**, click **⋮ (top right) → Check for updates**, and refresh the page.
4. Under **Local add-ons**, click **OpenCode Terminal (Local LLM)** → **Install**.

### Option B: GitHub Add-on Repository
1. Push this folder to your own GitHub repository (e.g. `https://github.com/<your-username>/opencode-home-assistant`).
2. In Home Assistant, go to **Settings → Add-ons → Add-on Store → ⋮ → Repositories**, paste your GitHub repository URL, and click **Add**.
3. Click **OpenCode Terminal (Local LLM)** → **Install**.

---

## ⚙️ Step 3: Configure & Launch

1. Open the **Configuration** tab of **OpenCode Terminal (Local LLM)**:
   - **Local LLM Base URL (`llm_base_url`)**: `http://<YOUR_MAIN_PC_IP>:8080/v1`
   - **Model ID (`llm_model`)**: Leave blank (`""`) to auto-detect from `llama-server`!
   - **Context Window Size (`llm_context_window`)**: Match the `-c` value on `llama-server` (default `32768`).
   - **Permission Mode (`permission_mode`)**: `auto` (lets OpenCode create dashboards, edit `automations.yaml`, validate, and hot-reload automatically while keeping backups & secret protection active).
2. Enable **Show in sidebar**, click **Start**, and click **OpenCode** in your Home Assistant sidebar!

---

## 🛠️ Example Prompts & Slash Commands Inside OpenCode

- `/dashboard Create a modern Smart Home dashboard with Sections for Lighting, Climate, and Security using my real rooms and entities`
- `/automation Turn on the living room lights at 60% brightness when motion is detected after sunset, and turn them off after 10 minutes of no motion`
- *"Create an Energy & Climate dashboard in my sidebar with gauges and tile cards for all temperature, humidity, and power sensors."*
- `/health` *(audits configuration, unavailable entities, and recent Core error logs)*
- `/status climate` *(compact status summary)*
- `/reload automations` *(validates YAML and hot-reloads without restarting HA)*

> **Swapped models on your main PC?** Exit or open a shell (`!llama-sync`) and run `llama-sync` — it immediately re-queries `/v1/models` and updates `~/.config/opencode/opencode.json`.

---

## 📂 Repository Structure

```text
opencode-home-assistant/
├── repository.yaml                         # Home Assistant Add-on repository metadata
├── README.md
└── opencode-terminal/                      # OpenCode Terminal (Local LLM) Add-on
    ├── config.yaml                         # Add-on manifest, Ingress, permissions & llama.cpp options
    ├── Dockerfile                          # Debian Bookworm + ttyd, tmux, ha CLI, yq, and opencode
    ├── DOCS.md                             # In-app Add-on documentation
    ├── CHANGELOG.md                        # Release history
    ├── translations/
    │   └── en.yaml                         # UI labels for Add-on configuration tab
    ├── harness/                            # Home Assistant OpenCode Harness (~/.config/opencode)
    │   ├── AGENTS.md                       # Core Home Assistant instructions for local LLMs
    │   ├── rules/
    │   │   └── ha-yaml-standards.md        # YAML !include & Jinja2 templating standards
    │   ├── plugins/
    │   │   └── ha-harness.js               # Native OpenCode safety, backup & YAML-lint plugin
    │   ├── commands/                       # OpenCode TUI slash commands (/dashboard, /automation, etc.)
    │   ├── skills/                         # 6 specialized Home Assistant skills
    │   └── hooks/                          # Entity cache warmer & backup shell hooks
    └── rootfs/
        ├── etc/cont-init.d/
        │   └── 00-setup-opencode.sh        # Persistent storage, harness & llama-sync installer
        ├── etc/services.d/ttyd/
        │   ├── run                         # ttyd Ingress service runner
        │   └── finish
        ├── usr/local/bin/
        │   ├── ha-api                      # Live HA REST + WebSocket Lovelace Dashboard CLI
        │   ├── llama-sync                  # Auto-discovers llama.cpp /v1/models -> opencode.json
        │   ├── opencode-entrypoint         # Terminal banner, tmux & opencode launcher
        │   ├── prepare-ttyd-ui             # Injects mobile scroll & OSC 52 helper into ttyd
        │   └── register-ha-sidebar-icon    # Registers custom OpenCode icon in HA sidebar
        └── usr/share/ttyd/
            ├── opencode-ha-sidebar-icon.js # Custom OpenCode vector icon for HA sidebar
            └── opencode-ttyd-helper.js     # Wrapped link click, touch scroll & toolbar helper
```

---

## 📄 License

MIT License — see [LICENSE](LICENSE). Originally based on [`AssafMiron/antigravity-home-assistant`](https://github.com/AssafMiron/antigravity-home-assistant).

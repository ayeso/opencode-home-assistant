#!/usr/bin/with-contenv bashio
# ==============================================================================
# Home Assistant Add-on: OpenCode Terminal (Local LLM)
# Configures persistent storage, installs/updates OpenCode CLI (`opencode`),
# syncs local llama.cpp models, and links the Home Assistant harness into
# ~/.config/opencode/
# ==============================================================================

bashio::log.info "Initializing OpenCode Terminal (Local LLM) for Home Assistant..."

# 1. Set up persistent directories on /data
mkdir -p /data/.config/opencode
mkdir -p /data/.local/share/opencode
mkdir -p /data/.cache/opencode
mkdir -p /data/.local/bin
mkdir -p /data/backups
mkdir -p /root/.config
mkdir -p /root/.local/share
mkdir -p /root/.cache

# Link OpenCode config, session data, cache, and user binaries to persistent /data storage
for pair in \
    "/root/.config/opencode:/data/.config/opencode" \
    "/root/.local/share/opencode:/data/.local/share/opencode" \
    "/root/.cache/opencode:/data/.cache/opencode"
do
    link_path="${pair%%:*}"
    target_path="${pair#*:}"
    if [ ! -L "${link_path}" ]; then
        rm -rf "${link_path}"
        ln -s "${target_path}" "${link_path}"
    fi
done

if [ ! -L /root/.local/bin ]; then
    if [ -d /root/.local/bin ]; then
        cp -rn /root/.local/bin/* /data/.local/bin/ 2>/dev/null || true
        rm -rf /root/.local/bin
    fi
    ln -s /data/.local/bin /root/.local/bin
fi

# 2. Install or update OpenCode CLI (`opencode`) without blocking stdin or boot
install_opencode_safely() {
    local installer
    installer=$(mktemp /tmp/opencode-install.XXXXXX.sh)
    if curl -fsSL --connect-timeout 10 https://opencode.ai/install -o "${installer}" \
        && OPENCODE_INSTALL_DIR=/data/.local/bin timeout 60 bash "${installer}" --no-modify-path </dev/null >/dev/null 2>&1; then
        rm -f "${installer}"
        return 0
    fi
    rm -f "${installer}"
    return 1
}

OPENCODE_AUTO_UPDATE=$(bashio::config 'opencode_auto_update')
if [ ! -x "/root/.local/bin/opencode" ] && ! command -v opencode >/dev/null 2>&1; then
    bashio::log.info "Installing OpenCode CLI (opencode)..."
    if install_opencode_safely; then
        bashio::log.info "OpenCode CLI installed successfully."
    else
        bashio::log.warning "Could not download OpenCode CLI at startup. You can install it manually inside the terminal."
    fi
elif [ "${OPENCODE_AUTO_UPDATE}" = "true" ]; then
    bashio::log.info "Checking for OpenCode CLI updates in background..."
    (install_opencode_safely || true) </dev/null >/dev/null 2>&1 &
fi

# 3. Install the Home Assistant Harness into ~/.config/opencode/
# Using ~/.config/opencode keeps /homeassistant clean while allowing project overrides
bashio::log.info "Installing Home Assistant Harness into ~/.config/opencode/..."
mkdir -p /root/.config/opencode/rules
mkdir -p /root/.config/opencode/skills
mkdir -p /root/.config/opencode/commands
mkdir -p /root/.config/opencode/agents
mkdir -p /root/.config/opencode/plugins
mkdir -p /root/.config/opencode/hooks

cp -rf /opt/ha-opencode-harness/AGENTS.md /root/.config/opencode/AGENTS.md
cp -rf /opt/ha-opencode-harness/rules/* /root/.config/opencode/rules/
cp -rf /opt/ha-opencode-harness/skills/* /root/.config/opencode/skills/
cp -rf /opt/ha-opencode-harness/commands/* /root/.config/opencode/commands/
cp -rf /opt/ha-opencode-harness/agents/* /root/.config/opencode/agents/
cp -rf /opt/ha-opencode-harness/hooks/* /root/.config/opencode/hooks/
chmod +x /root/.config/opencode/hooks/*.sh

# Enable or disable safety plugin & hooks based on add-on configuration
ENABLE_HOOKS=$(bashio::config 'enable_safety_hooks')
if [ "${ENABLE_HOOKS}" = "true" ]; then
    cp -f /opt/ha-opencode-harness/plugins/ha-harness.js /root/.config/opencode/plugins/ha-harness.js
    cp -f /opt/ha-opencode-harness/hooks.json /root/.config/opencode/hooks.json
    bashio::log.info "Home Assistant OpenCode safety plugin & YAML backup hooks enabled."
else
    rm -f /root/.config/opencode/plugins/ha-harness.js
    rm -f /root/.config/opencode/hooks.json
    bashio::log.info "Home Assistant safety hooks disabled by configuration."
fi

# 4. Configure environment variables & local llama.cpp provider
LLM_BACKEND_VAL=$(bashio::config 'llm_backend')
LLM_BASE_URL_VAL=$(bashio::config 'llm_base_url')
LLM_MODEL_VAL=$(bashio::config 'llm_model')
LLM_REASONING_VAL=$(bashio::config 'llm_reasoning')
LLM_VISION_VAL=$(bashio::config 'llm_vision')
LLM_CTX_VAL=$(bashio::config 'llm_context_window')
LLM_MAX_OUT_VAL=$(bashio::config 'llm_max_output_tokens')
LLM_API_KEY_VAL=$(bashio::config 'llm_api_key')
SEC_LLM_URL_VAL=$(bashio::config 'secondary_llm_base_url')
SEC_LLM_KEY_VAL=$(bashio::config 'secondary_llm_api_key')
HA_LLAT_VAL=$(bashio::config 'ha_access_token')
AUTO_BACKUP_VAL=$(bashio::config 'auto_backup_before_edit')
PERM_MODE_VAL=$(bashio::config 'permission_mode')
WORK_DIR_VAL=$(bashio::config 'working_directory')
AUTO_LAUNCH_VAL=$(bashio::config 'auto_launch_opencode')
USE_TMUX_VAL=$(bashio::config 'use_tmux')

[ "${LLM_MODEL_VAL}" = "null" ] && LLM_MODEL_VAL=""
[ "${LLM_API_KEY_VAL}" = "null" ] && LLM_API_KEY_VAL=""
[ "${SEC_LLM_URL_VAL}" = "null" ] && SEC_LLM_URL_VAL=""
[ "${SEC_LLM_KEY_VAL}" = "null" ] && SEC_LLM_KEY_VAL=""

# Store optional API keys in restricted files (0600) rather than world-readable profile script
if [ -n "${LLM_API_KEY_VAL}" ]; then
    umask 077
    printf "%s" "${LLM_API_KEY_VAL}" > /root/.config/opencode/.llm_api_key
    umask 022
    bashio::log.info "Configured primary LLM API key in restricted storage."
else
    rm -f /root/.config/opencode/.llm_api_key
fi

if [ -n "${SEC_LLM_KEY_VAL}" ]; then
    umask 077
    printf "%s" "${SEC_LLM_KEY_VAL}" > /root/.config/opencode/.secondary_llm_api_key
    umask 022
    bashio::log.info "Configured secondary LLM API key in restricted storage."
else
    rm -f /root/.config/opencode/.secondary_llm_api_key
fi

[ "${HA_LLAT_VAL}" = "null" ] && HA_LLAT_VAL=""
if [ -n "${HA_LLAT_VAL}" ]; then
    umask 077
    printf "%s" "${HA_LLAT_VAL}" > /root/.config/opencode/.ha_access_token
    umask 022
    bashio::log.info "Configured Home Assistant Long-Lived Access Token for live dashboard screenshots."
else
    rm -f /root/.config/opencode/.ha_access_token
fi

# Ensure live Home Assistant config mount (/homeassistant) is used and symlink /config for compatibility
if [ -d "/homeassistant" ]; then
    if [ ! -e "/config" ]; then
        ln -s /homeassistant /config 2>/dev/null || true
    elif [ -d "/config" ] && [ ! -f "/config/configuration.yaml" ]; then
        rmdir /config 2>/dev/null && ln -s /homeassistant /config 2>/dev/null || true
    fi
    if [ "${WORK_DIR_VAL}" = "/config" ] && [ ! -f "/config/configuration.yaml" ]; then
        WORK_DIR_VAL="/homeassistant"
    fi
fi

cat <<EOF > /etc/profile.d/opencode-ha.sh
export PATH="/root/.opencode/bin:/root/.local/bin:/usr/local/bin:\${PATH}"
export SUPERVISOR_TOKEN="${SUPERVISOR_TOKEN:-}"
export HASSIO_TOKEN="${SUPERVISOR_TOKEN:-}"
export HA_AUTO_BACKUP="${AUTO_BACKUP_VAL}"
export OPENCODE_LLM_BACKEND="${LLM_BACKEND_VAL}"
export OPENCODE_LLM_BASE_URL="${LLM_BASE_URL_VAL}"
export OPENCODE_LLM_MODEL="${LLM_MODEL_VAL}"
export OPENCODE_LLM_REASONING="${LLM_REASONING_VAL}"
export OPENCODE_LLM_VISION="${LLM_VISION_VAL}"
export OPENCODE_LLM_CONTEXT_WINDOW="${LLM_CTX_VAL}"
export OPENCODE_LLM_MAX_OUTPUT="${LLM_MAX_OUT_VAL}"
export OPENCODE_SECONDARY_LLM_BASE_URL="${SEC_LLM_URL_VAL}"
export OPENCODE_PERMISSION_MODE="${PERM_MODE_VAL}"
export OPENCODE_ENABLE_HOOKS="${ENABLE_HOOKS}"
export OPENCODE_WORK_DIR="${WORK_DIR_VAL}"
export OPENCODE_AUTO_LAUNCH="${AUTO_LAUNCH_VAL}"
export OPENCODE_USE_TMUX="${USE_TMUX_VAL}"
export COLORTERM="truecolor"
export MALLOC_ARENA_MAX="2"
export BUN_CONCURRENCY="1"
EOF
chmod +x /etc/profile.d/opencode-ha.sh

# Remove any bloated OpenCode workspace git snapshots from prior runs (prevents OOM on multi-GB home-assistant_v2.db)
rm -rf /data/.local/share/opencode/snapshot /root/.local/share/opencode/snapshot 2>/dev/null || true

# Seed a lightweight .ignore in /homeassistant (if absent) so ripgrep / OpenCode file indexing skips multi-GB DBs, backups & HACS JS bundles
if [ -d "/homeassistant" ] && [ ! -f "/homeassistant/.ignore" ]; then
    cat <<'IGNEOF' > /homeassistant/.ignore
*.db
*.db-*
*.sqlite*
*.log*
*.tar
*.tar.gz
*.tgz
*.zip
.storage/
backups/
deps/
tts/
media/
www/community/
custom_components/
.cloud/
__pycache__/
IGNEOF
fi

# 5. Discover active Strata / llama.cpp model(s) and generate ~/.config/opencode/opencode.json
if [ -x /usr/local/bin/llama-sync ]; then
    bashio::log.info "Syncing local LLM configuration via llama-sync..."
    /usr/local/bin/llama-sync || bashio::log.warning "llama-sync completed with warnings."
fi

# Warm up entity cache at container boot
if [ -x /root/.config/opencode/hooks/session_start.sh ]; then
    (/root/.config/opencode/hooks/session_start.sh </dev/null >/dev/null 2>&1 || true) &
fi

# 6. Configure tmux for persistent sessions, 50,000-line auto-exiting scrollback, and OSC 52 clipboard
cat <<EOF > /root/.tmux.conf
set -g mouse on
set -g set-clipboard on
set -g allow-passthrough on
set -as terminal-features ',*:clipboard'
set -ag terminal-overrides ',*:Ms=\E]52;%p1%s;%p2%s\007'
set -g history-limit 50000
set -g default-terminal "xterm-256color"
set -ga terminal-overrides ",*256col*:Tc"

# Auto-exiting scroll/copy mode via mouse wheel or mobile touch gestures (3 lines/tick)
bind -n WheelUpPane if-shell -F -t = "#{mouse_any_flag}" "send-keys -M" "if-shell -F -t = '#{pane_in_mode}' 'send-keys -M' 'select-pane -t =; copy-mode -e; send-keys -M'"
bind -n WheelDownPane if-shell -F -t = "#{mouse_any_flag}" "send-keys -M" "if-shell -F -t = '#{pane_in_mode}' 'send-keys -M' ''"
bind -T copy-mode WheelUpPane select-pane \; send-keys -X -N 3 scroll-up
bind -T copy-mode WheelDownPane select-pane \; send-keys -X -N 3 scroll-down
bind -T copy-mode-vi WheelUpPane select-pane \; send-keys -X -N 3 scroll-up
bind -T copy-mode-vi WheelDownPane select-pane \; send-keys -X -N 3 scroll-down
bind -T copy-mode MouseDragEnd1Pane send-keys -X copy-pipe-and-cancel
bind -T copy-mode-vi MouseDragEnd1Pane send-keys -X copy-pipe-and-cancel

# Dedicated user-keys for web toolbar paging & bottom jump without leaking keys into TUI apps
set -s user-keys[0] "\e[998~"
set -s user-keys[1] "\e[997~"
set -s user-keys[2] "\e[999~"
bind -n User0 copy-mode -eu
bind -n User1 if-shell -F "#{pane_in_mode}" "send-keys -X page-down" ""
bind -n User2 if-shell -F "#{pane_in_mode}" "send-keys -X cancel" ""
bind -T copy-mode User0 send-keys -X page-up
bind -T copy-mode User1 send-keys -X page-down
bind -T copy-mode User2 send-keys -X cancel
bind -T copy-mode-vi User0 send-keys -X page-up
bind -T copy-mode-vi User1 send-keys -X page-down
bind -T copy-mode-vi User2 send-keys -X cancel

set -g status-bg "#0f766e"
set -g status-fg "#ffffff"
set -g status-left " [OpenCode HA] "
set -g status-left-length 20
set -g status-right "#{?pane_in_mode,#[bg=#f0883e fg=#0f1419 bold] SCROLL #[default] ,}${WORK_DIR_VAL} | %H:%M "
EOF

bashio::log.info "OpenCode Terminal initialization complete."

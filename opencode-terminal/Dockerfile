ARG BUILD_ARCH=amd64
FROM ghcr.io/home-assistant/${BUILD_ARCH}-base-debian:bookworm

LABEL \
    org.opencontainers.image.title="Home Assistant Add-on: OpenCode Terminal (Local LLM)" \
    org.opencontainers.image.description="OpenCode CLI web terminal powered by local llama.cpp with Home Assistant harness for automatic dashboards, automations, and diagnostics." \
    org.opencontainers.image.source="https://github.com/local/opencode-home-assistant" \
    org.opencontainers.image.licenses="MIT"

SHELL ["/bin/bash", "-o", "pipefail", "-c"]

ARG BUILD_ARCH=amd64
ARG TTYD_VERSION=1.7.7
ARG HA_CLI_VERSION=4.32.0

# Install core system utilities, Python, Node, jq, yq, tmux, git, sqlite3
RUN apt-get update && apt-get install -y --no-install-recommends \
    bash \
    bsdextrautils \
    ca-certificates \
    chromium \
    curl \
    fonts-liberation \
    fonts-noto-color-emoji \
    git \
    jq \
    less \
    locales \
    nano \
    nodejs \
    npm \
    openssh-client \
    procps \
    python3 \
    python3-pip \
    python3-venv \
    python3-yaml \
    ripgrep \
    sqlite3 \
    tmux \
    tzdata \
    unzip \
    vim \
    wget \
    && sed -i -e 's/# en_US.UTF-8 UTF-8/en_US.UTF-8 UTF-8/' /etc/locale.gen \
    && locale-gen \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

ENV LANG=en_US.UTF-8 \
    LANGUAGE=en_US:en \
    LC_ALL=en_US.UTF-8 \
    HOME=/root \
    PATH="/root/.opencode/bin:/root/.local/bin:/usr/local/bin:${PATH}"

# Install ttyd binary for web terminal over Ingress
RUN case "${BUILD_ARCH}" in \
        amd64) TTYD_ARCH="x86_64" ;; \
        aarch64) TTYD_ARCH="aarch64" ;; \
        *) echo "Unsupported architecture: ${BUILD_ARCH}" && exit 1 ;; \
    esac \
    && curl -fsSL "https://github.com/tsl0922/ttyd/releases/download/${TTYD_VERSION}/ttyd.${TTYD_ARCH}" -o /usr/local/bin/ttyd \
    && chmod +x /usr/local/bin/ttyd

# Install Official Home Assistant CLI (`ha`)
RUN curl -fsSL "https://github.com/home-assistant/cli/releases/download/${HA_CLI_VERSION}/ha_${BUILD_ARCH}" -o /usr/local/bin/ha \
    && chmod +x /usr/local/bin/ha

# Install yq for YAML manipulation and linting
RUN case "${BUILD_ARCH}" in \
        amd64) YQ_ARCH="amd64" ;; \
        aarch64) YQ_ARCH="arm64" ;; \
        *) YQ_ARCH="amd64" ;; \
    esac \
    && curl -fsSL "https://github.com/mikefarah/yq/releases/latest/download/yq_linux_${YQ_ARCH}" -o /usr/local/bin/yq \
    && chmod +x /usr/local/bin/yq

# Install yamllint for YAML validation
RUN pip3 install --no-cache-dir --break-system-packages yamllint requests

# Pre-install OpenCode CLI (`opencode`) standalone binary during image build
# and keep a bundled copy in /usr/local/bin/opencode
RUN (OPENCODE_INSTALL_DIR=/usr/local/bin curl -fsSL https://opencode.ai/install -o /tmp/opencode-install.sh \
    && OPENCODE_INSTALL_DIR=/usr/local/bin bash /tmp/opencode-install.sh --no-modify-path </dev/null \
    && rm -f /tmp/opencode-install.sh \
    && if [ -x /root/.opencode/bin/opencode ] && [ ! -x /usr/local/bin/opencode ]; then cp -f /root/.opencode/bin/opencode /usr/local/bin/opencode; fi \
    && chmod +x /usr/local/bin/opencode 2>/dev/null) || true

# Copy the Home Assistant OpenCode Harness into /opt/ha-opencode-harness
COPY harness/ /opt/ha-opencode-harness/

# Copy rootfs (s6-overlay init scripts, ttyd service, helper binaries)
COPY rootfs/ /

RUN chmod +x \
    /etc/cont-init.d/00-setup-opencode.sh \
    /etc/services.d/ttyd/run \
    /etc/services.d/ttyd/finish \
    /usr/local/bin/opencode-entrypoint \
    /usr/local/bin/ingress-proxy.js \
    /usr/local/bin/llama-sync \
    /usr/local/bin/ha-api \
    /usr/local/bin/ha-ws-tool \
    /usr/local/bin/ha-screenshot \
    /usr/local/bin/prepare-ttyd-ui \
    /usr/local/bin/register-ha-sidebar-icon \
    /opt/ha-opencode-harness/hooks/*.sh \
    /opt/ha-opencode-harness/skills/ha-diagnostics/scripts/*.sh \
    && ln -sf /usr/local/bin/llama-sync /usr/local/bin/strata-sync \
    && ln -sf /usr/local/bin/llama-sync /usr/local/bin/llm-sync \
    && /usr/local/bin/prepare-ttyd-ui || true

WORKDIR /homeassistant

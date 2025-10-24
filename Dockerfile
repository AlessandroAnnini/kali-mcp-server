# Optimized Kali Linux MCP Server Dockerfile
# Multi-stage build for smaller final image
FROM kalilinux/kali-rolling AS builder

# Install build dependencies in one layer
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        wget \
        unzip \
        ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Download and prepare Nuclei (in builder stage)
RUN wget -q https://github.com/projectdiscovery/nuclei/releases/download/v3.1.0/nuclei_3.1.0_linux_amd64.zip && \
    unzip -q nuclei_3.1.0_linux_amd64.zip && \
    chmod +x nuclei && \
    rm nuclei_3.1.0_linux_amd64.zip

# Download and prepare OWASP ZAP (use latest stable version)
RUN wget -q https://github.com/zaproxy/zaproxy/releases/download/v2.15.0/ZAP_2.15.0_Linux.tar.gz && \
    tar -xzf ZAP_2.15.0_Linux.tar.gz && \
    rm ZAP_2.15.0_Linux.tar.gz

# Final stage
FROM kalilinux/kali-rolling

# Set environment variables
ENV DEBIAN_FRONTEND=noninteractive \
    LANG=C.UTF-8 \
    PATH="/root/.cargo/bin:/usr/local/bin:$PATH"

# Single RUN command for all apt packages (reduces layers and image size)
# Organized by category for maintainability
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        # Core network security tools (required for MCP)
        nmap \
        nikto \
        dirb \
        gobuster \
        sqlmap \
        hydra \
        wpscan \
        # WiFi security tools
        aircrack-ng \
        wireless-tools \
        iw \
        macchanger \
        reaver \
        wifite \
        hcxdumptool \
        hcxtools \
        # Network utilities
        netcat-traditional \
        curl \
        wget \
        net-tools \
        iproute2 \
        tcpdump \
        dnsmasq \
        # Development tools
        python3 \
        python3-pip \
        python3-dev \
        build-essential \
        git \
        # Python packages (available via apt - faster and smaller)
        python3-requests \
        python3-cryptography \
        python3-scapy \
        python3-bs4 \
        # Security testing dependencies
        libnfnetlink-dev \
        libnetfilter-queue-dev \
        testssl.sh \
        jq \
        openssl \
        # Java for OWASP ZAP (headless only - smaller)
        default-jre-headless \
        # Node.js for retire.js
        npm \
        # Mullvad VPN dependencies
        ca-certificates \
        gnupg \
    && \
    # Install Mullvad VPN (skip systemd integration for Docker)
    curl -fsSLo /usr/share/keyrings/mullvad-keyring.asc https://repository.mullvad.net/deb/mullvad-keyring.asc && \
    echo "deb [signed-by=/usr/share/keyrings/mullvad-keyring.asc arch=$(dpkg --print-architecture)] https://repository.mullvad.net/deb/stable stable main" > /etc/apt/sources.list.d/mullvad.list && \
    apt-get update && \
    # Install Mullvad without post-install scripts (systemctl not available in containers)
    apt-get download mullvad-vpn && \
    dpkg --unpack mullvad-vpn*.deb && \
    rm -f /var/lib/dpkg/info/mullvad-vpn.postinst && \
    dpkg --configure mullvad-vpn && \
    apt-get install -yf && \
    rm -f mullvad-vpn*.deb && \
    # Install retire.js globally
    npm install -g --no-audit --no-fund retire && \
    npm cache clean --force && \
    # Install Python packages not available via apt
    pip3 install --no-cache-dir --break-system-packages \
        pyjwt \
        jwt \
        python-jose \
        netfilterqueue \
        python-dotenv && \
    # Install uv for fast Python package management
    curl -LsSf https://astral.sh/uv/install.sh | sh && \
    # Comprehensive cleanup to reduce image size
    apt-get autoremove -y && \
    apt-get clean && \
    rm -rf \
        /var/lib/apt/lists/* \
        /tmp/* \
        /var/tmp/* \
        /root/.cache/* \
        /var/cache/apt/archives/* \
        /usr/share/doc/* \
        /usr/share/man/* \
        /usr/share/locale/* \
        /var/log/* && \
    # Create log directory for services
    mkdir -p /var/log

# Copy Nuclei from builder stage
COPY --from=builder /nuclei /usr/local/bin/nuclei
RUN chmod +x /usr/local/bin/nuclei && \
    nuclei -update-templates && \
    # Clean up nuclei templates cache if needed
    rm -rf /root/.cache/nuclei || true

# Copy OWASP ZAP from builder stage
COPY --from=builder /ZAP_2.15.0 /opt/ZAP_2.15.0
RUN ln -s /opt/ZAP_2.15.0/zap.sh /usr/local/bin/zap && \
    chmod +x /opt/ZAP_2.15.0/zap.sh && \
    # Create zap-cli wrapper if the original doesn't exist
    if [ ! -f /opt/ZAP_2.15.0/zap-cli.py ]; then \
        echo '#!/bin/bash' > /usr/local/bin/zap-cli && \
        echo 'exec /opt/ZAP_2.15.0/zap.sh "$@"' >> /usr/local/bin/zap-cli && \
        chmod +x /usr/local/bin/zap-cli; \
    else \
        ln -s /opt/ZAP_2.15.0/zap-cli.py /usr/local/bin/zap-cli && \
        chmod +x /usr/local/bin/zap-cli; \
    fi

# Create Mullvad configuration script
# This will be overridden by environment variables at runtime
RUN printf '#!/bin/bash\n\
set -e\n\
\n\
# Get account number from environment or use placeholder\n\
ACCOUNT="${MULLVAD_ACCOUNT_NUMBER:-}"\n\
\n\
if [ -n "$ACCOUNT" ] && [ "$ACCOUNT" != "YOUR_16_DIGIT_ACCOUNT_NUMBER" ]; then\n\
    echo "Configuring Mullvad VPN with provided account..."\n\
    mullvad account login "$ACCOUNT" 2>/dev/null || true\n\
    mullvad relay set location "${MULLVAD_DEFAULT_SERVER:-se}" 2>/dev/null || true\n\
    mullvad lockdown-mode set on 2>/dev/null || true\n\
    mullvad lan set allow 2>/dev/null || true\n\
    echo "Mullvad VPN configured"\n\
else\n\
    echo "No Mullvad account configured. Set MULLVAD_ACCOUNT_NUMBER environment variable."\n\
fi\n' > /usr/local/bin/configure-mullvad.sh && \
    chmod +x /usr/local/bin/configure-mullvad.sh

# Create non-root user for security
RUN useradd -m -s /bin/bash kaliuser && \
    mkdir -p /home/kaliuser/.config && \
    chown -R kaliuser:kaliuser /home/kaliuser

# Set working directory
WORKDIR /tools

# Switch to non-root user
USER kaliuser

# Install uv for kaliuser
RUN curl -LsSf https://astral.sh/uv/install.sh | sh
ENV PATH="/home/kaliuser/.cargo/bin:$PATH"

# Health check (optional - checks if key tools are available)
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD command -v nmap && command -v sqlmap && command -v nuclei || exit 1

# Default command
CMD ["/bin/bash"]

# Labels for metadata
LABEL maintainer="Kali MCP Server" \
      description="Kali Linux security tools accessible via MCP" \
      version="0.2.0"

#!/usr/bin/env bash
set -euo pipefail

### === CONFIG ===
DEMO_USER="${SUDO_USER:-$USER}"
HOME_DIR="$(getent passwd "$DEMO_USER" | cut -d: -f6)"
ACA_API_DIR="$HOME_DIR/ACA_API"
ACA_TEST_DIR="$HOME_DIR/ACA_Test"
VENV_DIR="$HOME_DIR/aca_env"
PORTABLE_LABEL="UbuntuPortable"           # your 128GB USB label
PORTABLE_MOUNT="/media/$DEMO_USER/$PORTABLE_LABEL"
SERVICE_NAME="aca-api"
BIND_HOST="127.0.0.1"
BIND_PORT="8000"
REQUIREMENTS_FILE="$ACA_API_DIR/server/requirements.txt"
REQ_CACHE="$PORTABLE_MOUNT/requirements_cache"   # optional offline wheels cache

log() { printf "\n\033[1;32m[INFO]\033[0m %s\n" "$*"; }
warn(){ printf "\n\033[1;33m[WARN]\033[0m %s\n" "$*"; }
err() { printf "\n\033[1;31m[ERR]\033[0m %s\n" "$*"; exit 1; }

need_root() { [ "$(id -u)" -eq 0 ] || err "Run with sudo: sudo $0"; }

detect_gpu() {
  if command -v nvidia-smi >/dev/null 2>&1; then
    nvidia-smi || true
    return
  fi
  log "Detecting recommended NVIDIA drivers…"
  ubuntu-drivers devices || true
}

install_nvidia() {
  if command -v nvidia-smi >/dev/null 2>&1; then
    log "NVIDIA driver already present."; return
  fi
  log "Installing recommended NVIDIA driver (autoinstall)…"
  ubuntu-drivers autoinstall || warn "autoinstall returned non-zero (may be OK on older GPUs)."
  log "Reboot recommended after driver install."
}

base_packages() {
  log "Updating apt and installing base packages…"
  apt update -y
  apt upgrade -y
  apt install -y python3-venv python3-pip git curl jq
}

copy_from_portable() {
  if [ -d "$PORTABLE_MOUNT" ]; then
    log "Portable drive found at $PORTABLE_MOUNT"
    if [ -d "$PORTABLE_MOUNT/ACA_API" ]; then
      rsync -a --delete "$PORTABLE_MOUNT/ACA_API/" "$ACA_API_DIR/" || true
    fi
    if [ -d "$PORTABLE_MOUNT/ACA_Test" ]; then
      rsync -a --delete "$PORTABLE_MOUNT/ACA_Test/" "$ACA_TEST_DIR/" || true
    fi
  else
    warn "Portable drive not mounted at $PORTABLE_MOUNT; skipping copy."
  fi

  mkdir -p "$ACA_API_DIR" "$ACA_TEST_DIR"
  chown -R "$DEMO_USER:$DEMO_USER" "$ACA_API_DIR" "$ACA_TEST_DIR"
}

create_venv_install_reqs() {
  log "Creating Python venv at $VENV_DIR…"
  sudo -u "$DEMO_USER" python3 -m venv "$VENV_DIR"
  # Prefer offline cache if present
  if [ -d "$REQ_CACHE" ]; then
    log "Installing requirements using offline cache at $REQ_CACHE…"
    sudo -u "$DEMO_USER" bash -lc "source '$VENV_DIR/bin/activate' && pip install --no-index --find-links '$REQ_CACHE' -r '$REQUIREMENTS_FILE'"
  else
    log "Installing requirements from PyPI (requires internet)."
    sudo -u "$DEMO_USER" bash -lc "source '$VENV_DIR/bin/activate' && pip install -r '$REQUIREMENTS_FILE'"
  fi
}

disable_networking() {
  # Safe offline mode for demo (optional)
  if command -v nmcli >/dev/null 2>&1; then
    log "Disabling Wi-Fi and WWAN radios for offline demo (you can re-enable later)…"
    nmcli radio all off || true
  fi
}

write_systemd_service() {
  log "Installing systemd service $SERVICE_NAME (optional auto-start)…"
  cat >/etc/systemd/system/${SERVICE_NAME}.service <<EOF
[Unit]
Description=ACA API (FastAPI, offline, PUF)
After=network-online.target
Wants=network-online.target

[Service]
User=$DEMO_USER
Group=$DEMO_USER
WorkingDirectory=$ACA_API_DIR
Environment="PATH=$VENV_DIR/bin"
ExecStart=$VENV_DIR/bin/python -m uvicorn server.main:app --host $BIND_HOST --port $BIND_PORT
Restart=on-failure
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF

  systemctl daemon-reload
  systemctl enable ${SERVICE_NAME}.service
  systemctl restart ${SERVICE_NAME}.service
  sleep 1
  systemctl --no-pager --full status ${SERVICE_NAME}.service || true
}

quick_launch_manual() {
  log "Quick manual launch (screen) — useful before enabling systemd…"
  # Create a helper script for the user
  cat >"$HOME_DIR/run_aca_api.sh" <<'EOS'
#!/usr/bin/env bash
set -e
source "$HOME/aca_env/bin/activate"
cd "$HOME/ACA_API"
python -m uvicorn server.main:app --host 127.0.0.1 --port 8000
EOS
  chmod +x "$HOME_DIR/run_aca_api.sh"
  chown "$DEMO_USER:$DEMO_USER" "$HOME_DIR/run_aca_api.sh"
  log "Manual start: $HOME_DIR/run_aca_api.sh"
  log "Test: curl -s http://127.0.0.1:8000"
}

harden_fastapi_localonly() {
  # Ensure app binds to localhost in README/notes
  log "ACA API will bind to $BIND_HOST:$BIND_PORT (localhost only)."
}

verify_api() {
  log "Verifying API endpoint…"
  sleep 1
  if curl -fsS "http://$BIND_HOST:$BIND_PORT" >/dev/null 2>&1; then
    log "ACA API online at http://$BIND_HOST:$BIND_PORT"
  else
    warn "API not reachable yet. If you enabled the service, give it a few seconds or check: journalctl -u $SERVICE_NAME -e"
  fi
}

### === MAIN ===
need_root
log "Demo user: $DEMO_USER"
detect_gpu
base_packages
install_nvidia || true
copy_from_portable
create_venv_install_reqs
disable_networking
harden_fastapi_localonly

# Choose ONE: systemd service (auto) OR manual runner
# Comment/uncomment as you prefer:
write_systemd_service
#quick_launch_manual

verify_api

log "Done. For logs: journalctl -u $SERVICE_NAME -f"

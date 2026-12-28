#!/usr/bin/env bash
# robotctl installer — Ubuntu 24.04 / ROS 2 Jazzy
# Usage: ./install.sh [--no-apt] [--uninstall] [--help]
set -uo pipefail

# ---------- config ----------
SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INSTALL_DIR="/usr/local/lib/robotctl"
BIN_DIR="/usr/local/bin"
ROBOTCTL_NAME="robotctl"
DASHBOARD_NAME="dashboard_modern.py"
NO_APT=0
UNINSTALL=0

# ---------- argument parsing ----------
for arg in "$@"; do
  case "$arg" in
    --no-apt)    NO_APT=1 ;;
    --uninstall) UNINSTALL=1 ;;
    -h|--help)
      cat <<'HELP'
robotctl installer

Usage:
  ./install.sh [--no-apt] [--uninstall]

Options:
  --no-apt      Do not attempt to install system packages via apt
  --uninstall   Remove an existing installation and exit
  -h, --help    Show this help
HELP
      exit 0
      ;;
  esac
done

# ---------- color helpers ----------
c_ok()      { printf '  \033[92m✓\033[0m %s\n' "$1"; }
c_warn()    { printf '  \033[93m!\033[0m %s\n' "$1"; }
c_err()     { printf '  \033[91m✗\033[0m %s\n' "$1"; }
c_info()    { printf '    %s\n' "$1"; }
c_section() { printf '\n\033[1m%s\033[0m\n' "$1"; }

FAILED=0
WARNINGS=0

# ---------- sudo escalation ----------
if [[ $EUID -ne 0 ]]; then
  echo "→ re-running with sudo..."
  exec sudo bash "$0" "$@"
fi

# ---------- uninstall path ----------
if [[ $UNINSTALL -eq 1 ]]; then
  c_section "Uninstalling robotctl"
  if [[ -d "$INSTALL_DIR" ]]; then
    rm -rf "$INSTALL_DIR"
    c_ok "removed $INSTALL_DIR"
  fi
  if [[ -e "$BIN_DIR/$ROBOTCTL_NAME" ]]; then
    rm -f "$BIN_DIR/$ROBOTCTL_NAME"
    c_ok "removed $BIN_DIR/$ROBOTCTL_NAME"
  fi
  c_info "user config left intact at ~/.config/robotctl"
  exit 0
fi

# ---------- 1. source files ----------
c_section "1. Source files"

if [[ ! -f "$SRC_DIR/$ROBOTCTL_NAME" ]]; then
  c_err "$SRC_DIR/$ROBOTCTL_NAME not found"
  c_info "run install.sh from the robotctl repository root"
  exit 1
fi
c_ok "found $ROBOTCTL_NAME"

if [[ ! -f "$SRC_DIR/$DASHBOARD_NAME" ]]; then
  c_warn "$DASHBOARD_NAME missing — 'robotctl dashboard' will not work"
  WARNINGS=$((WARNINGS+1))
else
  c_ok "found $DASHBOARD_NAME"
fi

# ---------- 2. OS ----------
c_section "2. System"

if [[ -f /etc/os-release ]]; then
  . /etc/os-release
  echo "  OS: ${PRETTY_NAME:-unknown}"
  case "${ID:-}-${VERSION_ID:-}" in
    ubuntu-24.04) c_ok "Ubuntu 24.04 detected (tested target)" ;;
    ubuntu-*)     c_warn "Ubuntu ${VERSION_ID:-?} detected — tested on 24.04"
                  WARNINGS=$((WARNINGS+1)) ;;
    *)            c_warn "non-Ubuntu system — proceed at your own risk"
                  WARNINGS=$((WARNINGS+1)) ;;
  esac
else
  c_warn "/etc/os-release missing — cannot detect OS"
  WARNINGS=$((WARNINGS+1))
fi

# ---------- 3. ROS 2 ----------
c_section "3. ROS 2"

ROS_DETECTED="${ROS_DISTRO:-}"
if [[ -z "$ROS_DETECTED" ]]; then
  for d in /opt/ros/*; do
    if [[ -d "$d" ]]; then
      ROS_DETECTED="$(basename "$d")"
      break
    fi
  done
fi

if [[ -z "$ROS_DETECTED" ]]; then
  c_warn "no ROS 2 found in /opt/ros/"
  c_info "install ROS 2 first (README section 1.2) or set ROS_DISTRO"
  WARNINGS=$((WARNINGS+1))
elif [[ -f "/opt/ros/$ROS_DETECTED/setup.bash" ]]; then
  c_ok "ROS 2 $ROS_DETECTED"
  case "$ROS_DETECTED" in
    jazzy|iron|rolling)
      c_ok "supported distro" ;;
    humble|foxy|galactic)
      c_warn "$ROS_DETECTED detected — robotctl targets Jazzy/Iron/Rolling"
      c_info "some generated templates (gz-sim plugins) may not work"
      WARNINGS=$((WARNINGS+1)) ;;
    *)
      c_warn "$ROS_DETECTED detected — untested"
      WARNINGS=$((WARNINGS+1)) ;;
  esac
else
  c_warn "ROS 2 $ROS_DETECTED present but setup.bash missing"
  WARNINGS=$((WARNINGS+1))
fi

# ---------- 4. Python deps ----------
c_section "4. Python dependencies"

apt_install() {
  local pkg="$1"
  if [[ "$NO_APT" -eq 1 ]]; then
    c_warn "skipping apt install ($pkg) — --no-apt"
    return 1
  fi
  if ! command -v apt-get >/dev/null 2>&1; then
    c_err "apt-get not available"
    return 1
  fi
  local log
  log="$(mktemp)"
  if DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends "$pkg" >"$log" 2>&1; then
    rm -f "$log"
    return 0
  else
    c_err "apt-get install $pkg failed"
    tail -n 5 "$log" | sed 's/^/      /'
    c_info "try: sudo apt-get update && sudo apt-get install $pkg"
    rm -f "$log"
    return 1
  fi
}

# python3
if command -v python3 >/dev/null 2>&1; then
  c_ok "python3: $(python3 --version 2>&1)"
else
  c_err "python3 not found"
  c_info "run: sudo apt install python3"
  FAILED=$((FAILED+1))
fi

# pyyaml
if python3 -c "import yaml" 2>/dev/null; then
  c_ok "pyyaml"
else
  c_warn "pyyaml missing — attempting apt install"
  if apt_install python3-yaml; then
    if python3 -c "import yaml" 2>/dev/null; then
      c_ok "pyyaml (installed)"
    else
      c_err "pyyaml still missing"
      FAILED=$((FAILED+1))
    fi
  else
    c_err "pyyaml still missing"
    c_info "run: sudo apt install python3-yaml"
    FAILED=$((FAILED+1))
  fi
fi

# PyQt6
if python3 -c "from PyQt6.QtWidgets import QApplication" 2>/dev/null; then
  c_ok "PyQt6"
else
  c_warn "PyQt6 missing — attempting apt install"
  if apt_install python3-pyqt6; then
    if python3 -c "from PyQt6.QtWidgets import QApplication" 2>/dev/null; then
      c_ok "PyQt6 (installed)"
    else
      c_err "PyQt6 still missing"
      FAILED=$((FAILED+1))
    fi
  else
    c_err "PyQt6 still missing"
    c_info "run: sudo apt install python3-pyqt6"
    FAILED=$((FAILED+1))
  fi
fi

# xcb helper (warning only)
if python3 -c "from PyQt6.QtWidgets import QApplication" 2>/dev/null; then
  if dpkg -l libxcb-cursor0 >/dev/null 2>&1; then
    c_ok "libxcb-cursor0"
  else
    c_warn "libxcb-cursor0 missing — dashboard may fail with 'xcb' error"
    c_info "run: sudo apt install libxcb-cursor0 libxcb-xinerama0 libxcb-icccm4"
  fi
fi

# ---------- 5. install files ----------
c_section "5. Installing files"

if mkdir -p "$INSTALL_DIR"; then
  c_ok "directory $INSTALL_DIR"
else
  c_err "cannot create $INSTALL_DIR"
  FAILED=$((FAILED+1))
fi

if install -m 755 "$SRC_DIR/$ROBOTCTL_NAME" "$INSTALL_DIR/$ROBOTCTL_NAME"; then
  c_ok "$INSTALL_DIR/$ROBOTCTL_NAME"
else
  c_err "failed to copy $ROBOTCTL_NAME"
  FAILED=$((FAILED+1))
fi

if [[ -f "$SRC_DIR/$DASHBOARD_NAME" ]]; then
  if install -m 644 "$SRC_DIR/$DASHBOARD_NAME" "$INSTALL_DIR/$DASHBOARD_NAME"; then
    c_ok "$INSTALL_DIR/$DASHBOARD_NAME"
  else
    c_err "failed to copy $DASHBOARD_NAME"
    FAILED=$((FAILED+1))
  fi
fi

if mkdir -p "$BIN_DIR"; then
  if ln -sf "$INSTALL_DIR/$ROBOTCTL_NAME" "$BIN_DIR/$ROBOTCTL_NAME"; then
    c_ok "$BIN_DIR/$ROBOTCTL_NAME → $INSTALL_DIR/$ROBOTCTL_NAME"
  else
    c_err "failed to create symlink"
    FAILED=$((FAILED+1))
  fi
else
  c_err "cannot create $BIN_DIR"
  FAILED=$((FAILED+1))
fi

# ---------- 6. verify ----------
c_section "6. Verification"

if "$BIN_DIR/$ROBOTCTL_NAME" --version >/dev/null 2>&1; then
  VER="$("$BIN_DIR/$ROBOTCTL_NAME" --version 2>&1)"
  c_ok "$BIN_DIR/$ROBOTCTL_NAME reports: $VER"
else
  c_warn "$BIN_DIR/$ROBOTCTL_NAME --version returned non-zero"
  c_info "a dependency above may still be missing"
fi

# ---------- 7. PATH / shadowing ----------
c_section "7. PATH and shadowing"

if [[ -e "$HOME/.local/bin/robotctl" ]]; then
  c_warn "$HOME/.local/bin/robotctl exists and may shadow $BIN_DIR/robotctl"
  c_info "check:   which -a robotctl"
  c_info "remove:  rm -f ~/.local/bin/robotctl"
  WARNINGS=$((WARNINGS+1))
fi

PATH_HAS_BIN=0
if echo ":$PATH:" | grep -q ":$BIN_DIR:"; then
  PATH_HAS_BIN=1
fi

if [[ "$PATH_HAS_BIN" -eq 1 ]]; then
  c_ok "$BIN_DIR is in PATH"
else
  c_warn "$BIN_DIR is not in PATH"
  c_info "add to ~/.bashrc:  export PATH=\"$BIN_DIR:\$PATH\""
  WARNINGS=$((WARNINGS+1))
fi

# ---------- 8. summary ----------
c_section "Summary"

if [[ $FAILED -gt 0 ]]; then
  echo "  $FAILED error(s) — installation incomplete"
  echo "  fix the errors above and re-run: sudo bash install.sh"
  exit 1
fi

if [[ $WARNINGS -gt 0 ]]; then
  echo "  installed with $WARNINGS warning(s) — review them above"
else
  echo "  installed cleanly"
fi

echo ""
echo "  next steps:"
echo "    robotctl --version"
echo "    robotctl dashboard"
echo ""
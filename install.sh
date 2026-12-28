#!/usr/bin/env bash
set -e

SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INSTALL_DIR="/usr/local/lib/robotctl"
BIN_DIR="/usr/local/bin"

if [[ $EUID -ne 0 ]]; then
    echo "→ needs sudo, re-running..."
    exec sudo bash "$0" "$@"
fi

mkdir -p "$INSTALL_DIR"
install -m 755 "$SRC_DIR/robotctl" "$INSTALL_DIR/robotctl"
install -m 644 "$SRC_DIR/dashboard_modern.py" "$INSTALL_DIR/dashboard_modern.py"

ln -sf "$INSTALL_DIR/robotctl" "$BIN_DIR/robotctl"
echo "✓ $BIN_DIR/robotctl → $INSTALL_DIR/robotctl"

echo ""
echo "Checking dependencies..."
command -v python3 >/dev/null && echo "  ✓ python3: $(python3 --version)"  echo "  ✗ python3"
python3 -c "import yaml" 2>/dev/null && echo "  ✓ pyyaml"  echo "  ✗ pyyaml (sudo apt install python3-yaml)"
python3 -c "import PyQt6" 2>/dev/null && echo "  ✓ PyQt6"  echo "  ✗ PyQt6 (pip install --user PyQt6)"
[[ -f "/opt/ros/${ROS_DISTRO:-jazzy}/setup.bash" ]] && echo "  ✓ ROS 2 ${ROS_DISTRO:-jazzy}"  echo "  ✗ ROS 2 not found"

echo ""
echo "Try: robotctl --version"
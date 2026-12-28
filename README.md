# robotctl

> Automate ROS 2 boilerplate so you can focus on robotics.

A small CLI plus a PyQt6 documentation dashboard that manages ROS 2
projects: workspace setup, package/node generation (C++ / Python /
interfaces), automatic CMakeLists.txt and package.xml handling,
URDF-driven launch file generation, and a searchable command reference.

## Quick start

```bash
git clone https://github.com/hatamzadeh86/robotctl.git
cd robotctl
./install.sh
robotctl --version
python3 scripts/healthcheck.py
robotctl dashboard
```

Or jump straight into a project:

```bash
mkdir ~/test_robot && cd ~/test_robot
robotctl init test
robotctl new-pkg math --type cpp
robotctl new-node math math_node
robotctl build
robotctl run math_node --ros-args -p a:=7 -p b:=3
```

---

## Tested versions

| Component | Version            |
|-----------|--------------------|
| Ubuntu    | 24.04 LTS (Noble)  |
| ROS 2     | Jazzy              |
| Gazebo    | Harmonic (8.15.0)  |
| Python    | 3.12               |
| PyQt6     | 6.x                |

## Compatibility

| ROS 2   | Gazebo              | Status           |
|---------|---------------------|------------------|
| Jazzy   | Harmonic            | tested           |
| Iron    | Garden              | expected to work |
| Rolling | Ionic               | expected to work |
| Humble  | Fortress (Ignition) | not supported    |

---

## 1. Requirements

### 1.1 System packages

```bash
sudo apt install -y python3 python3-pip python3-yaml git curl
```

### 1.2 ROS 2 Jazzy (Ubuntu 24.04)

If you don't have ROS 2 yet:

```bash
sudo apt install -y software-properties-common curl
sudo add-apt-repository -y universe

curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu $(. /etc/os-release && echo $UBUNTU_CODENAME) main" | sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null

sudo apt update
sudo apt install -y ros-jazzy-desktop ros-dev-tools
```

### 1.3 ROS 2 packages used by robotctl

```bash
sudo apt install -y ros-jazzy-ros-gz ros-jazzy-ros-gz-bridge ros-jazzy-ros-gz-sim ros-jazzy-cv-bridge ros-jazzy-moveit ros-jazzy-rqt-image-view ros-jazzy-camera-calibration
```

### 1.4 Python packages

install.sh installs missing Python dependencies automatically via apt.
If you want to do it yourself:

```bash
sudo apt install -y python3-yaml python3-pyqt6
```

> Note: on Ubuntu 24.04, pip install --user PyQt6 is blocked by
> PEP 668 ("externally-managed-environment"). Use the apt packages above.

### 1.5 Graphics libs (only if the dashboard fails to start)

If robotctl dashboard complains about the Qt platform plugin xcb:

```bash
sudo apt install -y libxcb-cursor0 libxcb-xinerama0 libxcb-icccm4 libxcb-image0 libxcb-keysyms1 libxcb-render-util0
```

---

## 2. From clone to running (step by step)

### Step 1 — Clone the repository

```bash
git clone https://github.com/hatamzadeh86/robotctl.git
cd robotctl
```

### Step 2 — Install system prerequisites

See Section 1 above. If you already have ROS 2 Jazzy and the listed
packages, you can skip this step.

### Step 3 — Install robotctl system-wide

```bash
./install.sh
```

What it does:

- copies robotctl and dashboard_modern.py to /usr/local/lib/robotctl/
- creates the /usr/local/bin/robotctl symlink
- detects your OS (Ubuntu 24.04 recommended) and ROS 2 distro
- auto-installs missing Python deps (pyyaml, pyqt6, libxcb-cursor0) via apt
- warns if ~/.local/bin/robotctl exists and would shadow the new install
- verifies the install by running robotctl --version

Flags:
| Flag          | Description                                       |
|---------------|---------------------------------------------------|
| --no-apt      | Skip automatic apt installs                       |
| --uninstall   | Remove /usr/local/lib/robotctl and the symlink    |
| -h, --help    | Show help                                         |

After this step robotctl works from any terminal and any directory.

### Step 4 — Verify the installation

```bash
robotctl --version      # -> robotctl 1.0.0
robotctl --help         # list all commands
robotctl dashboard      # opens the PyQt6 docs window
```

### Step 5 — Run the automated health check

```bash
python3 scripts/healthcheck.py
```

The last line must read ALL CHECKS PASSED.

### Step 6 — First project (sanity run)

```bash
mkdir ~/my_robot && cd ~/my_robot
robotctl init my_robot
robotctl new-pkg math --type cpp
robotctl new-node math math_node
robotctl up math_node --ros-args -p a:=20 -p b:=8
```

Expected output:

```text
[INFO] [math_node]: a = 20 , b = 8
[INFO] [math_node]: JAM: 28
[INFO] [math_node]: TAFRIGH: 12
```

### Step 7 — (Optional) Dashboard from a virtual environment

If PyQt6 is installed inside a venv rather than the system Python:

```bash
export ROBOTCTL_PYTHON=/path/to/venv/bin/python
robotctl dashboard
```

---

## 3. Commands

| Command | Description |
|---|---|
| init [name] | create robot.yaml and ws/src |
| use <path> | activate a project |
| current | print the active project path |
| new-pkg <name> --type cpp or python | add a package |
| new-node <pkg> <node> | add a node and generate a source stub |
| sync | regenerate CMakeLists.txt and package.xml |
| auto-deps <pkg> | scan C++ includes and add deps |
| build [--package <name>] | run colcon build --symlink-install |
| run <node> [--ros-args ...] | run one node |
| up <node> | sync, build, run |
| list | list packages and nodes |
| clean | remove build/, install/, log/ |
| gen-urdf | write a sample simple_arm.urdf |
| gen-launch <pkg> <node> --urdf <file> | build a launch file from a URDF |
| add-cv <pkg> <node> | OpenCV node template |
| new-calibration | camera calibration helper |
| add-moveit <pkg> <node> | MoveIt2 node template |
| new-msg <pkg> <name> | custom message interface |
| dashboard | open the PyQt6 documentation dashboard |

Full reference: docs/commands.md.

---

## 4. Environment variables

| Variable | Default | Description |
|---|---|---|
| ROS_DISTRO | jazzy | sources /opt/ros/$ROS_DISTRO/setup.bash |
| ROBOTCTL_PYTHON | auto | python interpreter used for the dashboard |

---

## 5. Health check

```bash
python3 scripts/healthcheck.py
```

The script creates an isolated temporary project, exercises every command
(init, new-pkg, new-node, new-msg, gen-urdf, sync, list), verifies the
generated files, and cleans up afterwards. It never touches your installed
robotctl, your ~/.local/bin, or /usr/local/bin.

Expected output ends with:

```text
ALL CHECKS PASSED
```

---

## 6. Troubleshooting

robot.yaml not found — you are not inside a project. cd into a project
directory, or run robotctl use <path>.

node '<name>' not in robot.yaml — run robotctl new-node <pkg> <name> first.

cv_bridge/cv_bridge.h: No such file — Jazzy renamed the header to .hpp.
The generated CV template uses __has_include and works on both.

build failed after editing robot.yaml — run robotctl sync before robotctl build.

Dashboard fails with qt.qpa.plugin: Could not load the Qt platform plugin xcb — install the graphics libs from Section 1.5.

Gazebo window is white (NVIDIA / hybrid GPUs):

```bash
export QT_QPA_PLATFORM=xcb
sudo ip link set lo multicast on
export GZ_IP=127.0.0.1
```

robotctl: command not found after install.sh — check that /usr/local/bin is in PATH, then close and reopen the terminal.

robotctl: invalid choice: 'dashboard' — you have an older robotctl earlier in PATH (usually ~/.local/bin/robotctl). Check with which -a robotctl, then either:

Option A — move the old one aside:
```bash
mv ~/.local/bin/robotctl ~/.local/bin/robotctl.old
hash -r
```

Option B — put /usr/local/bin first:

```bash
echo 'export PATH="/usr/local/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
```

---

## 7. Uninstall

```bash
sudo bash install.sh --uninstall
rm -rf ~/.config/robotctl
```

---

## 8. License

MIT — see LICENSE.

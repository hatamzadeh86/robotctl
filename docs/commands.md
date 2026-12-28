# robotctl — Command Reference

All commands must be run inside a project (a directory containing
robot.yaml) or from any directory after robotctl use <path>.

## Project

### robotctl init [name]
Creates robot.yaml and ws/src in the current directory and marks it as
the active project.

mkdir my_robot && cd my_robot
robotctl init my_robot


### robotctl use <path>
Switch the active project to <path> (must contain robot.yaml).

### robotctl current
Print the currently active project path.

## Packages & nodes

### robotctl new-pkg <name> --type cpp|python
Adds a package entry in robot.yaml and re-syncs.

### robotctl new-node <pkg> <node>
Adds a node to the package's nodes list, generates the source stub, and
re-syncs.

### robotctl sync
Regenerates CMakeLists.txt / package.xml / setup.py for every package
from robot.yaml. Manual edits to those files are overwritten.

### robotctl auto-deps <pkg>
Scans *.cpp for #include lines and adds missing ROS dependencies
(std_msgs, geometry_msgs, sensor_msgs, cv_bridge, ...) to
robot.yaml.

## Build & run

### robotctl build [--package <name>]
Runs colcon build --symlink-install in ws/.

### robotctl run <node> [--ros-args ...]
Sources ws/install/setup.bash and runs the node from its package.
Arguments after the node name are forwarded verbatim.

### robotctl up <node>
Shortcut for sync → build → run.

### robotctl clean
Deletes ws/build, ws/install, and ws/log.

### robotctl list
Shows all packages and their nodes from robot.yaml.

## Robotics helpers

### robotctl gen-urdf
Writes a sample simple_arm.urdf (2 revolute joints + Gazebo plugins)
to the project root.

### robotctl gen-launch <pkg> <node> --urdf <file> [--render-engine ogre|ogre2]
Parses <file> (URDF), filters fixed joints, and writes
ws/src/<pkg>/launch/<node>.launch.py, which launches:

1. gz sim (with the chosen render engine)
2. ros_gz_sim create for the URDF
3. ros_gz_bridge parameter_bridge for every movable joint's _cmd topic
4. the node itself

Use --render-engine ogre2 when the robot has a camera or LiDAR.

### robotctl add-cv <pkg> <node>
Adds sensor_msgs, cv_bridge, opencv2 to robot.yaml and creates
<node>.cpp — a ready-to-edit OpenCV node subscribed to
/camera/image_raw.

### robotctl new-calibration
Creates calibration/run_calibration.sh + README.md — a helper for
camera_calibration.

### robotctl add-moveit <pkg> <node>
Adds moveit_ros_planning_interface and geometry_msgs, and creates a
MoveGroupInterface template (parameters: x, y, z,
PLANNING_GROUP = "arm_group").

### robotctl new-msg <pkg> <name>
Creates an interface package (rosidl_default_generators) and a
msg/<name>.msg stub. Add your fields manually.

## UI

### robotctl dashboard
Launches the PyQt6 documentation dashboard (dashboard_modern.py). The
dashboard discovers a Python interpreter that can import PyQt6
automatically; override with ROBOTCTL_PYTHON=/path/to/python.
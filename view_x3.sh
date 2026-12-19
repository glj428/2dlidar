#!/bin/bash
set -e
cd "$(dirname "$(readlink -f "$0")")"
source /opt/ros/humble/setup.bash
source install/setup.bash
if [ -z "${DISPLAY:-}" ]; then
 while IFS= read -r entry; do
  case "$entry" in DISPLAY=*|XAUTHORITY=*) export "$entry" ;; esac
 done < <(systemctl --user show-environment)
fi
xdpyinfo >/dev/null 2>&1 || { echo "无法连接上位机图形桌面"; exit 1; }
if pgrep -u "$USER" -f "^.*/ydlidar_ros2_driver_node( |$)" >/dev/null; then
 echo "复用正在运行的 X3 驱动"
else
 setsid ros2 launch ydlidar_ros2_driver x3_ydlidar_launch.py &
 driver_pid=$!
 trap 'kill -INT -- "-$driver_pid" 2>/dev/null || true' EXIT
fi
rviz2 -d src/lidar2d_bringup/rviz/x3_scan.rviz

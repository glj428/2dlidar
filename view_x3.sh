#!/bin/bash
set -e
cd /home/brt/lidar2d_ws
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 launch ydlidar_ros2_driver x3_ydlidar_launch.py &
driver_pid=$!
trap "kill $driver_pid 2>/dev/null || true" EXIT
rviz2 -d src/lidar2d_bringup/rviz/x3_scan.rviz

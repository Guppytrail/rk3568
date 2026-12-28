#!/usr/bin/env bash
# ============================================================
# 40_config/setup_env.sh — 本工程的 ROS2 环境入口
# 用法：source /root/rk3568/ros2_ws/40_config/setup_env.sh
# 注意：本文件被 source，不要 set -e。
# 参考 brain 工程：按自身位置定位工程、自动 source host.env、禁用 user site-packages。
# ============================================================

_THIS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export ROS2_WS="${ROS2_WS:-$(cd "$_THIS_DIR/.." && pwd)}"
unset _THIS_DIR

# 主机级默认值（brain 做法：存在就自动 source；不存在也能直接工作）
if [ -f "$ROS2_WS/40_config/host.env" ]; then
  # shellcheck disable=SC1090
  source "$ROS2_WS/40_config/host.env"
fi

# 避免用户 site-packages 污染，和环境漂移
export PYTHONNOUSERSITE=1

# underlay（系统 ROS2 Humble）
source /opt/ros/humble/setup.bash

# overlay（本工程 colcon build 产物；还没 build 时不存在）
if [ -f "$ROS2_WS/30_ros_ws/install/setup.bash" ]; then
  source "$ROS2_WS/30_ros_ws/install/setup.bash"
fi

# DDS 域号：未设置时用 42；外部已设置则保留
export ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-42}"


#!/usr/bin/env bash
# ============================================================
# build.sh —— 构建整个 ROS2 工作空间（R5）
# 用法：在 ros2_ws 下执行 50_scripts/build.sh
# 作用：colcon build（编译 + 安装到 30_ros_ws/install）
# 注意：只构建，不运行测试、不启动节点。
# ============================================================

set -eo pipefail

# 工程根目录：优先外部 ROS2_WS；否则按脚本位置推断
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="${ROS2_WS:-$(cd "$SCRIPT_DIR/.." && pwd)}"
WS="$ROOT/30_ros_ws"

# 加载系统 ROS2 underlay
source /opt/ros/humble/setup.bash

cd "$WS"

# --symlink-install：Python/launch/config 一般用软链接；C++ 改动仍需重编
# CMAKE_EXPORT_COMPILE_COMMANDS=ON：生成 compile_commands.json 供 IDE 使用
colcon build --symlink-install \
  --cmake-args -DCMAKE_EXPORT_COMPILE_COMMANDS=ON

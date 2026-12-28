#!/usr/bin/env bash
# ============================================================
# build_ws.sh — 构建 ROS2 工作空间（brain 风格命名）
# 用法：50_scripts/build_ws.sh [包名 ...]
#   无参数：构建整个 30_ros_ws；给包名：只构建指定包
# 注意：只构建，不运行测试、不启动节点。
# ============================================================

set -eo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck disable=SC1091
source "$HERE/../40_config/setup_env.sh"
cd "$ROS2_WS/30_ros_ws"

if [ "$#" -gt 0 ]; then
  colcon build --symlink-install --packages-select "$@" \
    --cmake-args -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
else
  colcon build --symlink-install \
    --cmake-args -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
fi


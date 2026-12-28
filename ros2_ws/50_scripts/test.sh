#!/usr/bin/env bash
# ============================================================
# test.sh —— 运行 my_first_pkg 的测试（R5）
# 用法：先 50_scripts/build.sh，再执行 50_scripts/test.sh
# ============================================================

set -eo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="${ROS2_WS:-$(cd "$SCRIPT_DIR/.." && pwd)}"
WS="$ROOT/30_ros_ws"

source /opt/ros/humble/setup.bash
cd "$WS"
if [ -f install/setup.bash ]; then source install/setup.bash; fi

colcon test --packages-select my_first_pkg
colcon test-result --verbose

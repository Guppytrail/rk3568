#!/usr/bin/env bash
# ============================================================
# run_tests.sh — 运行 my_first_pkg 的测试（R5）
# 用法：先 50_scripts/build_ws.sh，再执行 50_scripts/test/run_tests.sh
# ============================================================

set -eo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck disable=SC1091
source "$HERE/../../40_config/setup_env.sh"
cd "$ROS2_WS/30_ros_ws"

colcon test --packages-select my_first_pkg
colcon test-result --verbose


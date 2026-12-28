#!/usr/bin/env bash
# ============================================================
# start_sensor_health.sh — 启动传感器仿真 + 健康监控 + 消费链（R5）
# 用法：50_scripts/bringup/start_sensor_health.sh [ros2 launch 参数...]
# 前台运行；Ctrl-C 结束 launch 启动的所有节点；R6 systemd 调用本脚本。
# ============================================================

set -eo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck disable=SC1091
source "$HERE/../../40_config/setup_env.sh"
exec ros2 launch my_first_pkg sensor_health.launch.py "$@"


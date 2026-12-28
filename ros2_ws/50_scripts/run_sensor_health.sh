#!/usr/bin/env bash
# ============================================================
# run_sensor_health.sh —— 启动传感器仿真 + 健康监控链（R5）
# 用法：50_scripts/run_sensor_health.sh
# systemd 的 sensor-chain.service 就是调用本脚本（R6）。
# 注意：前台运行；Ctrl-C 会结束 launch 启动的所有节点。
# ============================================================

set -eo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="${ROS2_WS:-$(cd "$SCRIPT_DIR/.." && pwd)}"
export ROS2_WS="$ROOT"

# 加载本工程环境：underlay + overlay + ROS_DOMAIN_ID
source "$ROOT/40_config/setup_env.sh"

exec ros2 launch my_first_pkg sensor_health.launch.py

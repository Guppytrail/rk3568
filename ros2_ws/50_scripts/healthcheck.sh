#!/usr/bin/env bash
# ============================================================
# healthcheck.sh — 传感器链健康检查（R4-D）
# 用法：50_scripts/healthcheck.sh
# 退出码：0 = 收到 /force_health 且包含 healthy=True；非 0 = 不健康/读不到
# 注意：依赖 force_monitor 正在运行，且脚本与它使用同一 ROS_DOMAIN_ID。
# ============================================================

set -eo pipefail

# 工程根目录：优先外部 ROS2_WS；否则按脚本位置推断（ros2_ws/50_scripts/..）
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WS="${ROS2_WS:-$(cd "$SCRIPT_DIR/.." && pwd)}"
export ROS2_WS="$WS"

# 加载 underlay + overlay + ROS_DOMAIN_ID
source "$WS/40_config/setup_env.sh"

# 不在这里 ros2 daemon stop：daemon 重建时 CLI 可能拿不到话题类型；
# 直接使用现有话题图读取。最多等 10 秒；读不到再重试一次。
STATUS="$(timeout 10 ros2 topic echo /force_health --once 2>/dev/null || true)"
if [ -z "$STATUS" ]; then
  sleep 1
  STATUS="$(timeout 10 ros2 topic echo /force_health --once 2>/dev/null || true)"
fi

# 打印收到的内容，方便人工排查
echo "$STATUS"

# 含 healthy=True -> 退出码 0；否则 grep 返回 1（脚本非 0）
echo "$STATUS" | grep -q "healthy=True"

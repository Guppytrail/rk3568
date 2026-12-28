#!/usr/bin/env bash
# ============================================================
# healthcheck.sh — 传感器链健康检查（R4-D / R5）
# 用法：50_scripts/healthcheck/healthcheck.sh
# 退出码：0 = 收到 /force_health 且包含 healthy=True；非 0 = 不健康/读不到
# ============================================================

set -eo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck disable=SC1091
source "$HERE/../../40_config/setup_env.sh"

# 不在这里 ros2 daemon stop：daemon 重建时 CLI 可能拿不到话题类型；
# 直接使用现有话题图读取。最多等 10 秒；读不到再重试一次。
STATUS="$(timeout 10 ros2 topic echo /force_health --once 2>/dev/null || true)"
if [ -z "$STATUS" ]; then
  sleep 1
  STATUS="$(timeout 10 ros2 topic echo /force_health --once 2>/dev/null || true)"
fi

echo "$STATUS"
echo "$STATUS" | grep -q "healthy=True"


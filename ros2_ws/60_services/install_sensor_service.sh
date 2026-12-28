#!/usr/bin/env bash
# ============================================================
# install_sensor_service.sh — 安装/启用 sensor-chain systemd 服务（R6）
# 用法：sudo bash 60_services/install_sensor_service.sh（root 可直接执行）
# 作用：渲染模板 → 写 unit → daemon-reload → enable → restart
# 注意：只装服务；重启板子由调用者做。
# ============================================================

set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WS="${ROS2_WS:-$(cd "$HERE/.." && pwd)}"
TEMPLATE="$WS/60_services/sensor-chain.service.in"
UNIT="/etc/systemd/system/sensor-chain.service"

if [ "$(id -u)" -ne 0 ]; then
  echo "run as root" >&2
  exit 1
fi
test -f "$TEMPLATE"

# 覆盖系统 unit 前先留一份（可能是上一版，或从旧路径迁过来）
if [ -f "$UNIT" ]; then
  mkdir -p /root/backups
  cp -a "$UNIT" "/root/backups/sensor-chain.service.$(date +%Y%m%d-%H%M%S).bak"
fi

sed "s|@ROS2_WS@|$WS|g" "$TEMPLATE" > "$UNIT"
chmod 644 "$UNIT"
systemctl daemon-reload
systemctl enable sensor-chain.service
systemctl restart sensor-chain.service
systemctl --no-pager status sensor-chain.service

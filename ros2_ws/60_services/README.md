# 60_services

systemd 单元与安装脚本（R6）。当前只有 `sensor-chain.service`。

## 文件

- `sensor-chain.service.in`：模板，`@ROS2_WS@` 由安装脚本替换；
- `install_sensor_service.sh`：渲染 → `/etc/systemd/system/sensor-chain.service` → daemon-reload → enable → restart；
- 服务入口：`@ROS2_WS@/50_scripts/bringup/start_sensor_health.sh`；
- `ExecStartPre=/usr/bin/sleep 15`：等开机 WiFi/DDS 初始化；
- `Restart=on-failure`、`KillSignal=SIGINT`、`TimeoutStopSec=10s`。

## 使用

```bash
sudo bash 60_services/install_sensor_service.sh
systemctl status sensor-chain.service --no-pager
systemctl is-enabled sensor-chain.service
journalctl -u sensor-chain.service -n 50 --no-pager
50_scripts/healthcheck/healthcheck.sh
```

说明：systemd 不继承 SSH 终端环境；入口脚本内部会 source `40_config/setup_env.sh`。

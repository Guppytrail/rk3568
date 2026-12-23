# systemd 服务

当前已落地：

- `sensor-chain.service.in`：systemd 模板；
- `install_sensor_service.sh`：渲染、安装、enable、restart；
- 使用 `KillSignal=SIGINT`，让 `ros2 launch` 正常收尾；
- `Restart=on-failure`，进程异常退出自动重启。

安装：

```bash
sudo bash 60_services/install_sensor_service.sh
```

检查：

```bash
systemctl --no-pager status sensor-chain.service
journalctl -u sensor-chain.service -n 50 --no-pager
```

这属于“感知类服务”：挂了可以自动重启，不涉及运动安全门禁。

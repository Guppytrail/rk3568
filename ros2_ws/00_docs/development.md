# 开发与验证

## 环境

```bash
cd ~/ros2_ws      # 或 /root/rk3568/ros2_ws
source 40_config/setup_env.sh
```

`setup_env.sh` 会按自身位置推导 `ROS2_WS`（可用外部 `ROS2_WS` 覆盖），自动 source `host.env`（存在时），设置 `PYTHONNOUSERSITE=1`，再 source underlay 与 overlay。

## 构建

```bash
50_scripts/build_ws.sh            # 全量构建
50_scripts/build_ws.sh my_first_pkg   # 只构建指定包
```

## 测试

```bash
50_scripts/test/run_tests.sh
```

## 运行

```bash
50_scripts/bringup/start_sensor_health.sh
```

另一个终端：

```bash
source 40_config/setup_env.sh
50_scripts/healthcheck/healthcheck.sh
ros2 topic hz /force_raw
ros2 topic echo /force_health --once
ros2 topic echo /force_used --once
```

## 验证尺度

- 单包测试：`colcon test --packages-select my_first_pkg`（`test/test_sensor_sim.py`）；
- 构建：整个 `30_ros_ws`；
- 功能：正常数据、故障注入（drop/duplicate/NaN/stamp delay）与健康门控；
- 上板：RK3568 上重复同一套构建和 launch。

## 50_scripts 分类

```text
50_scripts/
├── build_ws.sh                     # 构建入口（全量或指定包）
├── bringup/
│   └── start_sensor_health.sh      # 启动三节点全链
├── healthcheck/
│   └── healthcheck.sh              # /force_health → exit 0/1
└── test/
    └── run_tests.sh                # colcon test + test-result
```

新脚本按用途放子目录；入口脚本自己定位工程根并 source `setup_env.sh`，不依赖调用者 cwd。

## colcon 的 install 与 systemd 调用

- `colcon build` 把包安装到 `30_ros_ws/install`，不是 `/opt`；
- `--symlink-install`：Python/launch/config 走软链接；C++ 仍需重编；
- 新终端/systemd 不继承环境，入口脚本必须 source `setup_env.sh`；
- 已安装的 `sensor-chain.service`（模板 `60_services/sensor-chain.service.in`）调用 `50_scripts/bringup/start_sensor_health.sh`；
- 常用：`systemctl status sensor-chain.service`、`journalctl -u sensor-chain.service -n 50`；
- 服务不继承 SSH 终端环境，脚本内部会 source `setup_env.sh`；
- `build_ws.sh` / `test/run_tests.sh` 手动或 CI 用；`healthcheck.sh` 可配 `ExecStartPre`/timer。

## install 目录读法

`30_ros_ws/install` 是 `colcon build` 的产物，不是源码，不手改。

```text
install/
  .colcon_install_layout     isolated
  COLCON_IGNORE               让 colcon 忽略该目录
  setup.bash                  chain：/opt/ros/humble + 本 install
  local_setup.bash            只加载本 install
  <pkg>/lib/<pkg>/             ros2 run 找可执行文件/脚本
  <pkg>/share/<pkg>/           ros2 launch、get_package_share_directory 找 launch/config
  <msg_pkg>/include|lib|local/lib/python3.10/dist-packages/   消息绑定
```

## systemd 服务（R6）

- 单元：`/etc/systemd/system/sensor-chain.service`（由 `60_services/sensor-chain.service.in` 渲染）；
- `ExecStartPre=/usr/bin/sleep 15`，`Restart=on-failure`，`KillSignal=SIGINT`；
- `systemctl is-enabled sensor-chain.service` → enabled；`systemctl is-active` → active；
- 改 unit/安装：`sudo bash 60_services/install_sensor_service.sh`。

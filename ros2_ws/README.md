# ros2_ws

面向学习的最小机器人传感器数据链工程。R3–R5 已实现仿真主链。

```text
ros2_ws/
├── 00_docs/       架构、开发、验证说明
├── 10_system/     Ubuntu/ROS2 系统层说明
├── 20_sdk/        外部依赖/厂商 SDK
├── 30_ros_ws/     唯一 colcon 工作空间（src/ 才是源码）
├── 40_config/     主机级配置：setup_env.sh、host.env
├── 50_scripts/    分类脚本：build_ws.sh、bringup/、healthcheck/、test/
├── 60_services/   systemd 单元（R6）
└── 90_data/       日志/rosbag（不进 Git）
```

## 快速开始

```bash
cd ros2_ws
source 40_config/setup_env.sh
50_scripts/build_ws.sh
50_scripts/test/run_tests.sh
50_scripts/bringup/start_sensor_health.sh
```

另一个终端：

```bash
source 40_config/setup_env.sh
50_scripts/healthcheck/healthcheck.sh
ros2 topic echo /force_health --once
```

## 当前包

- `my_force_msgs`：`ForceSample` 接口契约；
- `my_first_pkg`：主链 `sensor_sim.py` → `force_monitor.py` → `force_consumer.py`；
- `my_learning_examples`：R2 talker/listener 教学示例，不参与主链；
- `my_camera` / `my_ethercat_io` / `my_robot_description` / `my_ros2_control_demo`：只有 README 的计划包，未重建。

## 数据链

```text
sensor_sim -> /force_raw -> force_monitor -> /force_health
                              |                   |
                              +-> force_consumer -+-> /force_used
```

## 环境约定

- `40_config/setup_env.sh` 按自身位置推导 `ROS2_WS`，自动 source `host.env`，并设置 `PYTHONNOUSERSITE=1`；
- `50_scripts` 分类参考 brain：启动进 `bringup/`、健康检查进 `healthcheck/`、测试进 `test/`；构建入口 `build_ws.sh` 留根；
- 参数放在包内 `config/*.yaml`，launch 读取；
- 新终端、sudo、systemd 服务各自要 source `40_config/setup_env.sh`。

## 边界

- 这是学习工程，不是公司项目代码；
- 不包含内部源码、内部 IP、账号、凭据；
- 当前是纯仿真数据链；真实传感器/EtherCAT/相机支线在后续阶段。

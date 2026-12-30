# ros2_ws

面向学习的最小机器人传感器与基础支线工程。R3–R5：仿真力传感器主链；R6：systemd 服务化；R7：URDF/TF、ros2_control mock 差速底盘、真实 OV5695 相机。

```text
ros2_ws/
├── 00_docs/       架构、开发、验证与各支线说明
├── 10_system/     Ubuntu/ROS2 系统层说明
├── 20_sdk/        外部依赖/厂商 SDK
├── 30_ros_ws/     唯一 colcon 工作空间（src/ 才是源码）
├── 40_config/     主机级配置：setup_env.sh、host.env
├── 50_scripts/    分类脚本：build_ws.sh、bringup/、healthcheck/、test/
├── 60_services/   systemd 单元（R6 sensor-chain）
└── 90_data/       日志/rosbag（不进 Git）
```

## 快速开始

```bash
cd /root/rk3568/ros2_ws
source 40_config/setup_env.sh
50_scripts/build_ws.sh
50_scripts/test/run_tests.sh
50_scripts/bringup/start_sensor_health.sh
```

另一个终端：

```bash
source /root/rk3568/ros2_ws/40_config/setup_env.sh
50_scripts/healthcheck/healthcheck.sh
ros2 topic echo /force_health --once
```

## 当前包

- `my_force_msgs`：`ForceSample` 接口契约；
- `my_first_pkg`：主链 `sensor_sim.py` → `force_monitor.py` → `force_consumer.py`；
- `my_learning_examples`：R2 talker/listener 教学示例，不参与主链；
- `my_robot_description`：R7 最小 URDF/TF（1 个 base_link + 6 个子 frame）；
- `my_ros2_control_demo`：R7 `ros2_control` + mock hardware + `diff_drive_controller`；
- `my_camera`：R7 OV5695 MIPI → gscam → `/camera/image_raw`、`/camera/camera_info`；
- `my_ethercat_io`：R7 暂缓，仍只有设计 README。

## 主链数据链

```text
sensor_sim -> /force_raw -> force_monitor -> /force_health
                              |                   |
                              +-> force_consumer -+-> /force_used
```

## R7 支线怎么跑

```bash
source 40_config/setup_env.sh

# URDF/TF
ros2 launch my_robot_description description.launch.py
ros2 run tf2_ros tf2_echo base_link camera_link

# ros2_control mock 差速底盘
ros2 launch my_ros2_control_demo mock_diffbot.launch.py
ros2 control list_controllers
ros2 topic list | grep -E 'cmd_vel|odom|joint_states'

# OV5695 相机（真实硬件）
ros2 launch my_camera camera.launch.py
ros2 topic info -v /camera/image_raw
```

三条支线可独立启动；相机与 URDF 同跑时 TF 由 `my_robot_description` 唯一提供，相机 launch 默认不再发布静态 TF。控制支线自带 URDF 和 `robot_state_publisher`，**不要**与 `description.launch.py` 同时启动，否则 wheel TF、`/joint_states`、`/robot_description` 会重复。

## 环境约定

- `40_config/setup_env.sh` 按自身位置推导 `ROS2_WS`，自动 source `host.env`，并设置 `PYTHONNOUSERSITE=1`；
- `50_scripts` 分类参考 brain：启动进 `bringup/`、健康检查进 `healthcheck/`、测试进 `test/`；构建入口 `build_ws.sh` 留根；
- 参数放在包内 `config/*.yaml`，launch 读取；
- 新终端、sudo、systemd 服务各自要 source `40_config/setup_env.sh`。

## 文档入口

- [架构](00_docs/architecture.md)
- [开发与验证](00_docs/development.md)
- [URDF/TF](00_docs/urdf_tf.md) · [ros2_control](00_docs/ros2_control.md) · [相机 bring-up](00_docs/camera_bringup.md)

## 边界

- 这是学习工程，不是公司项目代码；
- 不包含内部源码、内部 IP、账号、凭据；
- 力传感器主链是纯仿真并已服务化；相机是真实 OV5695 链路（未标定、并发主链时约 9.7 fps）；控制支线是 mock hardware；
- EtherCAT/SOEM 支线暂缓，等 R8 系统层 IgH 1.6.8 + 1kHz 主线完成后再评估。

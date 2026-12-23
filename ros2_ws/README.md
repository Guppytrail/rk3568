# ros2_ws

面向学习的最小机器人传感器数据链工程。

```text
ros2_ws/
├── 00_docs/       架构、开发、验证说明
├── 10_system/     Ubuntu/ROS2 系统层说明
├── 20_sdk/        外部依赖/厂商 SDK
├── 30_ros_ws/     唯一 colcon 工作空间
├── 40_config/     主机级配置（非包内参数）
├── 50_scripts/    构建/测试/运行脚本
├── 60_services/   systemd 单元/安装脚本
└── 90_data/       日志/rosbag（不进 Git）
```

## 快速开始

```bash
cd ~/ros2_ws
source 40_config/setup_env.sh
50_scripts/build.sh
50_scripts/test.sh
50_scripts/run_sensor_health.sh
```

## EtherCAT 支线

```text
eth1 / J13 -> SOEM -> my_ethercat_io -> /ethercat_io/state -> ethercat_io_monitor -> /ethercat_io/health
                                      <- /ethercat_io/command
```

运行：

```bash
ros2 launch my_ethercat_io ethercat_io_health.launch.py
```

## VM 仿真

VM 已安装 Gazebo/TurtleBot3/Nav2/slam_toolbox，见 `00_docs/simulation.md`。

## ros2_control（Mock）

```bash
ros2 launch my_ros2_control_demo mock_diffbot.launch.py
```

## URDF/TF

```bash
ros2 launch my_robot_description description.launch.py
```

## 相机支线

```text
OV5695 MIPI → gscam → /camera/image_raw (800×1280 rgb8)
```

运行：

```bash
ros2 launch my_camera camera.launch.py
```

## 数据链

```text
sensor_sim -> /force_raw -> force_monitor -> /force_health
                                          |
                                          v
                                  force_consumer -> /force_used
```

## 边界

- 这是学习工程，不是公司项目代码；
- 不包含内部源码、内部 IP、账号、凭据；
- 包内参数归包 `config/`，主机级配置归 `40_config/`；
- 单一 colcon 工作空间，不建第二个。

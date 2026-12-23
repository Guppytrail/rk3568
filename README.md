# RK3568 · ROS2 具身智能学习

在 Rockchip RK3568（Ubuntu 22.04、Linux 6.1.118-rt36 PREEMPT_RT、ROS2 Humble）上，从零重建 ROS2 力传感器数据链的学习工程。

本仓库记录 **阶段一：工作能力** 的重建过程：ROS2 工程结构、消息契约、100Hz 仿真力传感器，后续接健康监控、EtherCAT/IgH 与机器人支线。

## 当前进度：R3 已验收

| 关卡 | 内容 | 状态 |
|---|---|---|
| R0 | 备份、清空、留文档重建 | ✅ |
| R1 | `40_config/setup_env.sh` + 空 colcon 工作空间 | ✅ |
| R2 | `my_first_pkg`：C++ talker / listener | ✅ |
| R3 | `my_force_msgs` + 100Hz `sensor_sim.py` | ✅ |
| R4 | `force_monitor` + `force_consumer` + healthcheck | 下一步 |
| R5–R8 | launch/config/测试、systemd、支线、IgH 1kHz | 待做 |

R3 实测：`ros2 topic hz /force_raw --window 100` → 100.017 / 99.992 / 100.015 / 99.993 Hz（min 9ms，max 11ms）；`/force_raw` 类型 `my_force_msgs/msg/ForceSample`，QoS `BEST_EFFORT + VOLATILE`。

## 仓库结构

```text
docs/      阶段化学习笔记（先看 docs/README.md）
  01_阶段一_工作能力/
  02_阶段二_RK3568本身/
ros2_ws/   R3 时的工程源码快照（build/install/log 不入库）
  00_docs/  架构、开发、数据链说明
  30_ros_ws/src/  my_force_msgs、my_first_pkg 等
  40_config/setup_env.sh
```

## 在板端跑起 R3（Ubuntu 22.04 + ROS2 Humble）

```bash
cd ros2_ws
export ROS2_WS=$PWD
source 40_config/setup_env.sh
cd 30_ros_ws
colcon build --symlink-install
source ../40_config/setup_env.sh

# 终端 A
ros2 run my_first_pkg sensor_sim.py

# 终端 B（同样 source 后）
ros2 topic hz /force_raw
ros2 topic echo /force_raw --qos-profile sensor_data --once
```

说明：`setup_env.sh` 默认工程根是 `$HOME/ros2_ws`；本仓库不是放在这个路径时，先 `export ROS2_WS=<仓库>/ros2_ws`。

## 边界

- 这是个人学习工程，不是公司项目代码或生产代码；
- 不包含厂商原厂资料、SDK、内核镜像、备份归档与内部资料；
- 学习笔记中的旧日期过程档案和本地备份保留在作者本地，不随仓库发布；
- 目前 R3 是纯仿真数据链；R4–R8 尚待重建，详见 [学习规划与当前进度](docs/01_阶段一_工作能力/00_学习规划与当前进度.md)。

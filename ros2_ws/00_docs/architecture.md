# 架构

## 分层

```text
应用层    sensor_sim / force_monitor / force_consumer
   |
ROS2 层   Node / Topic / DDS / Executor
   |
系统层    Ubuntu 22.04 + ROS2 Humble
```

## 数据链

```text
sensor_sim
  | /force_raw (my_force_msgs/ForceSample)
  v
force_monitor
  | /force_health (std_msgs/String)
  v
force_consumer
  | /force_used (std_msgs/Float64)
  v
下游
```

## EtherCAT 支线

    RK3568 eth1 / J13
      -> SOEM v1.4.0
      -> STM32F407 LAN9252 从站 (HBI_IO)
      -> PDO: 2B 输出 / 6B 输入

## 包职责

| 包 | 职责 |
|---|---|
| `my_force_msgs` | 力/力矩消息契约 |
| `my_first_pkg` | 假传感器、健康监控、消费节点、launch、参数、测试 |
| `my_ethercat_io_msgs` | EtherCAT IO 状态/命令消息契约 |
| `my_ethercat_io` | SOEM 周期线程、ROS2 状态发布/命令订阅、健康监控 |
| `my_camera` | OV5695 MIPI 相机 gscam 接入、旋转、camera topic |
| `my_robot_description` | 最小机器人 URDF/TF |
| `my_ros2_control_demo` | Mock hardware + diff_drive_controller |

## 关键边界

- 传感器只发原始数据，不做滤波/标定；
- 监控只检测和报告，不直接控制硬件；
- 消费者只在 health 新鲜且健康时使用数据；
- 参数在包内 `config/`，主机级环境在 `40_config/`。

# 架构

## 分层

```text
应用层    sensor_sim / force_monitor / force_consumer / 相机 / 控制支线
   |
ROS2 层   Node / Topic / DDS / Executor / TF / controller_manager
   |
系统层    Ubuntu 22.04 + ROS2 Humble + Linux 6.1.118-rt36
```

## 主链：仿真力传感器 + 健康门控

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

系统服务 `sensor-chain.service` 调用 `50_scripts/bringup/start_sensor_health.sh`，经 15s 预等待启动三个节点。

## R7 支线一：URDF/TF（my_robot_description）

```text
joint_state_publisher --/joint_states--> robot_state_publisher --> /tf
urdf/demo_robot.urdf     --/robot_description--> robot_state_publisher --> /tf_static
```

`base_link` 是根，下挂 6 个子 frame：`base_scan`、`camera_link`、`imu_link`（固定）与 `left_wheel`、`right_wheel`（continuous、动态）、`caster_wheel`（固定）。

## R7 支线二：ros2_control mock 差速底盘（my_ros2_control_demo）

```text
/diff_drive_controller/cmd_vel_unstamped (geometry_msgs/Twist)
        |
        v
diff_drive_controller --> 左右轮 velocity command interface
        |                         |
        |                  mock_components/GenericSystem
        |                         v
        |              wheel position + velocity states
        +--> /diff_drive_controller/odom (nav_msgs/Odometry)
        +--> TF odom -> base_link

joint_state_broadcaster --> /joint_states (sensor_msgs/JointState)
robot_state_publisher   --> TF base_link -> wheels/caster
```

controller_manager 从 `/robot_description` 话题读取 URDF，并分别用 `<controller>.params_file` 给两个 controller 传参（本机 ros2_controllers 2.54 的要求）。

## R7 支线三：真实 OV5695 相机（my_camera）

```text
OV5695 /dev/video0 (rkisp_mainpath, 1280x800 NV12)
   -> GStreamer: videoconvert -> videoflip counterclockwise -> videoconvert
   -> gscam_publisher
        +--> /camera/image_raw   (sensor_msgs/Image, 800x1280 rgb8, frame_id=camera_link)
        +--> /camera/camera_info (sensor_msgs/CameraInfo, 未标定)
```

默认不发布相机 TF；与 URDF 同跑时由 `robot_state_publisher` 唯一提供 `base_link→camera_link`。单独启动相机时可用 `publish_camera_tf:=true` 打开内置静态 TF。

## EtherCAT 支线（R7 暂缓）

```text
RK3568 eth1 / J13
  -> SOEM 桥接（暂缓，my_ethercat_io 只有设计 README）
  -> STM32F407 LAN9252 从站 (HBI_IO)
  -> PDO: 2B 输出 / 6B 输入
```

系统层 IgH 1.6.8 当前只绑到从站 PREOP；1kHz 应用层留给 R8。

## 包职责

| 包 | 职责 | 状态 |
|---|---|---|
| `my_force_msgs` | 力/力矩消息契约 | ✅ |
| `my_first_pkg` | 假传感器、健康监控、消费节点、launch、参数、测试 | ✅ R3–R5 |
| `my_learning_examples` | R2 talker/listener 教学示例 | 教学 |
| `my_robot_description` | 最小机器人 URDF/TF + RViz 配置 | ✅ R7 |
| `my_ros2_control_demo` | Mock hardware + diff_drive_controller | ✅ R7 |
| `my_camera` | OV5695 MIPI 相机 gscam 接入 | ✅ R7（未标定） |
| `my_ethercat_io` | SOEM 周期线程、ROS2 状态发布/命令订阅、健康监控 | ⏸ 暂缓 |
| `my_ethercat_io_msgs` | EtherCAT IO 状态/命令消息契约 | ⏸ 尚未重建 |

## 关键边界

- 传感器主链是仿真数据，监控只检测/报告，消费者只在 health 新鲜且健康时使用数据；
- `my_camera` 是真实图像链，但未标定（`camera_info` 宽高/内参为空），且当前约 10 Hz；
- `my_ros2_control_demo` 用 mock hardware 模拟轮子，不接真实电机、不做物理/打滑仿真；
- TF 单源：URDF 与相机同时运行时不要重复发布 `base_link→camera_link`；`my_robot_description` 与 `my_ros2_control_demo` 各自带 URDF/RSP，不要同时启动；
- 参数在包内 `config/`，主机级环境在 `40_config/`；launch 不写死工作空间绝对路径。

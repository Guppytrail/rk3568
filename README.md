# RK3568 · ROS2 具身智能学习

在 Rockchip RK3568（Ubuntu 22.04、Linux 6.1.118-rt36 PREEMPT_RT、ROS2 Humble）上，从零重建 ROS2 力传感器主链与机器人基础支线的学习工程。

仓库记录 **阶段一：工作能力** 的重建过程。目录与脚本组织参考 brain 工程：`50_scripts` 按 `bringup/healthcheck/test` 分类，构建入口为 `build_ws.sh`，教学示例与主链分离。

## 当前进度：R7 已验收

| 关卡 | 内容 | 状态 |
|---|---|---|
| R0 | 备份、清空、留文档重建 | ✅ |
| R1 | `40_config/setup_env.sh` + 空 colcon 工作空间 | ✅ |
| R2 | `my_learning_examples`：C++ talker / listener（从 `my_first_pkg` 拆出的教学示例） | ✅ |
| R3 | `my_force_msgs` + 100Hz `sensor_sim.py` | ✅ |
| R4 | `force_monitor` + `force_consumer` + `healthcheck` | ✅ |
| R5 | launch / YAML / `build_ws.sh` / 测试 | ✅ |
| R6 | `sensor-chain.service` systemd | ✅ |
| R7 | `my_robot_description` + `my_ros2_control_demo` + `my_camera`（`my_ethercat_io` 暂缓） | ✅ |
| R8 | 系统层 IgH 1.6.8 + 1kHz 应用 | 下一步 |

R5 验收：`build_ws.sh` 构建通过；`test/run_tests.sh` 3 tests 0 failures；`start_sensor_health.sh` 启动 3 节点、healthcheck `EXIT=0`、`/force_used` 有数据、`sensor_sim` 约 100Hz。

R6 验收：`sensor-chain.service` active + enabled；板子重启后经 15s 预等待自动拉起 3 节点；`healthcheck.sh` EXIT=0（healthy=True received=690 missing=0）；`/force_used` 正常；`NRestarts=0`。

R7 验收：

- **URDF/TF**：`base_link` 下 6 个子 frame 全部发布，`base_link→base_scan` 为 `[0,0,0.10]`、`base_link→camera_link` 为 `[0.18,0,0.03]`；`view_frames` 图与 `tf2_echo` 一致；
- **ros2_control Mock**：`joint_state_broadcaster` 与 `diff_drive_controller` 均 active；0.2 m/s 走 1 s 并显式零速后 odom `x=0.2000`；0.5 rad/s 转 1 s 后 `yaw=0.5050`；`cmd_vel_timeout=0.5s` 超时自动停车；`odom→base_link` 与 odom 一致；
- **相机**：真实 OV5695 经 gscam 输出 `800×1280 rgb8`、`frame_id=camera_link`；`camera_info` 未标定（宽高/内参为 0/空）；并发主链时约 9.7 fps；默认不重复发布 TF；
- **EtherCAT**：`my_ethercat_io` 按计划暂缓，仍只有设计 README。

## 仓库结构

```text
docs/      阶段化学习笔记（先看 docs/README.md）
  01_阶段一_工作能力/
  02_阶段二_RK3568本身/
ros2_ws/   ROS2 工程
  00_docs/        架构 / 开发 / 数据链 / R7 支线说明
  30_ros_ws/src/  力传感器主链、教学示例、R7 三支线、EtherCAT 占位
  40_config/      setup_env.sh、host.env
  50_scripts/     build_ws.sh、bringup/、healthcheck/、test/
  60_services/    systemd sensor-chain.service（R6）
```

## 快速开始（板端，Ubuntu 22.04 + ROS2 Humble）

```bash
cd ros2_ws
source 40_config/setup_env.sh          # 自动按自身位置定位 ROS2_WS，并自动 source host.env
50_scripts/build_ws.sh
50_scripts/test/run_tests.sh

50_scripts/bringup/start_sensor_health.sh   # 终端 A：三节点全链
# 终端 B：
source 40_config/setup_env.sh
50_scripts/healthcheck/healthcheck.sh
ros2 topic echo /force_health --once
ros2 topic echo /force_used --once
```

参数在 `ros2_ws/30_ros_ws/src/my_first_pkg/config/*.yaml`；launch 会读取这些 YAML。

## R7 支线快速体验

```bash
cd ros2_ws
source 40_config/setup_env.sh

# 1) URDF/TF
ros2 launch my_robot_description description.launch.py
ros2 run tf2_ros tf2_echo base_link camera_link
ros2 run tf2_tools view_frames

# 2) ros2_control mock 差速底盘（约 3s 加载两个 controller）
ros2 launch my_ros2_control_demo mock_diffbot.launch.py
ros2 control list_controllers
ros2 control list_hardware_interfaces

# 3) OV5695 相机（真实硬件）
ros2 launch my_camera camera.launch.py
ros2 topic info -v /camera/image_raw
ros2 topic hz /camera/image_raw
```

注意：控制支线自带 URDF/`robot_state_publisher`，不要与 `my_robot_description` 的 `description.launch.py` 同时启动（会重复发布 wheel TF 与 `/joint_states`）；相机可与 `description.launch.py` 同跑，由 URDF 提供 TF。

详细命令、实测结果和边界见 [URDF/TF](ros2_ws/00_docs/urdf_tf.md)、[ros2_control](ros2_ws/00_docs/ros2_control.md)、[相机 bring-up](ros2_ws/00_docs/camera_bringup.md)。

## 边界

- 这是个人学习工程，不是公司项目代码或生产代码；
- 不包含厂商原厂资料、SDK、内核镜像、备份归档与内部资料；
- 力传感器主链是纯仿真且已 systemd 服务化；R7 的相机是真实 OV5695 图像链，但未标定、未达 30fps；控制支线是 mock hardware，不驱动真实电机；
- `my_ethercat_io` / SOEM 桥接按计划暂缓；R8（IgH 1.6.8 + 1kHz 应用）尚未开始；详见 [学习规划与当前进度](docs/01_阶段一_工作能力/00_学习规划与当前进度.md)。

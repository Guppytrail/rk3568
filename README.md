# RK3568 · ROS2 具身智能学习

在 Rockchip RK3568（Ubuntu 22.04、Linux 6.1.118-rt36 PREEMPT_RT、ROS2 Humble）上，从零重建 ROS2 力传感器数据链的学习工程。

仓库记录 **阶段一：工作能力** 的重建过程。目录与脚本组织参考 brain 工程：`50_scripts` 按 `bringup/healthcheck/test` 分类，构建入口为 `build_ws.sh`，教学示例与主链分离。

## 当前进度：R6 已验收

| 关卡 | 内容 | 状态 |
|---|---|---|
| R0 | 备份、清空、留文档重建 | ✅ |
| R1 | `40_config/setup_env.sh` + 空 colcon 工作空间 | ✅ |
| R2 | `my_learning_examples`：C++ talker / listener（从 `my_first_pkg` 拆出的教学示例） | ✅ |
| R3 | `my_force_msgs` + 100Hz `sensor_sim.py` | ✅ |
| R4 | `force_monitor` + `force_consumer` + `healthcheck` | ✅ |
| R5 | launch / YAML / `build_ws.sh` / 测试 | ✅ |
| R6 | `sensor-chain.service` systemd | ✅ |
| R7–R8 | 支线重建、IgH 1.6.8 + 1kHz 应用 | 下一步 |

R5 验收：`build_ws.sh` 构建 3 包通过；`test/run_tests.sh` 3 tests 0 failures；`start_sensor_health.sh` 启动 3 节点、healthcheck `EXIT=0`、`/force_used` 有数据、`sensor_sim` 约 100Hz。

R6 验收：`sensor-chain.service` active + enabled；板子重启后经 15s 预等待自动拉起 3 节点；`healthcheck.sh` EXIT=0（healthy=True received=690 missing=0）；`/force_used` 正常；`NRestarts=0`。

## 仓库结构

```text
docs/      阶段化学习笔记（先看 docs/README.md）
  01_阶段一_工作能力/
  02_阶段二_RK3568本身/
ros2_ws/   ROS2 工程
  00_docs/        架构 / 开发 / 数据链说明
  30_ros_ws/src/  my_force_msgs、my_first_pkg、my_learning_examples…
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

## 边界

- 这是个人学习工程，不是公司项目代码或生产代码；
- 不包含厂商原厂资料、SDK、内核镜像、备份归档与内部资料；
- 当前是纯仿真数据链且已 systemd 服务化（R6）；R7–R8 尚待做，见 [学习规划与当前进度](docs/01_阶段一_工作能力/00_学习规划与当前进度.md)。

# ros2_ws 工程结构与从 0 重建

> 目标：先建立“这个工程由什么组成、为什么这样分”，再按 R0–R8 一关一关把它搭回来。当前 R1–R7 已完成，R8 下一步。

## 一、工程在系统里的位置

```text
应用层    sensor_sim / force_monitor / force_consumer
          + my_robot_description / my_ros2_control_demo / my_camera
   |
ROS2 层   Node / Topic / DDS / Executor / TF / controller_manager
   |
系统层    Ubuntu 22.04 + ROS2 Humble + Linux 6.1.118-rt36
```

当前主线数据链：

```text
sensor_sim -> /force_raw (my_force_msgs/ForceSample) -> force_monitor -> /force_health (std_msgs/String)
                                                          |
                                                          v
                                                   force_consumer -> /force_used (std_msgs/Float64)
```

R7 支线：

```text
URDF/TF    my_robot_description: base_link -> 激光/相机/IMU/两轮/万向轮
控制       my_ros2_control_demo: cmd_vel -> diff_drive_controller -> mock 两轮 -> odom + TF
相机       OV5695 /dev/video0 -> GStreamer -> gscam -> /camera/image_raw + /camera/camera_info
EtherCAT   my_ethercat_io（SOEM 桥接，R7 暂缓；先等 R8 的 IgH 1.6.8 + 1kHz 主线）
```

## 二、顶层目录（ros2_ws 的“边界”）

| 目录 | 放什么 | 为什么单独存在 |
|---|---|---|
| `00_docs/` | 架构、开发/验证、阅读路线等说明 | 先有文档结论，再读代码；新模块必须补 architecture 与专题 |
| `10_system/` | OS/内核/ROS2 环境事实 | 系统层，不属于任何 ROS2 包 |
| `20_sdk/` | 外部依赖/SDK 记录（SOEM、IgH 等） | 第三方资产边界，不混进源码 |
| `30_ros_ws/` | 唯一 colcon 工作空间 + `src/` | 所有自己写的包只在这里 |
| `40_config/` | 主机级环境脚本 `setup_env.sh`、`host.env` | 影响当前 shell，不参与 build |
| `50_scripts/` | 构建、测试、运行、健康检查脚本 | 把命令固化，避免手敲错；按 `bringup/healthcheck/test` 分类 |
| `60_services/` | systemd unit 模板与安装脚本 | 从“手动跑”走向“开机自启” |
| `90_data/` | 日志、rosbag 等运行数据 | 不进版本管理 |

## 三、包与职责

| 包 | 职责 | 当前状态 / 关键点 |
|---|---|---|
| `my_force_msgs` | 力/力矩消息契约 | ✅ `ForceSample.msg`；先定义接口 |
| `my_first_pkg` | sensor_sim → force_monitor → force_consumer | ✅ R3–R5；Python 节点、launch、config、测试 |
| `my_learning_examples` | R2 talker/listener 教学示例 | 独立包，不参与主链 |
| `my_robot_description` | 最小 URDF/TF | ✅ R7；`base_link` + 6 个子 frame，JSP/RSP/RViz |
| `my_ros2_control_demo` | Mock hardware + diff_drive_controller | ✅ R7；独立 URDF/RSP，不接真实电机 |
| `my_camera` | OV5695 MIPI → gscam → images | ✅ R7；真实硬件，未标定，约 10 Hz |
| `my_ethercat_io_msgs` | EtherCAT IO 状态/命令契约 | ⏸ 尚未重建（随 SOEM 支线暂缓） |
| `my_ethercat_io` | SOEM 周期线程 + ROS2 桥接/健康 | ⏸ R7 暂缓，只有 README，无 package.xml |

## 四、读 00_docs 的顺序

| 文档 | 回答什么 |
|---|---|
| `README.md`（根） | 工程是干什么的，快速开始，目录总览 |
| `AGENTS.md`（根） | 仓库约定：唯一工作空间、参数/环境放哪、验证顺序 |
| `00_docs/architecture.md` | 分层、主链/R7 支线数据流、包职责、边界 |
| `00_docs/development.md` | 环境、构建、测试、运行、install 目录、R7 验收 |
| `00_docs/code_reading_guide.md` | 阅读路线：消息→Python 链→Executor/QoS→EtherCAT→模型/控制/相机 |
| `00_docs/m3_rt_igh.md` | RT/cyclictest/IgH 历史基线 |
| `00_docs/ethercat_bringup.md` | SOEM/EtherCAT PDO+健康桥接设计（R7 暂缓） |
| `00_docs/urdf_tf.md`、`ros2_control.md`、`camera_bringup.md` | R7 三支线的实现、命令、实测与边界 |
| `00_docs/lifecycle.md`、`qos_executor.md`、`simulation.md` | 各专题/后续路线 |

## 五、从 0 重建关卡（一关一验收）

| 关卡 | 做什么 | 验收 / 为什么 |
|---|---|---|
| R0 | 备份 + 清空 + 停服务 | 备份可列；22 .md 保留、0 非 md；sensor-chain 停 |
| R1 | `40_config/setup_env.sh` + 空 `30_ros_ws` 跑 colcon | source 后 DOMAIN=42；`Summary: 0 packages finished`；先证明环境入口与构建链通 |
| R2 | `my_first_pkg`：package.xml / CMakeLists / talker.cpp / listener.cpp | 第一次编译；两终端 `ros2 run` 能收发（R5 后拆到 `my_learning_examples`） |
| R3 | `my_force_msgs` 契约 + `sensor_sim.py`（100Hz/参数/故障注入） | `/force_raw` ~100Hz |
| R4 | `force_monitor` + `force_consumer` + healthcheck | healthy=True；故障时门控生效 |
| R5 | launch、YAML 参数、单测、`build_ws.sh`/`run_tests.sh`、50_scripts 分类 | 一条 launch 起三节点；tests 通过；脚本按用途分类 |
| R6 | systemd `sensor-chain.service`（`ExecStartPre sleep 15`） | enabled/active；重启后 healthcheck True |
| R7 | `my_robot_description` → `my_ros2_control_demo` → `my_camera`（`my_ethercat_io` 暂缓） | 各支线单跑通过：TF 树/控制 odom+TF/真实相机 |
| R8 | 系统层 IgH 1.6.8 + 1kHz 应用 | PDO/WKC/DC 实测（不在 ros2_ws 目录，见 `m3_rt_igh.md`） |

### 当前：R7 已完成，下一步 R8

R1–R5：`setup_env.sh`、力传感器消息与三节点主链、launch/YAML/单测、brain 风格脚本分类；R6：`60_services/sensor-chain.service.in` + `install_sensor_service.sh`，`sensor-chain.service` active + enabled，`ExecStartPre sleep 15`，重启板子后 3 节点自动恢复，`healthcheck.sh` EXIT=0，`/force_used` 正常，`NRestarts=0`。

R7：

- `my_robot_description`：`check_urdf` 通过；`tf2_echo`/`view_frames` 确认 6 个子 frame；`camera_link` 位置 `[0.18,0,0.03]`；
- `my_ros2_control_demo`：两个 controller active、速度接口 claimed；0.2 m/s×1s → `x=0.2000`；0.5 rad/s×1s → `yaw=0.5050`；超时自动停车；TF 与 odom 一致；
- `my_camera`：真实 OV5695 → gscam 2.0.2 → 800×1280 rgb8、`frame_id=camera_link`；`camera_info` 未标定；并发主链约 9.7 fps；默认不重复发 TF；
- `my_ethercat_io`：SOEM 桥接暂缓，只有 README；EtherCAT 硬件与 IgH 未改动。

下一步 R8：系统层 IgH 1.6.8 + 1kHz 应用（Phase Idle → Active、PDO/WKC/DC；当前 Master0 Phase Idle、1 slave PREOP）。

## 六、备份（历史快照）

```text
清空前备份（本地保留，不随仓库发布）：
  /root/backups/ros2_ws_20261222-2150_preclear.tar.gz      4.0M，2426 项
  sha256 af4b7e42f30950d2f20aa896e8c693599f1c091b2f65233786f8dec42c92d5b2
  /root/backups/rk3568_sysconfig_20261222-2150_preclear.tar.gz
```

备份只用于对照历史实现；当前规范工程在 `/root/rk3568`。需要查看时解包到临时目录，不要覆盖当前工程。

## 七、重建纪律（2026-12-30 更新）

- **协作方式**：R1/R2 由用户亲手完成；R3 起采用 delegated 模式——AI 实现、构建、自验并 commit/push，用户复核；每关说明“为什么/属于哪层/如何验收”；
- **每关只建需要的文件**，不提前倒进全部旧代码；需要对照时看备份/旧文档，但按当前工程结构重建；
- **文档与代码同步**：包 README、`00_docs/architecture.md`、支线专题、阶段进度在验收后更新；
- **验收以实测为准**：不是“能编译”或“旧版曾验证”就算通过；记录命令、数据、边界；
- 每一步问三个问题：为什么需要它？它属于哪一层？怎么验收？

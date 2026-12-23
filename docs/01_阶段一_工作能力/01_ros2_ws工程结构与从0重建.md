# ros2_ws 工程结构与从 0 重建

> 目标：先建立“这个工程由什么组成、为什么这样分”，再按 R0–R8 一关一关把它亲手搭回来。

## 一、工程在系统里的位置

```text
应用层    sensor_sim / force_monitor / force_consumer
   |
ROS2 层   Node / Topic / DDS / Executor
   |
系统层    Ubuntu 22.04 + ROS2 Humble + RT 内核
```

当前主线数据链：

```text
sensor_sim -> /force_raw (my_force_msgs/ForceSample) -> force_monitor -> /force_health (std_msgs/String)
                                                          |
                                                          v
                                                   force_consumer -> /force_used (std_msgs/Float64)
```

EtherCAT 支线（本轮 SOEM 先不看）：`eth1 → SOEM → my_ethercat_io → /ethercat_io/state → monitor → /ethercat_io/health`。

## 二、顶层目录（ros2_ws 的“边界”）

| 目录 | 放什么 | 为什么单独存在 |
|---|---|---|
| `00_docs/` | 架构、开发/验证、阅读路线等说明 | 先有文档结论，再读代码；新模块必须补 architecture |
| `10_system/` | OS/内核/ROS2 环境事实 | 系统层，不属于任何 ROS2 包 |
| `20_sdk/` | 外部依赖/SDK 记录（SOEM、IgH 等） | 第三方资产边界，不混进源码 |
| `30_ros_ws/` | 唯一 colcon 工作空间 + `src/` | 所有自己写的包只在这里 |
| `40_config/` | 主机级环境脚本 `setup_env.sh` | 影响当前 shell，不参与 build |
| `50_scripts/` | 构建、测试、运行、健康检查脚本 | 把命令固化，避免手敲错 |
| `60_services/` | systemd unit 模板与安装脚本 | 从“手动跑”走向“开机自启” |
| `90_data/` | 日志、rosbag 等运行数据 | 不进版本管理 |

## 三、7 个包与职责（重建后要回来）

| 包 | 职责 | 关键点 |
|---|---|---|
| `my_force_msgs` | 力/力矩消息契约 | `ForceSample.msg`；先定义接口 |
| `my_first_pkg` | sensor_sim → force_monitor → force_consumer | Python 节点、launch、config、测试 |
| `my_ethercat_io_msgs` | EtherCAT IO 状态/命令契约 | `EthercatIoState/Command.msg` |
| `my_ethercat_io` | SOEM 周期线程 + ROS2 桥接/健康 | C++；SOEM 支线暂缓 |
| `my_camera` | OV5695 MIPI → gscam → images | 相机支线，RT 新 rootfs 待复验 |
| `my_robot_description` | 最小 URDF/TF | robot_state_publisher/RViz |
| `my_ros2_control_demo` | Mock hardware + diff_drive_controller | control 支线 |

## 四、读 00_docs 的顺序

| 文档 | 回答什么 |
|---|---|
| `README.md`（根） | 工程是干什么的，快速开始，目录总览 |
| `AGENTS.md`（根） | 仓库约定：唯一工作空间、参数/环境放哪、验证顺序 |
| `00_docs/architecture.md` | 分层、数据链、包职责、边界 |
| `00_docs/development.md` | 环境、构建、测试、运行、install 目录 |
| `00_docs/code_reading_guide.md` | 阅读路线：消息→Python 链→Executor/QoS→EtherCAT→模型 |
| `00_docs/m3_rt_igh.md` | RT/cyclictest/IgH 历史基线 |
| `00_docs/ethercat_bringup.md` | SOEM/EtherCAT PDO+健康桥接 |
| `00_docs/camera_bringup.md`、`urdf_tf.md`、`ros2_control.md`、`lifecycle.md`、`qos_executor.md`、`simulation.md` | 各支线专题 |

## 五、从 0 重建关卡（一关一验收）

| 关卡 | 做什么 | 验收 / 为什么 |
|---|---|---|
| R0 | 备份 + 清空 + 停服务 | 备份可列；22 .md 保留、0 非 md；sensor-chain 停 |
| R1 | `40_config/setup_env.sh` + 空 `30_ros_ws` 跑 colcon | source 后 DOMAIN=42；`Summary: 0 packages finished`；先证明环境入口与构建链通 |
| R2 | `my_first_pkg`：package.xml / CMakeLists / talker.cpp / listener.cpp | 第一次编译；两终端 `ros2 run` 能收发 |
| R3 | `my_force_msgs` 契约 + `sensor_sim.py`（100Hz/参数/故障注入） | `/force_raw` ~100Hz |
| R4 | `force_monitor` + `force_consumer` + healthcheck | healthy=True；故障时门控生效 |
| R5 | launch、YAML 参数、单测、`build.sh`/`test.sh` | 一条 launch 起三节点；tests 通过 |
| R6 | systemd `sensor-chain.service`（`ExecStartPre sleep 15`） | enabled/active；重启后 healthcheck True |
| R7 | `my_robot_description` → `my_ros2_control_demo` → `my_camera` → `my_ethercat_io`（SOEM 暂缓） | 各支线单跑 |
| R8 | 系统层 IgH 1.6.8 + 1kHz 应用 | PDO/WKC/DC 实测（不在 ros2_ws 目录） |

### 当前：R3 已完成，下一步 R4

R1/R2：`setup_env.sh` + 空 colcon、`my_first_pkg` talker/listener 已通过；R3：用户写了 `my_force_msgs` 消息包并改了 `my_first_pkg` 依赖，AI 补 `sensor_sim.py`；`colcon build` 通过。

R3 验收：`/force_raw` ≈ 100Hz（100.017/99.992/100.015/99.993，window 100，min 9ms / max 11ms）；`ros2 topic info -v` → BEST_EFFORT + VOLATILE；echo → frame_id=force_sensor、data_no=1241、fz=10.4801、fx/fy/mx/my/mz=0。

R4：`force_monitor` → `/force_health`，`force_consumer` 健康门控 → `/force_used`；补故障注入并验证。

## 六、备份与恢复

```text
备份（清空前完整工程，本地保留）：
  /root/backups/ros2_ws_20261222-2150_preclear.tar.gz      4.0M，2426 项
  sha256 af4b7e42f30950d2f20aa896e8c693599f1c091b2f65233786f8dec42c92d5b2
  /root/backups/rk3568_sysconfig_20261222-2150_preclear.tar.gz
恢复（会覆盖现在的 /root/ros2_ws）：
  tar -xzf /root/backups/ros2_ws_20261222-2150_preclear.tar.gz -C /root
主机副本：本地学习板目录（未随仓库发布）
```

## 七、重建纪律

- 用户自己敲命令、自己写代码；AI 只给下一步和验收点，不代写、不代 build；
- 每关只建需要的文件，不提前倒进全部旧代码；需要对照时看备份/文档；
- 文档先于代码：`README`、`AGENTS`、`architecture` 已保留，重建时边做边对照；
- 每一步问三个问题：为什么需要它？它属于哪一层？怎么验收？

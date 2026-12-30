# 开发与验证

## 环境

```bash
cd ~/ros2_ws      # 或 /root/rk3568/ros2_ws
source 40_config/setup_env.sh
```

`setup_env.sh` 会按自身位置推导 `ROS2_WS`（可用外部 `ROS2_WS` 覆盖），自动 source `host.env`（存在时），设置 `PYTHONNOUSERSITE=1`，再 source underlay 与 overlay。

## 构建

```bash
50_scripts/build_ws.sh              # 全量构建（当前 6 个包）
50_scripts/build_ws.sh my_robot_description   # 只构建指定包
```

当前构建包：`my_force_msgs`、`my_first_pkg`、`my_learning_examples`、`my_robot_description`、`my_ros2_control_demo`、`my_camera`；`my_ethercat_io` 只有 README，不参与构建。

## 测试

```bash
50_scripts/test/run_tests.sh        # colcon test my_first_pkg + test-result
```

当前自动化测试仍是 `my_first_pkg/test/test_sensor_sim.py` 的 3 个用例（3 tests, 0 failures）。R7 三支线目前通过 launch + 话题/TF 命令做运行时验收，尚未引入额外 pytest。

## 运行：力传感器主链

```bash
50_scripts/bringup/start_sensor_health.sh
```

另一个终端：

```bash
source 40_config/setup_env.sh
50_scripts/healthcheck/healthcheck.sh
ros2 topic hz /force_raw
ros2 topic echo /force_health --once
ros2 topic echo /force_used --once
```

## 运行：R7 三条支线

```bash
source 40_config/setup_env.sh

# 1) URDF/TF（无桌面也能跑）
ros2 launch my_robot_description description.launch.py
ros2 run tf2_ros tf2_echo base_link base_scan
ros2 run tf2_tools view_frames
# 有桌面时用 RViz 展示：ros2 launch my_robot_description display.launch.py

# 2) ros2_control mock 差速底盘（约 3s 后 controller active）
ros2 launch my_ros2_control_demo mock_diffbot.launch.py
ros2 control list_controllers
ros2 topic echo /diff_drive_controller/odom --once

# 3) 真实 OV5695 相机（需要板载相机）
ros2 launch my_camera camera.launch.py
ros2 topic info -v /camera/image_raw
ros2 topic echo /camera/camera_info --once
```

三条支线可独立运行。相机可以与 `description.launch.py` 同时运行（由 URDF 单源提供 `base_link→camera_link`）。控制支线自带 URDF 和 `robot_state_publisher`，**不要**与 `description.launch.py` 同时启动，否则 `base_link→wheel` TF、`/joint_states`、`/robot_description` 会重复发布。

### 两个容易踩的点

- `diff_drive_controller`：`cmd_vel_timeout=0.5s` 会保持最后一条非零命令 0.5s，想精确停车要显式发零速度；
- 本机 `ros2_controllers 2.54` 需要给每个 controller 显式传 `<controller>.params_file`，launch 已处理；详见 [ros2_control.md](ros2_control.md)。

## 验证尺度

- 单包测试：`colcon test --packages-select my_first_pkg`（`test/test_sensor_sim.py`）；
- 构建：整个 `30_ros_ws`；
- 功能：正常数据、故障注入（drop/duplicate/NaN/stamp delay）与健康门控；
- R7：`check_urdf`、`tf2_echo`/`view_frames`、controller active + odom/TF、真实相机 800×1280 rgb8；
- 上板：RK3568 上重复同一套构建和 launch。

## 50_scripts 分类

```text
50_scripts/
├── build_ws.sh                     # 构建入口（全量或指定包）
├── bringup/
│   └── start_sensor_health.sh      # 启动三节点全链
├── healthcheck/
│   └── healthcheck.sh              # /force_health → exit 0/1
└── test/
    └── run_tests.sh                # colcon test + test-result
```

新脚本按用途放子目录；入口脚本自己定位工程根并 source `setup_env.sh`，不依赖调用者 cwd。R7 支线目前直接用 `ros2 launch <包> ...`，尚未新增启动脚本。

## colcon 的 install 与 systemd 调用

- `colcon build` 把包安装到 `30_ros_ws/install`，不是 `/opt`；
- `--symlink-install`：Python/launch/config/urdf/rviz 走软链接；C++ 仍需重编；
- 新终端/systemd 不继承环境，入口脚本必须 source `setup_env.sh`；
- 已安装的 `sensor-chain.service`（模板 `60_services/sensor-chain.service.in`）调用 `50_scripts/bringup/start_sensor_health.sh`；
- 常用：`systemctl status sensor-chain.service`、`journalctl -u sensor-chain.service -n 50`；
- 服务不继承 SSH 终端环境，脚本内部会 source `setup_env.sh`；
- `build_ws.sh` / `test/run_tests.sh` 手动或 CI 用；`healthcheck.sh` 可配 `ExecStartPre`/timer。

## install 目录读法

`30_ros_ws/install` 是 `colcon build` 的产物，不是源码，不手改。

```text
install/
  .colcon_install_layout     isolated
  COLCON_IGNORE               让 colcon 忽略该目录
  setup.bash                  chain：/opt/ros/humble + 本 install
  local_setup.bash            只加载本 install
  <pkg>/lib/<pkg>/             ros2 run 找可执行文件/脚本
  <pkg>/share/<pkg>/           ros2 launch、get_package_share_directory 找 launch/config/urdf/rviz
  <msg_pkg>/include|lib|local/lib/python3.10/dist-packages/   消息绑定
```

## systemd 服务（R6）

- 单元：`/etc/systemd/system/sensor-chain.service`（由 `60_services/sensor-chain.service.in` 渲染）；
- `ExecStartPre=/usr/bin/sleep 15`，`Restart=on-failure`，`KillSignal=SIGINT`；
- `systemctl is-enabled sensor-chain.service` → enabled；`systemctl is-active` → active；
- 改 unit/安装：`sudo bash 60_services/install_sensor_service.sh`。

## R7 支线专题

- [urdf_tf.md](urdf_tf.md)
- [ros2_control.md](ros2_control.md)
- [camera_bringup.md](camera_bringup.md)

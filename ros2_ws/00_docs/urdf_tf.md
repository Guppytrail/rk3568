# URDF / TF 最小机器人

R7 已重建。包：`my_robot_description`。目标：用最小 URDF 把 `base_link`、传感器、轮子的坐标系和 TF 树搭起来，给相机/控制/后续 RViz 用。

## 文件

```text
my_robot_description/
├── urdf/demo_robot.urdf
├── launch/description.launch.py   # joint_state_publisher + robot_state_publisher
├── launch/display.launch.py       # 再加 GUI joint_state_publisher_gui + RViz2
└── rviz/robot.rviz
```

## 坐标系

```text
base_link                      x 向前、y 向左、z 向上；位于两驱动轮轴线中点
  ├── base_scan      (0,     0,      0.10)   固定
  ├── camera_link    (0.18,  0,      0.03)   固定
  ├── imu_link       (0,     0,      0.05)   固定
  ├── left_wheel     (0,    +0.145, -0.04)   continuous joint（动态 TF）
  ├── right_wheel    (0,    -0.145, -0.04)   continuous joint（动态 TF）
  └── caster_wheel   (0.12,  0,     -0.07)   固定
```

## URDF 要点

- 驱动轮半径 0.06 m、轮距 0.29 m（2×0.145）；`base_link` 在轴线中点，万向轮球底和驱动轮底面都在 z=-0.10 m；
- 轮子用 `continuous` joint；joint origin `rpy="-1.5708 0 0"` 把轮轴转到 parent 的 +y 方向，joint axis 在 child 下为 `(0,0,1)`，所以轮子绕轮轴滚动，而不是绕竖直轴转；
- `joint_state_publisher` 默认以 10 Hz 发两个轮子的关节状态（默认角度 0），`robot_state_publisher` 据此发动态 `/tf`；固定关节进 `/tf_static`；
- 本文件只有 visual，无 collision/inertial，仅用于 TF/RViz；不是 Gazebo/物理仿真模型；
- `camera_link` 是相机支线共用的 frame；颜色使用顶层 `<material>` 定义。

## 运行

```bash
source /root/rk3568/ros2_ws/40_config/setup_env.sh
ros2 launch my_robot_description description.launch.py
```

带 RViz（需要 X11 桌面）：

```bash
ros2 launch my_robot_description display.launch.py
```

## 验证与实测（R7）

另开终端（先 source）：

```bash
ros2 node list
ros2 topic echo /joint_states --once
ros2 run tf2_ros tf2_echo base_link base_scan
ros2 run tf2_ros tf2_echo base_link camera_link
ros2 run tf2_tools view_frames
```

实测结果（2026-12-30）：

```text
base_link -> base_scan   : Translation [0.000, 0.000, 0.100]
base_link -> camera_link : Translation [0.180, 0.000, 0.030]
base_link -> imu_link    : Translation [0.000, 0.000, 0.050]
base_link -> left_wheel  : Translation [0.000, 0.145, -0.040]
base_link -> caster_wheel: Translation [0.120, 0.000, -0.070]
```

`/joint_states` 实测含 `left_wheel_joint`、`right_wheel_joint`（position 初始 0）。`view_frames` 等 5 秒后生成 `frames_<时间>.gv` 和 `.pdf`，图中 `base_link` 有 6 个子 frame：静态 4 个（base_scan/camera_link/imu_link/caster_wheel）+ 动态 2 个（left_wheel/right_wheel，约 10 Hz；`view_frames` 对静态边显示的 10000 Hz 是占位值）。

说明：`display.launch.py` 需要桌面环境，本次无桌面验收只跑了 `description.launch.py` 的命令行验证；RViz 配置已安装到 `share/my_robot_description/rviz/robot.rviz`。

## 与其他支线的边界

- **相机**：`my_camera` 的 `frame_id` 用 `camera_link`；与 `description.launch.py` 同跑时，TF 由本 URDF 唯一提供，相机 launch 默认不再发静态 TF；
- **控制**：`my_ros2_control_demo` 自带独立 URDF 和 `robot_state_publisher`（同一套轮距/轮半径，但多了 `<ros2_control>`）。**不要同时启动 `description.launch.py` 和 `mock_diffbot.launch.py`**：两边都会发布 `base_link→left/right_wheel` 动态 TF、`/joint_states` 和 `/robot_description`，会重复广播；
- 后续若要合并，应让控制支线复用同一份 URDF（或 xacro 参数），只保留一个 `robot_state_publisher`。

## 下一步可扩展

- 给 link 补 inertial/collision，用于 Gazebo/物理仿真；
- 相机增加 `camera_optical_frame`（z 向前、x 向右、y 向下）和标定 TF；
- 用 xacro 参数化轮距/轮半径，统一 `my_robot_description` 与 `my_ros2_control_demo`。

# my_robot_description

R7 支线：最小机器人 URDF/TF 描述，供 TF 查询、RViz 展示，以及给相机/控制支线提供统一坐标系。

## 文件

```text
my_robot_description/
├── urdf/demo_robot.urdf        # 1 个 base_link + 5 个子 link
├── launch/description.launch.py # joint_state_publisher + robot_state_publisher
├── launch/display.launch.py     # 上方 + RViz（需要桌面）
└── rviz/robot.rviz              # RViz 配置
```

## 坐标系

```text
base_link                      x 向前、y 向左、z 向上
  ├── base_scan      (0,     0,      0.10)   固定
  ├── camera_link    (0.18,  0,      0.03)   固定
  ├── imu_link       (0,     0,      0.05)   固定
  ├── left_wheel     (0,    +0.145, -0.04)   continuous joint
  ├── right_wheel    (0,    -0.145, -0.04)   continuous joint
  └── caster_wheel   (0.12,  0,     -0.07)   固定
```

- 驱动轮半径 0.06 m、轮距 0.29 m，轮轴沿 y 方向，绕轮轴滚动；
- 驱动轮底面与万向轮球底均落在 z=-0.10 m；
- 本文件只含 visual，无 collision/inertial，定位是 TF/RViz 最小描述；
- `camera_link` 是相机支线使用的统一 frame（不是旧版的 `camera_frame`）。

## 运行

```bash
source /root/rk3568/ros2_ws/40_config/setup_env.sh
ros2 launch my_robot_description description.launch.py
```

`joint_state_publisher` 提供两个 continuous joint 的状态（默认 0），`robot_state_publisher` 发布 `/robot_description`、`/tf_static` 和由 joint_states 驱动的 `/tf`。

带 RViz：

```bash
ros2 launch my_robot_description display.launch.py
```

`display.launch.py` 需要 X11/桌面；SSH 无桌面环境时只用 `description.launch.py` 做命令行 TF 验证。

## 验证

另开终端（同样先 source）：

```bash
ros2 node list
ros2 run tf2_ros tf2_echo base_link base_scan
ros2 run tf2_ros tf2_echo base_link camera_link
ros2 run tf2_tools view_frames
```

预期 `tf2_echo` 读到：

```text
base_link -> base_scan   : translation [0, 0, 0.1]
base_link -> camera_link : translation [0.18, 0, 0.03]
base_link -> left_wheel  : translation [0, 0.145, -0.04]
```

`view_frames` 在板端会生成 `frames_*.gv` 和 `.pdf`；查看方式见 `00_docs/urdf_tf.md`。

R7 实测：`tf2_echo` 读到的 `base_link→base_scan` 为 `[0,0,0.10]`、`base_link→camera_link` 为 `[0.18,0,0.03]`；`view_frames` 图中 `base_link` 下包含全部 6 个子 frame（静态 4 个：`base_scan`、`camera_link`、`imu_link`、`caster_wheel`；动态 2 个：`left_wheel`、`right_wheel`）。`display.launch.py` 需要桌面，R7 验收只做了无桌面命令行验证。

## 边界

- 不是完整仿真模型：没有惯性、碰撞、关节动力学和传感器插件；
- 只提供静态几何关系与轮子 joint state，不控制真实电机；
- 轮子角度由 `joint_state_publisher` 给定，不与任何里程计/硬件同步。

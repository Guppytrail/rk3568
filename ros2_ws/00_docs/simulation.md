# VM 仿真环境

## 目的

用 x86 VM 学 ROS2 / Gazebo / SLAM / Nav2，再把结果部署到 RK3568。

## 已安装（2026-12-13，VM）

```text
ros-humble-gazebo-ros-pkgs
ros-humble-turtlebot3-gazebo
ros-humble-turtlebot3-navigation2
ros-humble-slam-toolbox
ros-humble-nav2-bringup
```

## 启动 Gazebo

先设置环境（避免联网拉模型导致卡住）：

```bash
export GAZEBO_MODEL_DATABASE_URI=
export GAZEBO_MODEL_PATH=/opt/ros/humble/share/turtlebot3_gazebo/models:/usr/share/gazebo-11/models
export GAZEBO_PLUGIN_PATH=/opt/ros/humble/lib:/usr/lib/x86_64-linux-gnu/gazebo-11/plugins
export TURTLEBOT3_MODEL=burger
export DISPLAY=:0
```

然后：

```bash
source /opt/ros/humble/setup.bash
export TURTLEBOT3_MODEL=burger
ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py
```

注意：需要 VM 图形桌面/X11；当前 VM 以 tty2 登录、没有 Xorg，`gzclient` 会失败，`gzserver` 可以起。

## SLAM

```bash
ros2 launch slam_toolbox online_async_launch.py use_sim_time:=true
```

## Nav2

```bash
ros2 launch turtlebot3_navigation2 navigation2.launch.py use_sim_time:=true
```

## SLAM 验证

```bash
ros2 launch slam_toolbox online_async_launch.py use_sim_time:=true
rviz2 -d /opt/ros/humble/share/slam_toolbox/config/slam_toolbox_default.rviz
```

键盘遥控：

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

验证 `/scan`、`/odom`、`/map` 和 TF。

## 学习顺序

1. Gazebo 空世界 + TurtleBot3 模型；
2. `/scan`、`/odom`、`/tf` 观察；
3. slam_toolbox 建图；
4. 保存地图；
5. Nav2 定位/规划/控制；
6. 再把小场景部署到 RK3568。

## 已知问题

- VM 当前没有图形会话，`gzclient` 退出 -6；启动桌面后再跑完整 GUI。
- TurtleBot3 的 `TURTLEBOT3_MODEL` 必须设置。
- 资源有限时用 `gzserver` 只跑物理/传感器，RViz 另开或远程。

## Nav2 已跑通

保存地图后：

```bash
export TURTLEBOT3_MODEL=burger
ros2 launch turtlebot3_navigation2 navigation2.launch.py \
  use_sim_time:=true map:=$HOME/maps/tb3_map.yaml
```

RViz：

1. `2D Pose Estimate` 设置初始位姿；
2. 激光与地图对齐；
3. `Nav2 Goal` 给目标；
4. 观察全局路径、局部路径、`/cmd_vel`。

注意：初始位姿不准或 VM 负载过高会导致 `Failed to make progress`。

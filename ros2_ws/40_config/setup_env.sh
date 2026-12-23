#!/usr/bin/env bash
# ============================================================
# 40_config/setup_env.sh — 本工程的 ROS2 环境入口（R1 手写）
#
# 干什么：在【当前 shell】里加载两套环境，并选好 DDS 域号。
#   1) ROS2_WS          → 工程根目录变量，后面的脚本都会读它
#   2) /opt/ros/humble  → underlay（底层 ROS2）
#   3) 30_ros_ws/install→ overlay（本工程 colcon build 的产物，可能还不存在）
#   4) ROS_DOMAIN_ID    → 同一域里的节点才能互相发现
#
# 用法：source /root/ros2_ws/40_config/setup_env.sh
# 必须 source：这样 export/source 才发生在当前 shell。
# 用 ./ 或 bash 执行会新开子 shell，退出后环境就没了。
# ============================================================

# 工程根：外部传了 ROS2_WS 就用外部的，否则默认 $HOME/ros2_ws。
# export 后子进程/脚本也能读到这个值。
ROS2_WS="${ROS2_WS:-$HOME/ros2_ws}"
export ROS2_WS

# underlay（底层）：系统安装的 ROS2 Humble。
# 它提供 ros2 命令、rclcpp/rclpy、std_msgs 等基础包。
source /opt/ros/humble/setup.bash

# overlay（上层）：本工程 colcon build 生成的 install 树。
# 第一次还没 build 时 install/setup.bash 不存在，所以先用 if 检查。
# source 它是“叠加”在 underlay 上：本工程的 my_first_pkg 等包优先被找到。
if [ -f "$ROS2_WS/30_ros_ws/install/setup.bash" ]; then
  source "$ROS2_WS/30_ros_ws/install/setup.bash"
fi

# DDS 域号：未设置时用默认 42；外部已设置则保留外部值。
# 两个终端域号不同，ros2 topic list 会互相看不到，这不是 DDS 坏了。
export ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-42}"

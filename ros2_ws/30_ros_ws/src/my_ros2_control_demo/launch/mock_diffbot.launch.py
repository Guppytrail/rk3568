"""启动 ros2_control mock 差速底盘：controller_manager + RSP + spawner。"""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import TimerAction
from launch_ros.actions import Node


def generate_launch_description():
    share = get_package_share_directory("my_ros2_control_demo")
    urdf_path = os.path.join(share, "urdf", "diffbot.urdf")
    controllers_yaml = os.path.join(share, "config", "controllers.yaml")
    with open(urdf_path, "r", encoding="utf-8") as f:
        robot_description = f.read()

    # 本机 ros2_controllers 2.54 起，每个 controller 的参数要通过
    # <controller>.params_file 显式传入；否则 controller 会用自己的默认值初始化
    # （diff_drive_controller 的 wheel_separation 默认 0.0，会直接校验失败）。
    # robot_description 也从 robot_state_publisher 的 /robot_description 话题读取，
    # 不再直接把整段 URDF 塞进 controller_manager 参数（旧方式已弃用）。
    control_node = Node(
        package="controller_manager",
        executable="ros2_control_node",
        output="screen",
        parameters=[
            controllers_yaml,
            {
                "joint_state_broadcaster.params_file": controllers_yaml,
                "diff_drive_controller.params_file": controllers_yaml,
            },
        ],
        remappings=[("~/robot_description", "/robot_description")],
    )
    robot_state_publisher = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        name="robot_state_publisher",
        output="screen",
        parameters=[{"robot_description": robot_description}],
    )
    joint_state_broadcaster_spawner = Node(
        package="controller_manager",
        executable="spawner",
        name="jsb_spawner",
        arguments=[
            "joint_state_broadcaster",
            "--controller-manager", "/controller_manager",
        ],
        output="screen",
    )
    diff_drive_spawner = Node(
        package="controller_manager",
        executable="spawner",
        name="diff_drive_spawner",
        arguments=[
            "diff_drive_controller",
            "--controller-manager", "/controller_manager",
        ],
        output="screen",
    )

    return LaunchDescription([
        control_node,
        robot_state_publisher,
        # 等 controller_manager 起来后再按顺序加载控制器，日志更清晰
        TimerAction(period=2.0, actions=[joint_state_broadcaster_spawner]),
        TimerAction(period=3.0, actions=[diff_drive_spawner]),
    ])

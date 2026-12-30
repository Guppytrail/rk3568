"""启动 OV5695 相机：gscam 发布 /camera/image_raw 与 /camera/camera_info。"""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    config = os.path.join(get_package_share_directory("my_camera"), "config", "camera.yaml")

    camera_node = Node(
        package="gscam",
        executable="gscam_node",
        name="gscam_publisher",
        output="screen",
        parameters=[config],
    )

    # 默认不发布 TF：与 my_robot_description 同跑时由 URDF 唯一提供
    # base_link -> camera_link。只有单独启动相机时才把 publish_camera_tf 设为 true。
    camera_tf = Node(
        package="tf2_ros",
        executable="static_transform_publisher",
        name="camera_tf",
        output="screen",
        arguments=[
            "--x", "0.18", "--y", "0", "--z", "0.03",
            "--roll", "0", "--pitch", "0", "--yaw", "0",
            "--frame-id", "base_link", "--child-frame-id", "camera_link",
        ],
        condition=IfCondition(LaunchConfiguration("publish_camera_tf")),
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            "publish_camera_tf",
            default_value="false",
            description="Publish base_link->camera_link static TF (only when not using robot_state_publisher/URDF).",
        ),
        camera_node,
        camera_tf,
    ])

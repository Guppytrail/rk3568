from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    config = os.path.join(
        get_package_share_directory("my_first_pkg"),
        "config",
        "sensor_sim.yaml",
    )
    return LaunchDescription([
        Node(
            package="my_first_pkg",
            executable="sensor_sim.py",
            name="sensor_sim",
            output="screen",
            parameters=[config],
        ),
    ])

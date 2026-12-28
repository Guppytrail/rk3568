from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    share = get_package_share_directory("my_first_pkg")
    sensor_params = os.path.join(share, "config", "sensor_sim.yaml")
    monitor_params = os.path.join(share, "config", "force_monitor.yaml")
    consumer_params = os.path.join(share, "config", "force_consumer.yaml")
    return LaunchDescription([
        Node(
            package="my_first_pkg",
            executable="sensor_sim.py",
            name="sensor_sim",
            output="screen",
            parameters=[sensor_params],
        ),
        Node(
            package="my_first_pkg",
            executable="force_monitor.py",
            name="force_monitor",
            output="screen",
            parameters=[monitor_params],
        ),
        Node(
            package="my_first_pkg",
            executable="force_consumer.py",
            name="force_consumer",
            output="screen",
            parameters=[consumer_params],
        ),
    ])

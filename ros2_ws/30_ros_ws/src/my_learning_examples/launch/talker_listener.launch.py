# R2 教学示例：talker/listener。已从 my_first_pkg 拆到独立教学包，
# 不属于力传感器主链。
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(package="my_learning_examples", executable="talker", name="my_talker", output="screen"),
        Node(package="my_learning_examples", executable="listener", name="my_listener", output="screen"),
    ])


cmake_minimum_required(VERSION 3.8)
project(my_force_msgs)

find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)
find_package(std_msgs REQUIRED)

# 从 .msg 生成 C++ 和 Python 的消息绑定代码。
# DEPENDENCIES std_msgs：因为 ForceSample.msg 里用了 std_msgs/Header。
rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/ForceSample.msg"
  DEPENDENCIES std_msgs
)

ament_package()

# ============================================================
# CMakeLists.txt — 告诉 colcon / CMake：这个包怎么编、装到哪
# colcon build 发现 package.xml 后，会按 build_type=ament_cmake 调用本文件。
# ============================================================

cmake_minimum_required(VERSION 3.8)

# 包名：必须与 package.xml 的 <name>、目录名一致；
# 后面的 ${PROJECT_NAME} 会展开成 my_first_pkg。
project(my_first_pkg)

# 打开常见编译告警（学习期有帮助；不是功能必需）。
if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# 使用 C++17：ROS2 Humble 的 rclcpp 需要 C++17。
if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 17)
endif()
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# 找构建系统与依赖包；find_package 之后才能在 target 上链接它们。
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)
find_package(my_force_msgs REQUIRED)

# 把 src/talker.cpp 编成可执行文件 talker；
# ament_target_dependencies 把 rclcpp/std_msgs 的头文件路径与链接库接上。
add_executable(talker src/talker.cpp)
ament_target_dependencies(talker rclcpp std_msgs)

# listener 同理：一个源文件 -> 一个可执行文件。
add_executable(listener src/listener.cpp)
ament_target_dependencies(listener rclcpp std_msgs)

# 安装可执行文件到 install/my_first_pkg/lib/my_first_pkg/。
# ros2 run 就是在 install/<包>/lib/<包>/ 下找可执行文件。
install(TARGETS talker listener DESTINATION lib/${PROJECT_NAME})
install(PROGRAMS
  scripts/sensor_sim.py
  scripts/force_monitor.py
  scripts/force_consumer.py
  DESTINATION lib/${PROJECT_NAME}
)

# 注册 ament 包：生成 CMake 配置 / 环境脚本等。必须放在最后。
install(DIRECTORY config
  DESTINATION share/${PROJECT_NAME}
)

install(DIRECTORY launch
  DESTINATION share/${PROJECT_NAME}
)

if(BUILD_TESTING)
  find_package(ament_cmake_pytest REQUIRED)
  ament_add_pytest_test(test_sensor_sim test/test_sensor_sim.py)
endif()

ament_package()

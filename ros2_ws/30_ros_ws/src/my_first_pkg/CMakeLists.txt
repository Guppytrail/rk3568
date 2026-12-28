# ============================================================
# CMakeLists.txt — my_first_pkg：100Hz 仿真力传感器 + 健康链
# 包内只有 Python 节点，使用 ament_cmake 安装脚本、YAML、launch 和测试。
# ============================================================

cmake_minimum_required(VERSION 3.8)
project(my_first_pkg)

find_package(ament_cmake REQUIRED)
find_package(std_msgs REQUIRED)
find_package(my_force_msgs REQUIRED)

install(PROGRAMS
  scripts/sensor_sim.py
  scripts/force_monitor.py
  scripts/force_consumer.py
  DESTINATION lib/${PROJECT_NAME}
)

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


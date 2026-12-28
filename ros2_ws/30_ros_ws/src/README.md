# 30_ros_ws/src 包地图

| 包 | 作用 | 当前状态 |
|---|---|---|
| `my_force_msgs` | 消息契约：`ForceSample.msg` | ✅ 接口包，可供 C++/Python 使用 |
| `my_first_pkg` | 主链：sensor_sim → force_monitor → force_consumer | ✅ R3–R5 |
| `my_learning_examples` | R2 教学示例：talker/listener（`std_msgs/String`） | 教学，非主链 |
| `my_camera` | OV5695 相机支路 | 只有 README，待重建 |
| `my_ethercat_io` | EtherCAT/SOEM 桥接 | 只有 README，待重建 |
| `my_robot_description` | URDF/TF | 只有 README，待重建 |
| `my_ros2_control_demo` | ros2_control Mock | 只有 README，待重建 |

主链只依赖 `my_first_pkg` 与 `my_force_msgs`；教学示例不参与主链。

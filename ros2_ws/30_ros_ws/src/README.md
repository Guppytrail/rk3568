# 30_ros_ws/src 包地图

| 包 | 作用 | 当前状态 |
|---|---|---|
| `my_force_msgs` | 消息契约：`ForceSample.msg` | ✅ 接口包，可供 C++/Python 使用 |
| `my_first_pkg` | 主链：sensor_sim → force_monitor → force_consumer | ✅ R3–R5 |
| `my_learning_examples` | R2 教学示例：talker/listener（`std_msgs/String`） | 教学，非主链 |
| `my_robot_description` | 最小 URDF/TF（base_link + 激光/相机/IMU/两轮/万向轮） | ✅ R7 |
| `my_ros2_control_demo` | ros2_control + Mock hardware + diff_drive_controller | ✅ R7 |
| `my_camera` | OV5695 MIPI → gscam → `/camera/image_raw` / `/camera/camera_info` | ✅ R7（真实硬件，未标定） |
| `my_ethercat_io` | EtherCAT/SOEM 桥接设计 | ⏸ R7 暂缓，只有 README，无 package.xml |

主链只依赖 `my_first_pkg` 与 `my_force_msgs`；教学示例和 R7 三支线不参与主链。

R7 备注：

- `my_robot_description` 和 `my_ros2_control_demo` 各自带最小 URDF；几何参数（轮距 0.29 m、轮半径 0.06 m）保持一致；
- `my_camera` 使用的 `camera_link` 与 `my_robot_description` 中的 frame 同名；
- `my_ethercat_io_msgs` 尚未重建（随 SOEM 支线一起暂缓）。

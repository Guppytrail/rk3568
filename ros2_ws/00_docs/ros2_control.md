# ros2_control + Mock Hardware

包：`my_ros2_control_demo`。

- `urdf/diffbot.urdf`：左右轮 continuous + `<ros2_control>` 块；
- `config/controllers.yaml`：100Hz，joint_state_broadcaster + diff_drive_controller；
- `launch/mock_diffbot.launch.py`：controller_manager + robot_state_publisher + spawner。

运行：

    ros2 launch my_ros2_control_demo mock_diffbot.launch.py
    ros2 control list_controllers

控制器实际话题：

    /diff_drive_controller/cmd_vel_unstamped
    /diff_drive_controller/odom
    /joint_states

速度命令：

    ros2 topic pub -r 10 /diff_drive_controller/cmd_vel_unstamped \
      geometry_msgs/msg/Twist "{linear: {x: 0.2}, angular: {z: 0.3}}"

验证：`odom` 位置从 0 变化到 x≈0.178、y≈0.024；两个 controller active。

下一步：把 `mock_components/GenericSystem` 换成真实 hardware_interface。

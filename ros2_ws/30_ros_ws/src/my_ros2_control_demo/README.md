# my_ros2_control_demo

ros2_control + mock hardware + diff_drive_controller 实验。

无实物电机：`mock_components/GenericSystem` 模拟左右轮状态/命令。

## 运行

```bash
ros2 launch my_ros2_control_demo mock_diffbot.launch.py
```

## 验证

```bash
ros2 control list_controllers
ros2 topic echo /joint_states --once
ros2 topic echo /odom --once
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.2}, angular: {z: 0.0}}"
```

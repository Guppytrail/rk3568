# my_robot_description

最小机器人 URDF/TF 实验：base_link、激光、相机、IMU、左右轮、万向轮。

## 运行

```bash
ros2 launch my_robot_description description.launch.py
```

## 验证

```bash
ros2 run tf2_ros tf2_echo base_link base_scan
ros2 run tf2_ros tf2_echo base_link camera_link
ros2 run tf2_tools view_frames
```

轮子是 continuous joint，由 joint_state_publisher 提供状态；VM 上用 `display.launch.py` 可视化。

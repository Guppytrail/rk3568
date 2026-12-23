# URDF / TF 最小机器人

## 包

```text
my_robot_description
  urdf/demo_robot.urdf
  launch/description.launch.py
```

## 链路

```text
base_link
  ├── base_scan      (0, 0, 0.10)
  ├── camera_link    (0.18, 0, 0.03)
  ├── imu_link       (0, 0, 0.05)
  ├── left_wheel     (-0.10, +0.145, -0.04)
  ├── right_wheel    (-0.10, -0.145, -0.04)
  └── caster_wheel   (0.12, 0, -0.04)
```

左右轮是 continuous joint，由 joint_state_publisher 提供状态。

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

实测：

```text
base_link -> base_scan : translation [0,0,0.1]
base_link -> camera_link : translation [0.18,0,0.03]
```

## 下一步

- 轮子改 continuous joint；
- 加 joint_state_publisher；
- RViz 看 robot model；
- 再学 QoS/executor。

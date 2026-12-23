# my_first_pkg

最小 ROS2 学习包：C++ talker/listener + Python 假力传感器。

## 接口

| 项目 | 值 |
|---|---|
| 话题 | /force_raw |
| 消息 | my_force_msgs/msg/ForceSample |
| frame_id | force_sensor |
| 频率 | 由 rate_hz 参数控制，默认 100 Hz |

## 参数

配置文件：config/sensor_sim.yaml

| 参数 | 默认值 | 说明 |
|---|---|---|
| rate_hz | 100.0 | 发布频率 |
| frame_id | force_sensor | 传感器坐标系 |
| force_z_base | 10.0 | Fz 基值 |
| force_z_amplitude | 0.5 | Fz 正弦幅值 |
| force_z_frequency_hz | 0.5 | Fz 变化频率 |

## 构建

```bash
cd ~/ros2_ws
colcon build --symlink-install
source install/setup.bash
```

## 运行

```bash
ros2 launch my_first_pkg talker_listener.launch.py
ros2 launch my_first_pkg sensor_sim.launch.py
ros2 launch my_first_pkg sensor_health.launch.py   # 传感器 + 健康监控 + 消费节点
```

## 测试

```bash
colcon test --packages-select my_first_pkg
colcon test-result --verbose
```

## 边界

- 这是假传感器，不连接真实硬件；
- 只发原始数据，不做滤波/标定；
- Python 100 Hz 原型；1 kHz 实时采集后续用 C++/RT；
- 参数归本包 config，不写死在 launch 或代码里。

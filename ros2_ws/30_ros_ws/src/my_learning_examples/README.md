# my_learning_examples

R2 阶段的 ROS2 教学示例（talker/listener）。它已经**从 `my_first_pkg` 拆出**，
不属于力传感器主链；保留它是为了能随时重看最小 Topic 收发。

- 话题：`/my_chatter`（`std_msgs/msg/String`）
- 节点：`my_talker`、`my_listener`

## 运行

```bash
source ros2_ws/40_config/setup_env.sh
ros2 launch my_learning_examples talker_listener.launch.py
```

## 与主链的关系

`my_first_pkg` 只负责 `sensor_sim → force_monitor → force_consumer`；
本包的 `talker/listener` 不参与数据链，也没有 QoS 传感器约定。


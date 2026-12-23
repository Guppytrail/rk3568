# QoS / Executor 实验

## 传感器流 QoS

`/force_raw` 使用 ROS2 `SensorDataQoS`：

    BEST_EFFORT + VOLATILE + KEEP_LAST(5)

修改文件：

- `my_first_pkg/scripts/sensor_sim.py`
- `my_first_pkg/scripts/force_monitor.py`
- `my_first_pkg/scripts/force_consumer.py`

`/force_health`、`/force_used` 保持默认 RELIABLE。

## 验证

    ros2 topic info -v /force_raw
    ros2 topic echo /force_raw --once
    ros2 topic echo /force_raw --once --qos-reliability best_effort

实测：默认 reliable echo 收不到；best_effort echo 正常；消费者 accepted 持续增长。

## Executor 实验

    ros2 run my_first_pkg executor_demo.py --ros-args -p mode:=single
    ros2 run my_first_pkg executor_demo.py --ros-args -p mode:=multi

结果：

- single：fast 被 slow sleep 阻塞；
- multi + 独立回调组：fast 持续 10Hz，slow 并行。

## 结论

- 高频传感器流用 BEST_EFFORT；控制/状态用 RELIABLE；
- QoS 失配静默失败；
- 慢回调不能放在高频/实时回调组里。

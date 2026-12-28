# my_first_pkg

100Hz 仿真力传感器主链（R3–R5）。只做仿真数据、健康监控和健康门控，不连接真实硬件。

## 节点与话题

| 可执行 | 订阅 | 发布 | 关键行为 |
|---|---|---|---|
| `sensor_sim.py` | — | `/force_raw` (`my_force_msgs/ForceSample`) | 100Hz 正弦力、sensor_data QoS；支持故障注入 |
| `force_monitor.py` | `/force_raw` | `/force_health` (`std_msgs/String`) | 5Hz 发健康状态，检测缺口/重复/NaN/时间戳 |
| `force_consumer.py` | `/force_raw` + `/force_health` | `/force_used` (`std_msgs/Float64`) | 只有 health 新鲜且 healthy 时才发布 `fz` |

```text
sensor_sim -> /force_raw -> force_monitor -> /force_health
                              |                   |
                              +-> force_consumer -+-> /force_used
```

R2 的 `talker.cpp` / `listener.cpp` 教学节点已拆到独立包 `my_learning_examples`，不属于本主链。

## 参数（config/）

- `sensor_sim.yaml`：`rate_hz`、`frame_id`、`force_z_base`、`force_z_amplitude`、`force_z_frequency_hz`，以及故障注入 `drop_every_n` / `duplicate_every_n` / `nan_every_n` / `stamp_delay_s`；
- `force_monitor.yaml`：`stale_timeout_s`、`stamp_timeout_s`、`stamp_future_tolerance_s`、`expected_rate_hz`；
- `force_consumer.yaml`：`health_timeout_s`。

## 运行

```bash
source ros2_ws/40_config/setup_env.sh
ros2 launch my_first_pkg sensor_health.launch.py      # 三节点全链
ros2 launch my_first_pkg sensor_sim.launch.py         # 单节点仿真源
```

也可以用脚本（R5）：

```bash
ros2_ws/50_scripts/build_ws.sh
ros2_ws/50_scripts/test/run_tests.sh
ros2_ws/50_scripts/bringup/start_sensor_health.sh
ros2_ws/50_scripts/healthcheck/healthcheck.sh
```

## 测试

`test/test_sensor_sim.py` 测试 `compute_force_z` 的零点与峰值；`50_scripts/test/run_tests.sh` 执行 `colcon test` 并汇总结果。

## 边界

- 纯仿真：sensor_sim 不读真实传感器，force_consumer 不驱动硬件；
- 只发原始采样，不做滤波/标定；健康判断在 force_monitor，不在 sensor_sim；
- 100Hz Python 原型；1 kHz RT 采集后续用 C++/RT 再做；
- 参数在 `config/`，不写死在 launch 里。

# 代码与软件架构阅读路线

> 目标：不是“看 AI 总结”，而是能自己从消息契约追到节点、线程、话题、参数、失败路径。
> 当前代码是学习版，不是生产代码；重点是架构和工程判断。
>
> R7 状态：力传感器主链、模型/控制/相机均已重建；EtherCAT（`my_ethercat_io` / `my_ethercat_io_msgs`）与 `executor_demo.py` / `lifecycle_demo.py` 尚未重建，下面相关条目保留作后续目标，当前目录中不存在。

## 一、先看全貌（10 分钟）

```text
传感器链：sensor_sim -> /force_raw -> force_monitor -> /force_health
                                      force_consumer -> /force_used
EtherCAT：STM32 <-> eth1 <-> SOEM <-> my_ethercat_io -> /ethercat_io/state
                                                     -> /ethercat_io/health
相机：OV5695 -> rkisp -> gscam -> /camera/image_raw
模型：URDF -> robot_state_publisher -> TF
控制：mock hardware -> controller_manager -> diff_drive_controller
```

先读：

- `00_docs/architecture.md`
- `00_docs/qos_executor.md`、`ros2_control.md`、`lifecycle.md`
- 对应学习板笔记 `2026-12-14_QoS与Executor实验.md`、`2026-12-14_ros2_control与Lifecycle.md`

## 二、读代码的方法：三遍法

每一遍只回答一个问题：

```text
第 1 遍：契约 —— 输入/输出是什么？消息字段是什么？谁生产、谁消费？
第 2 遍：数据流 —— 一条数据从发布到消费经过哪些函数、哪些线程/回调？
第 3 遍：失败路径 —— 超时、NaN、重复、QoS 失配、线程阻塞时会发生什么？
```

每个节点都问五个问题：

1. 订阅/发布哪些 topic、什么类型、什么 QoS？
2. 参数有哪些、默认值是什么、谁改？
3. 回调运行在哪个 executor/回调组？会不会阻塞？
4. 异常/超时/坏数据怎么处理？是 fail-closed 还是 fail-open？
5. 如果换成真实硬件，哪一层替换、哪一层不动？

## 三、推荐阅读顺序

### 第 1 阶段：消息契约（10 分钟）

- `my_force_msgs/msg/ForceSample.msg`（13 行）：
  `header / data_no / fx..mz`；为什么要有 `data_no` 和 `header.stamp`？
- `my_ethercat_io_msgs/msg/EthercatIoState.msg`（11 行）；
  `EthercatIoCommand.msg`（3 行）；
  为什么状态里包含 `healthy`、`wkc`、`inputs`、`outputs`？

### 第 2 阶段：传感器链 Python（约 1~2 小时）

按这个顺序读：

1. `my_first_pkg/scripts/sensor_sim.py`（113 行）
   - 生产什么数据；`data_no` 怎么递增；
   - `drop_every_n / duplicate_every_n / nan_every_n / stamp_delay_s` 如何注入故障；
   - 发布 QoS 是什么。
2. `my_first_pkg/scripts/force_monitor.py`（137 行）
   - `on_sample` 检查了哪 4 类问题；
   - `publish_health` 的 `healthy` 逻辑；
   - 为什么监控节点不直接控制消费者。
3. `my_first_pkg/scripts/force_consumer.py`（70 行）
   - 为什么同时检查 `healthy` 和 `health_fresh`；
   - 健康消息断流时为什么拒绝数据（fail-closed）。
4. `my_first_pkg/launch/sensor_health.launch.py`（36 行）和 `config/*.yaml`
   - 参数如何从 YAML 进入节点；
   - 节点名、可执行文件名、包名怎么对应。
5. `my_first_pkg/test/test_sensor_sim.py`（24 行）：
   - 目前只测了纯函数；哪些链路还没有测试？

### 第 3 阶段：Executor / QoS / Lifecycle（约 1 小时）

- `executor_demo.py`（56 行）：两个 timer、两个回调组、single vs multi；
- `lifecycle_demo.py`（64 行）：`on_configure`、`create_lifecycle_publisher`、`on_activate`、`on_cleanup`；
- `sensor_sim.py` / `force_monitor.py` / `force_consumer.py` 中的 `qos_profile_sensor_data`；
- 对照 ROS2 基础资料继续理解。

### 第 4 阶段：EtherCAT 桥接（约 2 小时，C++，R7 暂缓）

- `my_ethercat_io/src/ethercat_io_node.cpp`（176 行）：
  - 构造函数：ec_init / ec_config_init / ec_config_map / OP；
  - 为什么有单独的 `cycle_thread_`；
  - `std::atomic` 命令、`std::mutex` 数据快照；
  - 周期里 `ec_send_processdata`、`ec_receive_processdata`、WKC 判断；
  - 析构时为什么清输出、请求 INIT、ec_close；
- `scripts/ethercat_io_monitor.py`（60 行）：STALE / UNHEALTHY / WKC_BAD 逻辑；
- `launch/ethercat_io_health.launch.py`：两节点如何配合；
- 对照 `00_docs/ethercat_bringup.md` 和 KB EtherCAT 文章。

### 第 5 阶段：模型 / 控制 / 相机（约 1 小时，R7 已重建）

- `my_robot_description/urdf/demo_robot.urdf`：link/joint/origin、fixed vs continuous、轮轴方向；
- `launch/description.launch.py` / `display.launch.py`；
- `my_ros2_control_demo/urdf/diffbot.urdf`：`<ros2_control>` 块、`mock_components/GenericSystem`；
- `config/controllers.yaml` 与 `launch/mock_diffbot.launch.py`：controller_manager + spawner 时序、`<controller>.params_file`、`/robot_description` 话题；
- `my_camera/config/camera.yaml` 与 `launch/camera.launch.py`：GStreamer 管线、gscam 参数、frame 与可选静态 TF；
- 对照 `00_docs/urdf_tf.md`、`ros2_control.md`、`camera_bringup.md`。

## 四、每阶段自检问题

读完传感器链，应该能回答：

```text
1. 为什么 /force_raw 用 BEST_EFFORT，而 /force_health 用 RELIABLE？
2. 如果 sensor_sim 停发，force_monitor 多久后标 STALE？消费者多久拒绝？
3. force_monitor 发现 NaN 后，health 怎么变？consumer 怎么处理？
4. 为什么 monitor 不直接写 /force_used？
```

读完 EtherCAT，应该能回答：

```text
1. 为什么 SOEM 周期线程不能直接调用 ROS2 publish？
2. 如果 WKC 掉到 1，healthy 为什么变 false？
3. 为什么输出命令用 atomic，输入数据用 mutex？
4. 如果换成 IgH，哪一段会变？
```

读完 ros2_control，应该能回答：

```text
1. mock hardware 在 URDF 哪一段声明？
2. controller_manager、joint_state_broadcaster、diff_drive_controller 谁加载谁？
3. 为什么 odom 话题是 /diff_drive_controller/odom？
4. cmd_vel_timeout 为什么会让车多走 0.5 秒？想精确停车该怎么做？
5. 本机 2.54 版本为什么要把 `<controller>.params_file` 显式传进去？
6. 换真实电机时，改哪一层、哪些不动？
```

读完 URDF/TF 与相机，应该能回答：

```text
1. 为什么 base_link 下 6 个子 frame 里，两个轮子是动态 TF、其余是静态？
2. 轮子的 joint origin rpy 和 axis 为什么要这样配？
3. 为什么相机与 URDF 同跑时，相机 launch 不再发布 base_link→camera_link？
4. 未标定时 /camera/camera_info 有哪些字段是空的？下游该怎样补？
```

## 五、边读边做的命令

```bash
source /root/rk3568/ros2_ws/40_config/setup_env.sh
ros2 node list
ros2 topic list -t
ros2 topic info -v /force_raw
ros2 node info /force_monitor
```


## 六、如何读 00_docs 里的符号

`/force_raw (my_force_msgs/ForceSample)`：

```text
/force_raw                       话题名，数据通道
开头的 /                          绝对名字，从全局命名空间开始，不是根目录
(my_force_msgs/ForceSample)       消息类型简写
完整类型：my_force_msgs/msg/ForceSample
```

对比：

```text
话题名 /force_raw     ≈ CAN ID / 邮箱通道
类型 ForceSample      ≈ 帧结构体/协议格式
```

命名空间：

```text
/force_raw            全局话题
force_raw             相对名字
/robot/force_raw      带命名空间
~/force_raw           节点私有话题
```

架构图读法：

```text
sensor_sim
  | /force_raw (my_force_msgs/ForceSample)
  v
force_monitor
  | /force_health (std_msgs/String)
  v
force_consumer
```

每条箭头表示“谁发布 / 谁订阅”；括号表示消息类型；不是函数调用。

观察命令：

```bash
ros2 topic info /force_raw
ros2 topic echo /force_raw --qos-reliability best_effort
ros2 interface show my_force_msgs/msg/ForceSample
```

## 七、边界

- 这是学习工程，不是生产代码；
- 不复制任何内部资料；
- 读代码时以“能自己讲清链路”为标准，不以“看完了”为标准。

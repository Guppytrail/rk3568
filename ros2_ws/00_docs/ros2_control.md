# ros2_control + Mock Hardware

R7 已重建。包：`my_ros2_control_demo`。目标：先不接真实电机，用 `mock_components/GenericSystem` 模拟左右轮，让 `diff_drive_controller` 跑通命令 → 轮速 → 轮状态 → odom/TF 的闭环。

## 文件

```text
my_ros2_control_demo/
├── urdf/diffbot.urdf            # base_link + 两驱动轮 + 万向轮 + <ros2_control> 块
├── config/controllers.yaml      # controller_manager / joint_state_broadcaster / diff_drive_controller
└── launch/mock_diffbot.launch.py# controller_manager + robot_state_publisher + spawner
```

## 数据流

```text
/diff_drive_controller/cmd_vel_unstamped (geometry_msgs/Twist)
        │
        ▼
diff_drive_controller ──► 左右轮 velocity command interface
        │                         │
        │                  mock_components 积分
        │                         ▼
        │              left/right position + velocity state
        ├──► /diff_drive_controller/odom (nav_msgs/Odometry)
        └──► TF odom -> base_link

joint_state_broadcaster ──► /joint_states (sensor_msgs/JointState)
robot_state_publisher   ──► TF base_link -> left/right wheel、caster
```

## 关键参数

| 参数 | 值 | 说明 |
|---|---|---|
| `update_rate` | 100 Hz | controller_manager 控制周期 |
| `left/right_wheel_names` | `left_wheel_joint` / `right_wheel_joint` | 与 URDF 一致 |
| `wheel_separation` | 0.29 m | 2×0.145 |
| `wheel_radius` | 0.06 m | 与 URDF 一致 |
| `publish_rate` | 50 Hz | odom 发布频率 |
| `cmd_vel_timeout` | 0.5 s | 超时未收到新命令后清零速度 |
| `enable_odom_tf` | true | 发布 `odom→base_link` |
| `use_stamped_vel` | false | 订阅 `Twist`，不是 `TwistStamped` |

URDF 中 `<ros2_control name="MockDiffDriveSystem" type="system">` 指定插件 `mock_components/GenericSystem` 和 `calculate_dynamics=true`。它把速度指令积分成轮子位置/速度状态，回传给 controller；不是物理仿真，没有摩擦、打滑、碰撞和电机动力学。

## 运行

```bash
source /root/rk3568/ros2_ws/40_config/setup_env.sh
ros2 launch my_ros2_control_demo mock_diffbot.launch.py
```

启动后约 2 s 加载 `joint_state_broadcaster`，约 3 s 加载 `diff_drive_controller`。话题在 controller 命名空间下：

```text
/diff_drive_controller/cmd_vel_unstamped   geometry_msgs/Twist（订阅）
/diff_drive_controller/odom                nav_msgs/Odometry（发布）
/joint_states                              sensor_msgs/JointState（发布）
/tf（odom→base_link、base_link→轮子）      /tf_static
```

## 验证与实测（R7，2026-12-30）

另开终端（先 source）：

```bash
ros2 control list_controllers
ros2 control list_hardware_interfaces
ros2 topic echo /joint_states --once
ros2 topic echo /diff_drive_controller/odom --once
```

实测：

- `joint_state_broadcaster`、`diff_drive_controller` 都是 `active`；
- 命令接口 `left_wheel_joint/velocity`、`right_wheel_joint/velocity` 均为 `[claimed]`，状态接口四个可用；
- 起始 odom `x=0, y=0, yaw=0`，`odom→base_link` 为单位变换。

### 前进 / 转向 / 停车实测

发 0.2 m/s 约 1 s，再显式发一条零速度：

```bash
ros2 topic pub -r 20 /diff_drive_controller/cmd_vel_unstamped \
  geometry_msgs/msg/Twist "{linear: {x: 0.2}, angular: {z: 0.0}}"
# 1 秒后 Ctrl-C，然后立刻：
ros2 topic pub --once /diff_drive_controller/cmd_vel_unstamped \
  geometry_msgs/msg/Twist "{linear: {x: 0.0}, angular: {z: 0.0}}"
```

实测结果：

| 动作 | 结果 |
|---|---|
| 前进 0.2 m/s × 1 s + 零速 | odom `x=0.2000, y=0, yaw=0`，twist 归零；轮位置 3.3333 rad（0.2/0.06） |
| 原地转 +0.5 rad/s × 1 s + 零速 | `yaw=0.5050`，`x/y` 不变；轮速左 -1.2083、右 +1.2083 rad/s |
| 超时停车（0.1 m/s × 0.2 s，不补零，等 1 s） | 先滑行约 0.05 m，随后 twist≈0 |
| TF | 转向后 `odom→base_link` 与 odom 一致：x=0.2000、yaw=0.5050 |

### 停车语义：`cmd_vel_timeout`

`cmd_vel_timeout=0.5 s` 意味着：**停止发布后，控制器保持最后一条非零速度最多 0.5 秒才自动清零**。所以只发 1 秒就 Ctrl-C、不补零速度，车身会继续走约 0.45 秒：实测 0.2 m/s 最终 `x≈0.29 m`、0.5 rad/s 最终 `yaw≈0.73 rad`。这不是控制错误，是超时保持特性；想精确停位就显式发零速度。

## 本机版本注意事项（ros2_controllers 2.54）

本机安装的是 `controller_manager 2.54.4`、`diff_drive_controller 2.54.1`。它在加载 controller 时通过 controller_manager 的 `<controller>.params_file` 参数取各 controller 的 YAML，而不是像旧 Humble 示例那样只把 `controllers.yaml` 作为 controller_manager 参数文件传入。

只传 `controllers.yaml` 时的现象：`diff_drive_controller` 初始化报

```text
Exception thrown during init stage with message: parameter 'wheel_separation' could not be set: Parameter {wheel_separation} doesn't comply with floating point range.
```

原因是 controller 没拿到 YAML 覆盖值，用了默认值 0.0，撞上该参数 `> 0` 的校验。本包 launch 的写法：

```python
control_node = Node(
    package="controller_manager",
    executable="ros2_control_node",
    output="screen",
    parameters=[
        controllers_yaml,
        {
            "joint_state_broadcaster.params_file": controllers_yaml,
            "diff_drive_controller.params_file": controllers_yaml,
        },
    ],
    remappings=[("~/robot_description", "/robot_description")],
)
```

同时，新版 controller_manager 不再推荐直接从参数传 `robot_description`（会打印弃用告警），改为订阅 `robot_state_publisher` 发布的 `/robot_description` 话题。

## 边界与下一步

- Mock 硬件不驱动真实电机，也不接真实编码器；odom 是控制器按轮速积分的结果；
- **不要和 `my_robot_description/description.launch.py` 同时启动**：本 launch 自带 RSP 和独立 URDF，两者同时跑会重复发布 `/robot_description`、`/joint_states` 和 `base_link→wheel` TF；
- 下一步把 `mock_components/GenericSystem` 换成真实 `hardware_interface`（电机驱动 + 编码器），再调真实轮距/轮半径/减速比；
- 后续若加 Nav2，可把 `cmd_vel`/`odom` remap 到标准 `/cmd_vel`、`/odom`，并处理时间同步。

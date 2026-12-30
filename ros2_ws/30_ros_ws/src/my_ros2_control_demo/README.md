# my_ros2_control_demo

R7 支线：`ros2_control` + `mock_components/GenericSystem` + `diff_drive_controller` 差速底盘实验。无实物电机，全部在 controller_manager 内模拟。

## 文件

```text
my_ros2_control_demo/
├── urdf/diffbot.urdf            # 车体 + 两轮 + 万向轮 + <ros2_control> 块
├── config/controllers.yaml      # controller_manager 更新率、两个 controller 的参数
└── launch/mock_diffbot.launch.py# controller_manager + RSP + spawner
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
| `wheel_separation` | 0.29 m | 左右轮距离（2 × 0.145） |
| `wheel_radius` | 0.06 m | 轮半径 |
| `cmd_vel_timeout` | 0.5 s | 超过该时间没收到 cmd_vel 则停车 |
| `publish_rate` | 50 Hz | odom 发布频率 |
| `enable_odom_tf` | true | 发布 odom→base_link |
| `use_stamped_vel` | false | 订阅 Twist，而不是 TwistStamped |

硬件插件：`mock_components/GenericSystem`，参数 `calculate_dynamics=true` 会把速度指令积分成轮子位置/速度状态，并回传给 controller。它不是物理仿真：没有摩擦、打滑、碰撞和电机动力学。

## 运行

```bash
source /root/rk3568/ros2_ws/40_config/setup_env.sh
ros2 launch my_ros2_control_demo mock_diffbot.launch.py
```

启动后会等待约 3 秒：先加载 `joint_state_broadcaster`，再加载 `diff_drive_controller`。

## 验证

另开终端（先 source）：

```bash
ros2 control list_controllers
ros2 control list_hardware_interfaces
ros2 topic list | grep -E "cmd_vel|odom|joint_states"
ros2 topic echo /joint_states --once
ros2 topic echo /diff_drive_controller/odom --once
```

预期两个 controller 都是 `active`；速度命令接口 `left/right_wheel_joint/velocity` 为 `[claimed]`；`/joint_states` 包含两个轮子的 position/velocity；`/diff_drive_controller/odom` 有 pose/twist。

发速度并观察（注意话题在 controller 命名空间下）。先发约 1 秒，**再显式发一条零速度**：

```bash
# 终端 A：20Hz 发 1 秒 0.2 m/s，然后 Ctrl-C
ros2 topic pub -r 20 /diff_drive_controller/cmd_vel_unstamped \
  geometry_msgs/msg/Twist "{linear: {x: 0.2}, angular: {z: 0.0}}"

# 终端 B：立刻发一条零速度，让车停下（否则会继续滑行到超时）
ros2 topic pub --once /diff_drive_controller/cmd_vel_unstamped \
  geometry_msgs/msg/Twist "{linear: {x: 0.0}, angular: {z: 0.0}}"
```

读 `/diff_drive_controller/odom`：`x` 应约 0.20 m，`y≈0`，`yaw≈0`，twist 归零；对应轮子位置约 3.3333 rad（0.20/0.06）。再按同样方式发 `angular.z=0.5` 约 1 秒并显式发零：`x/y` 基本不动，`yaw` 应约增加 0.5 rad（实测 0.505 rad），左轮约 -1.2083 rad/s、右轮约 +1.2083 rad/s。

### 停车与 cmd_vel_timeout（重要）

`cmd_vel_timeout=0.5 s` 的含义是：**停止发布后，控制器会保持最后一条非零速度最多 0.5 秒**，然后才把命令清零。因此如果只发 1 秒就直接 Ctrl-C、不发零速度，实测 0.2 m/s 会走到 `x≈0.29 m`，0.5 rad/s 会转到 `yaw≈0.73 rad`（约 1.45 秒的运动量）。

- 想精确停住：先发一条零速度，再停止发布；
- 想验证超时保护：发 0.1 m/s 约 0.2 秒后不补零、等待 1 秒，会先滑行一小段，然后 `twist≈0`（本次实测额外滑行约 0.05 m 后停住）。

查看 TF：

```bash
ros2 run tf2_ros tf2_echo odom base_link
ros2 run tf2_ros tf2_echo base_link left_wheel
```

`odom→base_link` 的平移/航向应与 `/diff_drive_controller/odom` 一致（本次转向后两者均为 x=0.200, yaw=0.505）。

## R7 实测结果（本机 ros2_controllers 2.54）

| 项目 | 实测 |
|---|---|
| controller | `joint_state_broadcaster` active；`diff_drive_controller` active |
| 命令接口 | `left_wheel_joint/velocity`、`right_wheel_joint/velocity` 均 claimed |
| 前进（0.2 m/s × 1 s + 显式零速） | `x=0.2000, y=0, yaw=0`；轮位置 3.3333 rad |
| 原地转（0.5 rad/s × 1 s + 显式零速） | `x=0.2000, y=0, yaw=0.5050`；轮速 -1.2083 / +1.2083 rad/s |
| 超时停车 | 滑行一段后 twist 归零；`odom→base_link` 与 odom 一致 |
| 启动参数 | 本机 `diff_drive_controller 2.54.1` 需要 `<controller>.params_file`；launch 已显式传入，并从 `/robot_description` 话题取 URDF |

## 实现注意：controller 参数加载

本机 `ros2_controllers 2.54` 与常见旧 Humble 示例不同：只把 `controllers.yaml` 作为 controller_manager 参数文件传入时，controller 不会自动拿到顶层 `diff_drive_controller.ros__parameters`，于是 `wheel_separation` 用默认 0.0 并触发“must be > 0”的校验错误。本包 launch 同时传：

```python
parameters=[
    controllers_yaml,
    {
        "joint_state_broadcaster.params_file": controllers_yaml,
        "diff_drive_controller.params_file": controllers_yaml,
    },
],
```

并让 controller_manager 从 `/robot_description` 话题读取 URDF（`~/robot_description` remap），避免旧参数传入方式已弃用的告警。
## 边界与下一步

- Mock 硬件不驱动真实电机，也不读取真实编码器；
- 没有真实物理/打滑，odom 是控制器按轮速积分出的结果；
- 本 launch 自带 `robot_state_publisher` 与独立 URDF；不要与 `my_robot_description/description.launch.py` 同时运行，否则 wheel TF、`/joint_states`、`/robot_description` 会重复发布；
- 下一步是把 `mock_components/GenericSystem` 换成真实 `hardware_interface`（电机驱动/编码器），再考虑上真实底盘。

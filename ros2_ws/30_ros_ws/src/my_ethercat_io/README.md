# my_ethercat_io

> 状态：R7 暂缓（仅保留设计说明）。当前目录没有 `package.xml`/源码，不参与 colcon 构建；等 R8 系统层 IgH 1.6.8 + 1kHz 主线完成后再评估 SOEM 桥接。

SOEM 主站到 ROS2 的最小 IO 桥。

## 接口

| 话题 | 类型 | 方向 |
|---|---|---|
| `/ethercat_io/state` | `my_ethercat_io_msgs/EthercatIoState` | 发布 |
| `/ethercat_io/command` | `my_ethercat_io_msgs/EthercatIoCommand` | 订阅 |
| `/ethercat_io/health` | `std_msgs/String` | 发布（monitor） |

## 参数

| 参数 | 默认 | 说明 |
|---|---|---|
| `interface` | `eth1` | 专用 EtherCAT 网口 |
| `cycle_us` | 5000 | 周期，默认 5 ms |

## 运行

```bash
ros2 launch my_ethercat_io ethercat_io.launch.py
```

## 控制输出

```bash
ros2 topic pub /ethercat_io/command my_ethercat_io_msgs/msg/EthercatIoCommand "{outputs: 21845}" --once
```

`21845 = 0x5555`。

## 边界

- 当前只处理单从站 HBI_IO_LAN9252；
- 输入 6 字节、输出 2 字节；
- SOEM 初始化失败会抛异常，交给 systemd/launch 处理；
- 尚未做从站掉线重连。

# 开发与验证

## 环境

```bash
cd ~/ros2_ws
source 40_config/setup_env.sh
```

## 构建

```bash
50_scripts/build.sh
```

## 测试

```bash
50_scripts/test.sh
```

## 运行

```bash
50_scripts/run_sensor_health.sh
```

另一个终端：

```bash
source 40_config/setup_env.sh
ros2 topic hz /force_raw
ros2 topic echo /force_health
ros2 topic echo /force_used
```

## 验证尺度

- 单包测试：`colcon test --packages-select my_first_pkg`；
- 构建：整个 `30_ros_ws`；
- 功能：正常数据、故障注入、时间戳异常三条链；
- 上板：RK3568 上重复同一套构建和 launch。

## 环境脚本：40_config

`40_config/` 是主机级环境设置，不属于任何 ROS2 包，不参与 `colcon build`。

- `setup_env.sh`：每个新终端 `source` 一次：
  1. 设置 `ROS2_WS`（默认 `$HOME/ros2_ws`）；
  2. source `/opt/ros/humble/setup.bash`（系统 underlay）；
  3. source `30_ros_ws/install/setup.bash`（本工程 overlay）；
  4. 导出 `ROS_DOMAIN_ID=42`（未设置时）。
- `host.env`：主机默认变量（当前含 `SENSOR_CHAIN_WS`、`ROS_DOMAIN_ID`）；**当前 `setup_env.sh` 没有自动 source 它**，属于保留/主机级配置。

```bash
# 正确：影响当前 shell
source /root/ros2_ws/40_config/setup_env.sh
# 错误：子 shell 执行完环境就消失
./40_config/setup_env.sh
```

新建终端、`sudo`、systemd 服务都要各自准备环境；服务里要显式 source。

## 50_scripts 一览

| 文件 | 作用 |
|---|---|
| `build.sh` | 构建整个 `30_ros_ws`（`--symlink-install`，生成 `compile_commands.json`） |
| `test.sh` | 跑 `my_first_pkg` 测试并汇总结果 |
| `run_sensor_health.sh` | 启动 `sensor_health.launch.py`（sim + monitor + consumer） |
| `healthcheck.sh` | 从 `/force_health` 判断 `healthy=True`，0/1 退出码，供自动化 |
| `soem_pdo_test.c` | 独立 SOEM C 测试（非 ROS2、非 shell），用于裸 PDO/WKC 验证 |

注意：`healthcheck.sh` 默认 `WS=/root/ros2_ws`；非 root 或自定义路径时先设 `ROS2_WS`。`soem_pdo_test.c` 不能和 `my_ethercat_io` 同时占用 `eth1`。

## colcon 的 install 与 systemd 调用

- `colcon build` 把包安装到工作空间 `30_ros_ws/install`，不是系统 `/opt`；不需要 root；
- `--symlink-install`：Python/launch/config 走软链接；C++ 仍需重编；
- `source install/setup.bash` 后 `ros2 run/launch` 才能找到自己的包；
- 当前 `sensor-chain.service` 的 `ExecStart` 调用 `50_scripts/run_sensor_health.sh`；
- 服务不继承 SSH 终端环境，脚本内部必须 `source 40_config/setup_env.sh`；
- `build.sh`/`test.sh` 手动或 CI 用；`healthcheck.sh` 可配 `ExecStartPre`/timer；
- `sensor-chain.service` 由 `60_services/install_sensor_service.sh` 渲染模板生成。

## install 目录读法

`30_ros_ws/install` 是 `colcon build` 的产物，不是源码，不手改。

```text
install/
  .colcon_install_layout    isolated
  COLCON_IGNORE             让 colcon 忽略该目录
  setup.bash                chain：/opt/ros/humble + 本 install
  local_setup.bash          只加载本 install；调用 _local_setup_util_sh.py 解析 .dsv
  _local_setup_util_sh.py   根据各包 dsv/hook/environment 生成 export/source 命令
  <pkg>/lib/<pkg>/          ros2 run 找可执行文件/脚本
  <pkg>/share/<pkg>/        ros2 launch、get_package_share_directory 找 launch/config/urdf/package.xml
  <msg_pkg>/include|lib|local/lib/python3.10/dist-packages/  生成的 C++/Python 消息绑定
  <pkg>/share/ament_index/  包索引；colcon-core/packages/<pkg> 依赖标记
```

- `--symlink-install`：Python/launch/config/urdf 多为软链接；C++ 二进制指向 build/；
- 消息包的 install 里有 C++ 头文件、Python 模块、.so、cmake Config、msg/idl；
- source 后 AMENT_PREFIX_PATH/PYTHONPATH/LD_LIBRARY_PATH/CMAKE_PREFIX_PATH 才会包含本工程；
- 完整阅读笔记见学习板 `2026-12-15_install目录与colcon安装产物.md`。

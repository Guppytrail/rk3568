# VSCode + SSH + RK3568 的 ROS2 开发环境

> 目标：Windows 上用 VSCode Remote-SSH 直接开发 RK3568 上的 ROS2 工作空间。
> 代码在板子上，编译在板子上，调试也在板子上；Windows 只做编辑器和终端入口。

## 一、目标结构

```text
Windows VSCode
  └─ Remote-SSH ──► RK3568 Linux（Ubuntu/Debian）
                       ├─ ~/ros2_ws（源码 + build/install/log）
                       ├─ ROS2（Humble/Jazzy 或 Docker）
                       └─ EtherCAT / CAN / 串口工具
```

## 二、SSH 先通

Windows 10/11 自带 OpenSSH：

```powershell
ssh-keygen -t ed25519 -C "rk3568"
# 默认生成 C:/Users/<you>/.ssh/id_ed25519
```

把公钥装到板子（Git Bash / PowerShell）：

```bash
ssh-copy-id -i ~/.ssh/id_ed25519.pub <user>@<board-ip>
```

`~/.ssh/config`：

```text
Host rk3568
    HostName <board-ip>
    User <user>
    IdentityFile ~/.ssh/id_ed25519
    ServerAliveInterval 30
    ServerAliveCountMax 3
```

验证：

```bash
ssh rk3568 "uname -a; cat /etc/os-release | head -3; lsb_release -a 2>/dev/null"
```

### VSCode 卡在 password 提示

如果 VSCode Remote-SSH 日志停在 `user@host password:`，说明 SSH 已连通，缺的是认证：

- 先用 PowerShell 手动 `ssh <user>@<board-ip>` 确认密码能登录；
- 或改用密钥（推荐）：

```powershell
ssh-keygen -t ed25519 -f "$env:USERPROFILE\.ssh\id_ed25519_rk3568" -C "rk3568"
type "$env:USERPROFILE\.ssh\id_ed25519_rk3568.pub" | ssh <user>@<board-ip> "mkdir -p ~/.ssh && chmod 700 ~/.ssh && cat >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys"
```

然后在 `~/.ssh/config` 加：

```text
    IdentityFile ~/.ssh/id_ed25519_rk3568
```

并可在 VSCode 设置中打开 `remote.SSH.showLoginTerminal` 便于看到密码/主机密钥提示。

## 三、VSCode 插件

本机（Windows）装：

- **Remote - SSH**（必需）；
- 可选：GitLens、Error Lens、Markdown All in One。

连上板子后，在 **远程** 安装：

- C/C++（`ms-vscode.cpptools`）；
- Python（`ms-python.python`）；
- CMake Tools（`ms-vscode.cmake-tools`）；
- ROS（`ms-iot.vscode-ros`，可选）；
- YAML（`redhat.vscode-yaml`）；
- clangd（可选，替代 IntelliSense 更准）。

打开远程文件夹：`File → Open Folder → /home/<user>/ros2_ws`。

## 四、ROS2 检查与安装

先确认系统：

```bash
lsb_release -a
uname -m        # aarch64
echo $ROS_DISTRO
```

匹配关系：

| Ubuntu | ROS2 |
|---|---|
| 22.04 | Humble |
| 24.04 | Jazzy |
| 20.04 | Foxy（已 EOL，不建议新项目） |

> ⚠ **Ubuntu 18.04 不能作为现代 VSCode Remote-SSH 的开发环境**：
> VSCode 1.86+ 的 Remote-SSH Server 要求 glibc ≥ 2.28，而 Ubuntu 18.04 是 glibc 2.27。
> 即使 SSH 密码通过，远端 server 也会启动失败。
>
> 处理方式：
> 1. 18.04 VM 只保留给 RK3568 厂商 SDK 编译；
> 2. 另建 Ubuntu 22.04 VM（或直接用 RK3568 的 22.04 系统）做 ROS2 开发；
> 3. 若只能用 18.04，则用 Docker 跑 22.04 + Humble，但 VSCode Remote-SSH 仍连不进去；
> 4. 不建议退回旧版 VSCode，生态/扩展会越来越难维护。


如果 RK3568 是 Ubuntu 18.04/20.04 或 Debian：优先用 **Docker** 跑 Ubuntu 22.04 + Humble，容器用 `--network host`，EtherCAT 需要 `--cap-add NET_RAW`。

原生安装（22.04 示例）：

```bash
sudo apt update
sudo apt install ros-humble-desktop ros-dev-tools python3-colcon-common-extensions
echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc
```

## 五、工作空间

```bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws
colcon build --symlink-install --cmake-args -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
source install/setup.bash
```

建议 `.vscode/settings.json`：

```json
{
  "cmake.sourceDirectory": "${workspaceFolder}/src",
  "cmake.buildDirectory": "${workspaceFolder}/build",
  "C_Cpp.default.compileCommands": "${workspaceFolder}/build/compile_commands.json",
  "python.defaultInterpreterPath": "/usr/bin/python3"
}
```

## 六、常用任务

`.vscode/tasks.json`：

```json
{
  "version": "2.0.0",
  "tasks": [
    {
      "label": "colcon build",
      "type": "shell",
      "command": "source /opt/ros/humble/setup.bash && colcon build --symlink-install --cmake-args -DCMAKE_EXPORT_COMPILE_COMMANDS=ON",
      "problemMatcher": []
    },
    {
      "label": "ros2 launch",
      "type": "shell",
      "command": "source /opt/ros/humble/setup.bash && source install/setup.bash && ros2 launch <pkg> <launch.py>",
      "dependsOn": "colcon build",
      "problemMatcher": []
    }
  ]
}
```

## 七、调试 C++ 节点

`launch.json`（在板子上跑 gdb）：

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Debug ROS2 C++ node",
      "type": "cppdbg",
      "request": "launch",
      "program": "${workspaceFolder}/install/<pkg>/lib/<pkg>/<node>",
      "args": [],
      "cwd": "${workspaceFolder}",
      "environment": [{"name": "ROS_DOMAIN_ID", "value": "42"}],
      "MIMode": "gdb",
      "miDebuggerPath": "/usr/bin/gdb",
      "setupCommands": [{"text": "-enable-pretty-printing", "ignoreFailures": true}],
      "preLaunchTask": "colcon build"
    }
  ]
}
```

Python 节点直接用 Python 扩展的启动/附加即可。

## 八、多机 ROS2

PC 与 RK3568 同一局域网，先做最小验证：

```bash
# 两端都设置
export ROS_DOMAIN_ID=42
export ROS_LOCALHOST_ONLY=0

# 板子
ros2 run demo_nodes_cpp talker
# PC
ros2 topic list
ros2 topic echo /chatter
```

注意：

- 防火墙/组播会挡住 DDS 发现；
- 多机器人/多服务器用不同 `ROS_DOMAIN_ID` 或命名空间隔离；
- 先用 `ros2 daemon stop` 清缓存再试；
- 不要把 EtherCAT 专用网口混进 ROS2 网络。

## 九、远程图形与工具

- 不要在 SSH 上硬跑 RViz/Gazebo（X11 转发很慢）；
- 优先：PC 上跑 RViz/Foxglove/PlotJuggler，通过 ROS2 网络收数据；
- 或板子跑 `foxglove_bridge`，PC 浏览器看；
- 日志：`journalctl`、`ros2 bag`、`PlotJuggler`。

## 十、常见问题

| 现象 | 先查 |
|---|---|
| SSH 连不上 | IP/网段、密钥权限 `chmod 600`、sshd 服务 |
| 连上但 VSCode 卡 | 远程扩展装太多、网络抖动 |
| C++ 头文件红线 | `compile_commands.json` 路径、`source install/setup.bash` |
| `ros2: command not found` | `.bashrc` 是否 source、VSCode 终端是否新开 |
| 两机看不到 topic | `ROS_DOMAIN_ID`、防火墙、组播、`ROS_LOCALHOST_ONLY` |
| gdb 找不到符号 | `-DCMAKE_BUILD_TYPE=RelWithDebInfo`、可执行文件路径 |

## 十一、第一周顺序

1. SSH 免密 + VSCode Remote-SSH 打开 `~/ros2_ws`；
2. 跑通 `talker/listener`；
3. 建一个 C++/Python 包，用 `ros2 launch` 启动；
4. 用 gdb 断点调试 C++ 节点；
5. PC + RK3568 多机 topic；
6. 再上 EtherCAT/CAN-FD。

## 变更日志

| 日期 | 版本 | 说明 |
|---|---|---|
| 2026-12-07 | 1.0.0 | 建立 VSCode + Remote-SSH + RK3568 ROS2 开发环境清单：SSH、插件、工作空间、任务、gdb、多机、常见问题 |

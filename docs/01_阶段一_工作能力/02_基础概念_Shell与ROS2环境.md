# 基础概念：Shell、.sh、source 与 ROS2 underlay / overlay

> 为 `40_config/setup_env.sh` 的每一行打底。概念先懂，后面写代码才知道自己在做什么。

## 1. Shell 是什么

Shell 是命令行的**解释器**：你输入一行命令，它读取、解释并让内核执行。常见 shell 有 `sh`、`bash`、`zsh`。
我们通过 SSH 登录板子后，默认拿到的是 `bash` 交互 shell。`cd`、`ls`、`export`、`source`、`echo`、`if` 等是 shell 自己的语法/内建命令，不是独立的可执行程序。

```text
你在终端输入 → bash 解释 → 调用程序/内建命令 → 内核执行
```

## 2. `.sh` 是什么

`.sh` 是 **shell 脚本**的惯例扩展名（不是“二进制程序”）：内容是写给 shell 的文本命令，按顺序执行；第一行 `#!/usr/bin/env bash` 叫 shebang，指定解释器。

```bash
#!/usr/bin/env bash
echo "hello"
if [ -f a.txt ]; then cat a.txt; fi
```

- 可以用 `bash 文件`、`./文件` 或 `source 文件` 执行；
- `chmod +x` 给它执行位，才能 `./文件`；
- `bash -n 文件` 只检查语法、不执行。

## 3. `source`、`bash`、`./` 的区别

| 写法 | 在哪执行 | 环境变量/当前目录影响 | 用途 |
|---|---|---|---|
| `source x.sh`（或 `. x.sh`） | **当前 shell** | 会保留 | 加载环境（ROS2 setup、setup_env） |
| `bash x.sh` | 新建子 shell | 不影响当前 shell | 运行独立脚本 |
| `./x.sh` | 新建子 shell（需执行位） | 同上 | 运行独立脚本/程序 |

`setup_env.sh` 必须 `source`，就是因为 `export ROS_DOMAIN_ID` 和 `source /opt/ros/humble/setup.bash` 必须留在当前 shell。

## 4. 环境变量、PATH 与本次工程

- **环境变量**：传给当前 shell 及其子进程的 `NAME=value`；
- **PATH**：shell 查找命令的目录列表；`source /opt/ros/humble/setup.bash` 后 `ros2` 才能在 PATH 中找到；
- `ROS2_WS`：本工程根目录变量（`setup_env.sh` 会设置，脚本可复用）；
- `ROS_DOMAIN_ID`：DDS 域号，同一域才能互相发现；本工程默认 42；
- `ROS_DISTRO`：发行版名，Humble 下是 `humble`。

查看：`echo $ROS_DOMAIN_ID`、`env | grep ROS`、`command -v ros2`。

## 5. ROS2 的 underlay 与 overlay

```text
underlay（底层）  /opt/ros/humble      ← 系统安装的 ROS2 基础：ros2 命令、rclcpp/rclpy、std_msgs…
                           ↑ source /opt/ros/humble/setup.bash
overlay（上层）   ~/ros2_ws/30_ros_ws/install ← 本工程 colcon build 的产物：my_first_pkg、my_force_msgs…
                           ↑ source .../install/setup.bash
```

- **underlay** 是底层依附的 ROS2 安装树；**overlay** 是叠加在 underlay 上面的本工程安装树；
- `colcon build` 把本工程的包装到 `30_ros_ws/install`；source install 后，`ros2 run my_first_pkg …` 才能找到我们自己的包；
- overlay 叠在 underlay 之上，**不是**复制一份 ROS2；后 source 的 overlay 会修改 `AMENT_PREFIX_PATH`、`PYTHONPATH`、`LD_LIBRARY_PATH` 等搜索路径；
- setup_env.sh 先 source underlay，再（存在时）source overlay，最后设 domain；
- 新终端、sudo、systemd 服务不会自动继承终端环境，各自都要 source（`60_services` 的脚本里会看到这点）。

## 6. `setup_env.sh` 逐行

```bash
#!/usr/bin/env bash                 # 指定 bash 解释器
ROS2_WS="${ROS2_WS:-$HOME/ros2_ws}" # 已有外部值则沿用，否则默认 $HOME/ros2_ws
export ROS2_WS                      # 让子进程也能看见
source /opt/ros/humble/setup.bash   # underlay：系统 ROS2
if [ -f "$ROS2_WS/30_ros_ws/install/setup.bash" ]; then source ...; fi  # overlay：build 过才存在
export ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-42}" # 默认域号；外部设置了就尊重
```

## 7. colcon 的第一次 build（R1-2）

```bash
cd /root/rk3568/ros2_ws/30_ros_ws
colcon build --symlink-install --cmake-args -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
```

- `colcon build`：扫描 `src/`、构建所有包、生成 `build/ install/ log/`；空 src 时输出 `0 packages finished`；
- `--symlink-install`：Python/launch/config 用软链接（修改常不用重编）；C++ 仍需重编；
- `-DCMAKE_EXPORT_COMPILE_COMMANDS=ON`：生成 `compile_commands.json` 供 clangd/IDE 跳转；
- 构建在 `30_ros_ws/` 做，而不是在工程根：colcon 要能看见 `src/`。

## 8. 常见坑

- `./setup_env.sh` 不会改当前 shell → 用 `source`；
- 没 source overlay 就 `ros2 run my_first_pkg` → 找不到包；
- 域号不同（0 与 42）→ `ros2 topic list` 看不到对方，不是 DDS 挂了；
- `.sh` 里不要写 C/Python 语法；它是 shell 语言的脚本；
- `bash -n` 通过不代表逻辑对，但能挡住语法错误。

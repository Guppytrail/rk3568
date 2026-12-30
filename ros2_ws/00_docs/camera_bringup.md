# OV5695 相机 bring-up

R7 已重建并实测。包：`my_camera`。真实 OV5695 MIPI 相机经 `gscam 2.0.2` 接入 ROS2，输出 800×1280 rgb8 图像。

## 硬件与驱动

```text
接口：底板 20PIN，2.0mm 双排插针
模块：OV5695
方向：模块三角对准插槽三角，镜头朝接口缺口
/dev/video0 = rkisp_mainpath（1280×800 NV12）；/dev/video1 = rkisp_selfpath
MIPI 屏幕是 800×1280 竖屏
```

当前内核启动日志可见 `ov5695 2-0036: Detected OV005695 sensor`、`rkisp driver version: v03.00.00`，`v4l2-ctl --list-devices` 可见 `rkisp_mainpath (platform:rkisp-vir0): /dev/video0..7`。

## 为什么不用 v4l2_camera

RK3568 的 rkisp 是 **multiplanar V4L2**；`v4l2_camera` 不支持，会报 `Failed requesting pixel format: Invalid argument` / `Failed mapping device memory`。本机未安装 `v4l2_camera`，改用 `gscam`（GStreamer + appsink），已验证可用。

## 包结构与配置

```text
my_camera/
├── config/camera.yaml        # gscam 参数
└── launch/camera.launch.py   # gscam_publisher + 可选静态 TF
```

`config/camera.yaml` 核心内容：

```yaml
gscam_publisher:
  ros__parameters:
    gscam_config: "v4l2src device=/dev/video0 ! video/x-raw,format=NV12,width=1280,height=800,framerate=30/1 ! videoconvert ! videoflip method=counterclockwise ! videoconvert"
    image_encoding: "rgb8"
    frame_id: "camera_link"
    camera_name: "ov5695"
```

- GStreamer 在管线内做逆时针 90° 旋转，得到 800×1280 竖屏图像；
- `image_encoding=rgb8`（gscam 支持 rgb8/mono8/yuv422/jpeg；不支持 bgr8）；
- `frame_id=camera_link` 会同时写入 Image 与 CameraInfo 的 `header.frame_id`；不设置会打印警告并使用默认 `camera_frame`；
- `camera_name=ov5695` 不改变节点名/话题名，只给 `camera_info_manager` 决定标定文件路径 `/root/.ros/camera_info/ov5695.yaml`；缺省标定文件只会告警，不影响取图；
- gscam 2.0.2 默认节点名 `gscam_publisher`，默认话题就是 `camera/image_raw` / `camera/camera_info`（节点在 `/gscam_publisher` 下，展开为 `/camera/image_raw`、`/camera/camera_info`）；旧版 launch 里的 remap 在本版本是多余的，已去掉。

## 运行

```bash
source /root/rk3568/ros2_ws/40_config/setup_env.sh
ros2 launch my_camera camera.launch.py
```

单独启动相机（没有 URDF / RSP）时，如果需要 `base_link→camera_link`，打开内置静态 TF：

```bash
ros2 launch my_camera camera.launch.py publish_camera_tf:=true
```

`publish_camera_tf` 默认 `false`。与 `my_robot_description/description.launch.py` 同时运行时保持默认即可，由 URDF 唯一发布 `base_link→camera_link`（0.18, 0, 0.03），避免重复 broadcaster。

## 话题与字段（实测）

| 话题 | 类型 | 实测 |
|---|---|---|
| `/camera/image_raw` | `sensor_msgs/Image` | `width=800 height=1280 encoding=rgb8 step=2400 data_len=3,072,000 frame_id=camera_link` |
| `/camera/camera_info` | `sensor_msgs/CameraInfo` | `frame_id=camera_link width=0 height=0 distortion_model='' K=全 0 D=[]`（未标定） |

- QoS：RELIABLE / VOLATILE，单 publisher `gscam_publisher`；
- 启动日志会出现 `Unable to open camera calibration file [/root/.ros/camera_info/ov5695.yaml]` 和 `Camera calibration file ... not found`，是未标定时的正常告警；
- 标定前 `camera_info` 的宽高与内参为空，下游若需要 `camera_info` 标定参数，要先用 `camera_calibration` 生成 YAML。

## 验证命令

另开终端（先 source）：

```bash
ros2 node list | grep gscam
ros2 topic list | grep camera
ros2 topic info -v /camera/image_raw
ros2 topic hz /camera/image_raw
ros2 topic echo /camera/camera_info --once
ros2 run tf2_ros tf2_echo base_link camera_link
```

看图像元数据（不要直接 echo 300 万字节图像）：

```bash
python3 - <<'PY'
import time, rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
rclpy.init(); n = Node("image_check")
got = []
n.create_subscription(Image, "/camera/image_raw", lambda m: got.append(m), 1)
end = time.monotonic() + 8
while time.monotonic() < end and not got:
    rclpy.spin_once(n, timeout_sec=0.1)
m = got[0]
print(m.width, m.height, m.encoding, m.step, len(m.data), m.header.frame_id)
n.destroy_node(); rclpy.shutdown()
PY
```

实测（2026-12-30，与 sensor-chain 服务同时运行）：

```text
IMAGE: width=800 height=1280 encoding=rgb8 step=2400 data_len=3072000 frame_id=camera_link
IMAGE_RATE: frames=59 elapsed=5.97s fps=9.72 info_count=59
CAMERA_INFO: frame_id=camera_link width=0 height=0 distortion_model='' K=[0...] D_len=0
TF_BASE_CAMERA: x=0.180 y=0.000 z=0.030 q=(0.000,0.000,0.000,1.000)
```

`publish_camera_tf:=true` 单独验证时：`/camera_tf` + `/gscam_publisher` 两个节点，`tf2_echo base_link camera_link` → `Translation: [0.180, 0.000, 0.030]`；默认模式下不出现 `static_transform_publisher` 进程。

## 实测边界与待办

- **帧率未达 30fps**：并发运行 sensor-chain 时本次实测 9.7 Hz；更轻的 camera_info 探针约 12 Hz；去掉 ROS 订阅的纯 GStreamer 管线约 19 fps（侦察实测）。gscam 约占用 1 个 CPU 核，瓶颈在旋转/格式转换管线与板端并发负载；
- 稳定性：多次启动都能进入 `Started stream.`，无崩溃/重连；停止后无 gscam / static TF 残留、`/dev/video0` 无占用；
- `camera_info` 未标定，宽高/内参为 0/空；`image_proc` 未安装；
- 图像已在 GStreamer 内旋转 90°，但 `frame_id` 仍是 `camera_link`（未建立 optical frame）；做几何/标定时应增加 `camera_optical_frame`（z 前、x 右、y 下），避免再叠加 TF 旋转；
- 待办：相机标定（`camera_calibration`）、接 `image_proc`/`image_transport`、30fps 调优或在系统空闲时复测、后续接 YOLO/AprilTag/视觉 SLAM。

## 本机预览（参考，需桌面；本轮未重跑）

```bash
runuser -u topeet -- env DISPLAY=:0 XAUTHORITY=/home/topeet/.Xauthority \
  gst-launch-1.0 v4l2src device=/dev/video0 ! \
  video/x-raw,format=NV12,width=1280,height=800,framerate=30/1 ! \
  videoconvert ! videoflip method=counterclockwise ! \
  videoconvert ! xvimagesink sync=false
```

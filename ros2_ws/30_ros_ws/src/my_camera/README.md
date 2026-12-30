# my_camera

R7 支线：OV5695 MIPI 相机通过 `gscam` 接入 ROS2。实测板端：`/dev/video0`（rkisp_mainpath）→ GStreamer 逆时针旋转 90° → `/camera/image_raw`，`800×1280 rgb8`。

## 文件

```text
my_camera/
├── config/camera.yaml        # gscam_config / image_encoding / frame_id / camera_name
└── launch/camera.launch.py   # gscam_publisher + 可选静态 TF
```

## 依赖

```text
ros-humble-gscam             # 已安装，2.0.2
gstreamer1.0-tools / plugins
```

## 为什么用 gscam

- RK3568 的 rkisp 是 **multiplanar V4L2**，`v4l2_camera` 会报 `Failed requesting pixel format`；
- `gscam` 直接用 GStreamer 管线，已验证可用；
- 管线：`v4l2src device=/dev/video0 ! video/x-raw,format=NV12,width=1280,height=800,framerate=30/1 ! videoconvert ! videoflip method=counterclockwise ! videoconvert`；
- 旋转在 GStreamer 里完成，与 MIPI 竖屏方向一致；
- 相机可与 `my_robot_description/description.launch.py` 同时运行（TF 单源）；但控制支线自带另一份 URDF/RSP，不应与 `description.launch.py` 同跑。

## 运行

```bash
source /root/rk3568/ros2_ws/40_config/setup_env.sh
ros2 launch my_camera camera.launch.py
```

`gscam 2.0.2` 默认就发布 `camera/image_raw`、`camera/camera_info`（并在 `/gscam_publisher` 节点下），所以 launch 里不需要旧版 remap。

### TF 约定

- 相机消息的 `header.frame_id` 设置为 **`camera_link`**，与 `my_robot_description` 保持一致；
- 相机 launch **默认不发布 TF**。与 `description.launch.py` 同跑时，由 URDF 的 `base_link→camera_link` 唯一提供，避免重复 broadcaster；
- 单独启动相机（没有 URDF/RSP）时，可打开内置静态 TF：

```bash
ros2 launch my_camera camera.launch.py publish_camera_tf:=true
```

## 话题

| 话题 | 类型 | 说明 |
|---|---|---|
| `/camera/image_raw` | `sensor_msgs/Image` | 800×1280，rgb8，step=2400，data 3,072,000 字节 |
| `/camera/camera_info` | `sensor_msgs/CameraInfo` | 未标定：`width=height=0`，`K=0`，`D=[]`，`frame_id=camera_link` |

QoS 为 RELIABLE / VOLATILE。当前没有标定文件，所以 `camera_info` 只有 `frame_id` 有效；标定后才有内参与畸变参数。启动日志会出现 `Unable to open camera calibration file [/root/.ros/camera_info/ov5695.yaml]` 与 `Camera calibration file ... not found`，这是未标定时的正常告警，不影响取图。

## 验证

另开终端（先 source）：

```bash
ros2 node list | grep gscam
ros2 topic list | grep camera
ros2 topic info -v /camera/image_raw
ros2 topic hz /camera/image_raw
ros2 topic echo /camera/camera_info --once
```

看图像尺寸与编码（避免直接 echo 300 万字节图像数据）：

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

实测（与 sensor-chain 服务同时运行）：`width=800 height=1280 encoding=rgb8 step=2400 data_len=3072000 frame_id=camera_link`；`camera_info` 的 `frame_id=camera_link`、宽高为 0。

## 实测边界

- 源配置为 1280×800@30fps，但板端并发运行 sensor-chain 等服务时，本次 R7 验收实测图像频率约 **9.7 Hz**（59 帧/5.97 秒；更轻的 camera_info 探针约 12 Hz；纯 GStreamer 管线约 19 fps）。未达到 30 fps；gscam 约占用 1 个 CPU 核；
- 频率受限于旋转/转换管线和板端负载，不是相机掉线：多次运行均能进入 `Started stream.`，无崩溃/重连；结束时 SIGINT 可正常退出；
- 后续可减少一次 `videoconvert`、降分辨率或等系统空闲时复测；若下游依赖 30 fps，需要单独调优；
- 未标定：`camera_info` 的宽高/内参为 0/空，后续用 `camera_calibration` 生成标定文件；
- 当前只有图像像素旋转，无单独 optical frame；做视觉几何/标定时建议增加 `camera_optical_frame` 并明确轴向。

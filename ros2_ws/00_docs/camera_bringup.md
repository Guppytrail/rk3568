# OV5695 相机 bring-up

## 硬件

```text
接口：底板 20PIN，2.0mm 双排插针
模块：OV5695
方向：模块三角对准插槽三角，镜头朝接口缺口
```

MIPI 屏幕是 800×1280 竖屏。

## 驱动

```text
dmesg: ov5695 2-0036: Detected OV005695 sensor
/dev/video0: rkisp_mainpath
/dev/video1: rkisp_selfpath
```

## 为什么不用 v4l2_camera

RK3568 的 rkisp 是 **multiplanar V4L2**，`v4l2_camera` 不支持，会报：

```text
Failed requesting pixel format: Invalid argument
Failed mapping device memory
```

改用 `gscam`（GStreamer + appsink），已验证可用。

## ROS2 包

```text
my_camera
  config/camera.yaml
  launch/camera.launch.py
```

运行：

```bash
ros2 launch my_camera camera.launch.py
```

话题：

```text
/camera/image_raw    sensor_msgs/Image 800×1280 rgb8
/camera/camera_info  sensor_msgs/CameraInfo
```

图像在 GStreamer 管线里逆时针旋转 90°，与 MIPI 屏幕方向一致。

## 本机预览

```bash
runuser -u topeet -- env DISPLAY=:0 XAUTHORITY=/home/topeet/.Xauthority \
  gst-launch-1.0 v4l2src device=/dev/video0 ! \
  video/x-raw,format=NV12,width=1280,height=800,framerate=30/1 ! \
  videoconvert ! videoflip method=counterclockwise ! \
  videoconvert ! xvimagesink sync=false
```

半屏窗口：

```bash
wmctrl -r "gst-launch-1.0" -b remove,fullscreen
wmctrl -r "gst-launch-1.0" -e 0,0,0,800,640
```

## 待办

- 相机标定（camera_calibration）生成 camera_info；
- 接 `image_proc`/`image_transport`；
- 后续接 YOLO/AprilTag 或视觉 SLAM；
- 若要在 RViz 显示，需配置 static TF / camera frame。

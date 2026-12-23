# my_camera

OV5695 MIPI 相机的 ROS2 接入。

## 依赖

```text
ros-humble-gscam
```

## 运行

```bash
ros2 launch my_camera camera.launch.py
```

## 话题

```text
/camera/image_raw      sensor_msgs/Image
/camera/camera_info    sensor_msgs/CameraInfo
```

## 说明

- 使用 GStreamer `v4l2src`，因为 RK3568 的 rkisp 是 multiplanar V4L2，`v4l2_camera` 不支持；
- 图像逆时针旋转 90°，与 MIPI 屏幕方向一致；
- 当前没有标定文件，`camera_info` 只有默认内参；后续用 camera_calibration 生成。

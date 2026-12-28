#!/usr/bin/env python3
# ============================================================
# sensor_sim.py — 100Hz 仿真力传感器（R3 + R4-A 故障注入）
# 发布 /force_raw，消息类型 my_force_msgs/msg/ForceSample。
# 边界：只产生并发布原始采样，不滤波、不标定。
# 运行：ros2 run my_first_pkg sensor_sim.py
#
# R4-A 故障注入参数（默认 0 关闭）：
#   drop_every_n     每 N 帧丢一帧，data_no 留缺口
#   duplicate_every_n 每 N 帧同一帧再发一次，data_no 重复
#   nan_every_n      每 N 帧把 fx 设为 NaN，制造非有限值
#   stamp_delay_s    把 header.stamp 往前拨秒数，制造过期时间戳
# ============================================================

import math

import rclpy
from my_force_msgs.msg import ForceSample
from rclpy.duration import Duration
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data


def compute_force_z(t, base, amplitude, frequency_hz):
    """fz = base + amplitude * sin(2π f t)；纯函数，便于单元测试。"""
    return base + amplitude * math.sin(2.0 * math.pi * frequency_hz * t)


class SensorSim(Node):
    def __init__(self):
        # 节点名 sensor_sim；ros2 node list 能看到
        super().__init__("sensor_sim")

        # 参数：现在给默认值；R5 再由 YAML/launch 从外部传入
        self.declare_parameter("rate_hz", 100.0)
        self.declare_parameter("frame_id", "force_sensor")
        self.declare_parameter("force_z_base", 10.0)
        self.declare_parameter("force_z_amplitude", 0.5)
        self.declare_parameter("force_z_frequency_hz", 0.5)

        # R4-A 故障注入参数：默认 0 表示关闭
        self.declare_parameter("drop_every_n", 0)
        self.declare_parameter("duplicate_every_n", 0)
        self.declare_parameter("nan_every_n", 0)
        self.declare_parameter("stamp_delay_s", 0.0)

        rate_hz = float(self.get_parameter("rate_hz").value)
        if rate_hz <= 0.0:
            self.get_logger().error("rate_hz must be > 0; using 100.0")
            rate_hz = 100.0

        self.rate_hz_ = rate_hz
        self.frame_id_ = str(self.get_parameter("frame_id").value)
        self.force_z_base_ = float(self.get_parameter("force_z_base").value)
        self.force_z_amplitude_ = float(self.get_parameter("force_z_amplitude").value)
        self.force_z_frequency_hz_ = float(self.get_parameter("force_z_frequency_hz").value)
        self.drop_every_n_ = int(self.get_parameter("drop_every_n").value)
        self.duplicate_every_n_ = int(self.get_parameter("duplicate_every_n").value)
        self.nan_every_n_ = int(self.get_parameter("nan_every_n").value)
        self.stamp_delay_s_ = float(self.get_parameter("stamp_delay_s").value)

        # SensorDataQoS = BEST_EFFORT + VOLATILE + KEEP_LAST 5：
        # 高频传感器数据宁可丢旧帧，不重传；echo 时要用 sensor_data QoS。
        self.publisher_ = self.create_publisher(
            ForceSample, "/force_raw", qos_profile_sensor_data
        )

        # 周期 = 1/rate_hz 秒；100Hz → 10ms
        self.timer_ = self.create_timer(1.0 / self.rate_hz_, self.timer_callback)
        self.count_ = 0

    def timer_callback(self):
        msg = ForceSample()

        # 采样时间戳 + 可选延迟；健康监控会检查 stamp 是否新鲜
        stamp = self.get_clock().now()
        if self.stamp_delay_s_ > 0.0:
            stamp = stamp - Duration(seconds=self.stamp_delay_s_)
        msg.header.stamp = stamp.to_msg()
        msg.header.frame_id = self.frame_id_
        msg.data_no = self.count_ & 0xFFFFFFFF

        # 用帧计数算相位：t = count / rate；fz 是 0.5Hz 正弦，约 2 秒一个周期
        t = self.count_ / self.rate_hz_
        msg.fx = 0.0
        msg.fy = 0.0
        msg.fz = compute_force_z(
            t,
            self.force_z_base_,
            self.force_z_amplitude_,
            self.force_z_frequency_hz_,
        )
        msg.mx = 0.0
        msg.my = 0.0
        msg.mz = 0.0

        self.count_ += 1

        # 丢帧：这一帧不发布，data_no 会留缺口
        if self.drop_every_n_ > 0 and self.count_ % self.drop_every_n_ == 0:
            self.get_logger().warning("inject drop at data_no=%d" % msg.data_no)
            return

        # NaN：把 fx 变成 NaN，但 msg.data_no 仍然照常递增
        if self.nan_every_n_ > 0 and self.count_ % self.nan_every_n_ == 0:
            msg.fx = float("nan")
            self.get_logger().warning("inject NaN at data_no=%d" % msg.data_no)

        self.publisher_.publish(msg)

        # 重复：同一帧（同 data_no）再发一次
        if self.duplicate_every_n_ > 0 and self.count_ % self.duplicate_every_n_ == 0:
            self.get_logger().warning("inject duplicate at data_no=%d" % msg.data_no)
            self.publisher_.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = SensorSim()
    try:
        rclpy.spin(node)          # 等待 timer 回调；Ctrl+C 退出
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()

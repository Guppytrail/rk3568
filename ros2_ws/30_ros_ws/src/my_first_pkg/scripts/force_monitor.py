#!/usr/bin/env python3
# ============================================================
# force_monitor.py — 传感器数据健康监控（R4-B）
# 订阅 /force_raw，检查帧号连续性、NaN、时间戳新鲜度、接收超时，
# 周期性发布 /force_health（std_msgs/String）。
# 边界：只监控和报告，不修正/不控制硬件。
# ============================================================

import math
import time

import rclpy
from my_force_msgs.msg import ForceSample
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from std_msgs.msg import String


class ForceMonitor(Node):
    def __init__(self):
        super().__init__("force_monitor")

        # 参数：先给默认值；R5 再由 YAML/launch 从外部传入
        self.declare_parameter("stale_timeout_s", 0.5)
        self.declare_parameter("stamp_timeout_s", 0.2)
        self.declare_parameter("stamp_future_tolerance_s", 0.1)
        self.declare_parameter("expected_rate_hz", 100.0)

        self.stale_timeout_s_ = float(self.get_parameter("stale_timeout_s").value)
        self.stamp_timeout_s_ = float(self.get_parameter("stamp_timeout_s").value)
        self.stamp_future_tolerance_s_ = float(
            self.get_parameter("stamp_future_tolerance_s").value
        )
        self.expected_rate_hz_ = float(self.get_parameter("expected_rate_hz").value)

        # /force_raw 是高频传感器流：订阅端必须也用 sensor_data QoS（BEST_EFFORT）
        self.create_subscription(
            ForceSample, "/force_raw", self.on_sample, qos_profile_sensor_data
        )
        # /force_health 是低频状态字符串：默认 RELIABLE、depth 10
        self.health_pub_ = self.create_publisher(String, "/force_health", 10)
        self.create_timer(0.2, self.publish_health)

        self.last_data_no_ = None
        self.last_receipt_s_ = None
        self.received_ = 0
        self.missing_ = 0
        self.duplicates_ = 0
        self.invalid_ = 0
        self.stamp_bad_ = 0
        self.stamp_stale_now_ = False
        self.last_stamp_age_s_ = 0.0

    def on_sample(self, msg):
        self.received_ += 1
        self.last_receipt_s_ = time.monotonic()

        data_no = int(msg.data_no) & 0xFFFFFFFF
        if self.last_data_no_ is not None:
            if data_no == self.last_data_no_:
                self.duplicates_ += 1
                self.get_logger().warning("duplicate data_no=%d" % data_no)
            else:
                expected = (self.last_data_no_ + 1) & 0xFFFFFFFF
                gap = (data_no - expected) & 0xFFFFFFFF
                if 0 < gap < 0x80000000:
                    self.missing_ += gap
                    self.get_logger().warning(
                        "gap data_no=%d expected=%d missing=%d" % (data_no, expected, gap)
                    )
        self.last_data_no_ = data_no

        values = [msg.fx, msg.fy, msg.fz, msg.mx, msg.my, msg.mz]
        if not all(math.isfinite(value) for value in values):
            self.invalid_ += 1
            self.get_logger().error("non-finite sample data_no=%d" % data_no)

        now_ns = self.get_clock().now().nanoseconds
        stamp_ns = int(msg.header.stamp.sec) * 1_000_000_000 + int(msg.header.stamp.nanosec)
        age_s = (now_ns - stamp_ns) / 1_000_000_000.0
        self.last_stamp_age_s_ = age_s
        self.stamp_stale_now_ = (
            age_s > self.stamp_timeout_s_
            or age_s < -self.stamp_future_tolerance_s_
        )
        if self.stamp_stale_now_:
            self.stamp_bad_ += 1
            self.get_logger().error(
                "bad timestamp data_no=%d age=%.3fs" % (data_no, age_s)
            )

    def publish_health(self):
        now = time.monotonic()
        receipt_stale = (
            self.last_receipt_s_ is not None
            and (now - self.last_receipt_s_) > self.stale_timeout_s_
        )
        healthy = (
            self.received_ > 0
            and not receipt_stale
            and not self.stamp_stale_now_
            and self.stamp_bad_ == 0
            and self.missing_ == 0
            and self.duplicates_ == 0
            and self.invalid_ == 0
        )
        status = (
            "healthy=%s received=%d missing=%d duplicates=%d invalid=%d "
            "stamp_bad=%d stamp_age_ms=%.1f receipt_stale=%s"
            % (
                healthy,
                self.received_,
                self.missing_,
                self.duplicates_,
                self.invalid_,
                self.stamp_bad_,
                self.last_stamp_age_s_ * 1000.0,
                receipt_stale,
            )
        )
        self.health_pub_.publish(String(data=status))
        if not healthy:
            self.get_logger().warning(status)


def main(args=None):
    rclpy.init(args=args)
    node = ForceMonitor()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()

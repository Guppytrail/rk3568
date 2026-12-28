#!/usr/bin/env python3
# ============================================================
# force_consumer.py — 健康门控后的数据消费节点（R4-C）
# 订阅 /force_raw 和 /force_health；只有 health 为 healthy=True 且新鲜时，
# 才把 fz 发布到 /force_used（std_msgs/Float64）。
# 边界：不修正数据；不健康/health 过期时拒绝消费并计数。
# ============================================================

import time

import rclpy
from my_force_msgs.msg import ForceSample
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from std_msgs.msg import Float64, String


class ForceConsumer(Node):
    def __init__(self):
        super().__init__("force_consumer")

        # health 消息最多允许 1 秒没有更新；过期则拒绝 /force_raw
        self.declare_parameter("health_timeout_s", 1.0)
        self.health_timeout_s_ = float(self.get_parameter("health_timeout_s").value)

        # /force_raw 是高频传感器流，必须用 sensor_data QoS 匹配
        self.create_subscription(
            ForceSample, "/force_raw", self.on_raw, qos_profile_sensor_data
        )
        # /force_health 是低频状态字符串，使用默认 RELIABLE QoS
        self.create_subscription(String, "/force_health", self.on_health, 10)
        self.used_pub_ = self.create_publisher(Float64, "/force_used", 10)

        self.healthy_ = False
        self.last_health_s_ = None
        self.accepted_ = 0
        self.rejected_ = 0

    def on_health(self, msg):
        self.last_health_s_ = time.monotonic()
        # monitor 目前的字符串格式里有 "healthy=True" 或 "healthy=False"
        self.healthy_ = "healthy=True" in msg.data

    def on_raw(self, msg):
        now = time.monotonic()
        health_fresh = (
            self.last_health_s_ is not None
            and (now - self.last_health_s_) <= self.health_timeout_s_
        )
        if self.healthy_ and health_fresh:
            self.used_pub_.publish(Float64(data=msg.fz))
            self.accepted_ += 1
            if self.accepted_ % 100 == 0:
                self.get_logger().info("accepted=%d fz=%.3f" % (self.accepted_, msg.fz))
        else:
            self.rejected_ += 1
            if self.rejected_ % 100 == 1:
                self.get_logger().warning(
                    "reject raw data: healthy=%s health_fresh=%s rejected=%d"
                    % (self.healthy_, health_fresh, self.rejected_),
                )


def main(args=None):
    rclpy.init(args=args)
    node = ForceConsumer()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()

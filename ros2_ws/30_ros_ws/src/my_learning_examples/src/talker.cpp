// ============================================================
// talker.cpp — 最小 ROS2 发布者（R2 手写）
// 每秒向话题 /my_chatter 发布一条 std_msgs/String。
//
// 角色分工：
//   Node      = 参与者（名字 my_talker）
//   Publisher = 往 my_chatter 发 String，队列深度 10
//   Timer     = 每 1 秒触发一次回调
//   Executor  = rclcpp::spin() 调用回调；不是 while(1) 忙等
// ============================================================

#include <chrono>   // 1s 字面量、时间类型
#include <memory>   // std::make_shared / SharedPtr
#include <string>   // std::string / std::to_string

#include "rclcpp/rclcpp.hpp"        // ROS2 C++ 客户端库：Node/Publisher/spin
#include "std_msgs/msg/string.hpp"  // 标准 String 消息

using namespace std::chrono_literals;  // 允许写 1s 而不是 std::chrono::seconds(1)

// 自己写一个 Node 子类：构造时建 Publisher 和 Timer。
class Talker : public rclcpp::Node
{
public:
  // Node("my_talker") 是节点名；ros2 node list 里会看到它。
  Talker() : Node("my_talker")
  {
    // create_publisher<消息类型>(话题名, QoS 队列深度 10)
    // 话题名必须和 listener 的订阅一致：my_chatter。
    publisher_ = create_publisher<std_msgs::msg::String>("my_chatter", 10);

    // create_wall_timer：由 executor 每 1 秒调用一次 lambda；
    // 这不是硬实时定时器，只是普通 ROS2 回调。
    timer_ = create_wall_timer(1s, [this]() {
      auto msg = std_msgs::msg::String();
      msg.data = "hello from my_first_pkg: " + std::to_string(count_++);
      // RCLCPP_INFO：节点日志；时间戳由 rclcpp 自动带。
      RCLCPP_INFO(get_logger(), "Publishing: '%s'", msg.data.c_str());
      // publish 把消息交给 DDS；是否送达由 DDS 发现/QoS 决定。
      publisher_->publish(msg);
    });
  }

private:
  // SharedPtr 成员：让 Publisher 在整个节点生命周期里保持有效；
  // 如果只放在构造函数里不保存，对象很快就销毁，发布就没了。
  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr publisher_;
  // Timer 的 SharedPtr 同样必须保存，否则定时器也会被释放。
  rclcpp::TimerBase::SharedPtr timer_;
  // 计数器：模拟一次比一次新的数据；以后真实传感器会换成时间戳/序号。
  size_t count_ = 0;
};

int main(int argc, char * argv[])
{
  // init：处理 --ros-args 参数、初始化 ROS2/中间件。
  rclcpp::init(argc, argv);
  // spin：让 executor 处理本节点的 timer 回调，直到 Ctrl+C；此调用会阻塞。
  rclcpp::spin(std::make_shared<Talker>());
  // shutdown：退出前清理 DDS/ROS2 资源。
  rclcpp::shutdown();
  return 0;
}

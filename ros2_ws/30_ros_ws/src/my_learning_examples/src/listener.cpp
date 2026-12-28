// ============================================================
// listener.cpp — 最小 ROS2 订阅者（R2 手写）
// 订阅 my_chatter（std_msgs/String），收到消息就打印 I heard。
//
// 与 talker 的对应关系：
//   话题名 my_chatter 相同；消息类型 std_msgs/msg/String 相同；QoS depth 10 相同。
//   名字不同：节点叫 my_listener，发布者叫 my_talker。
// ============================================================

#include <memory>

#include "rclcpp/rclcpp.hpp"        // ROS2 C++ 客户端库
#include "std_msgs/msg/string.hpp"  // 与发布者相同的消息类型

class Listener : public rclcpp::Node
{
public:
  Listener() : Node("my_listener")
  {
    // create_subscription<消息类型>(话题名, QoS 深度 10, 回调 lambda)
    // 只有话题名 + 消息类型 + QoS 都匹配时，才能和 talker 接上。
    // msg 是 SharedPtr：回调期间有效；不要保存到回调外去长期用。
    subscription_ = create_subscription<std_msgs::msg::String>(
      "my_chatter", 10,
      [this](const std_msgs::msg::String::SharedPtr msg) {
        RCLCPP_INFO(get_logger(), "I heard: '%s'", msg->data.c_str());
      });
  }

private:
  // 和 Publisher 同理：订阅对象必须作为成员保存，否则构造完就释放了。
  rclcpp::Subscription<std_msgs::msg::String>::SharedPtr subscription_;
};

int main(int argc, char * argv[])
{
  rclcpp::init(argc, argv);
  // spin：没有消息时在等待，不占 CPU；有消息时调用上面的 lambda。
  rclcpp::spin(std::make_shared<Listener>());
  rclcpp::shutdown();
  return 0;
}

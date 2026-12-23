# Lifecycle 节点

脚本：`my_first_pkg/scripts/lifecycle_demo.py`。

状态机：

    unconfigured -> configure -> inactive -> activate -> active
    active -> deactivate -> inactive -> cleanup -> unconfigured

验证：

    ros2 service list --no-daemon | grep lifecycle_demo
    ros2 lifecycle set /lifecycle_demo configure

已确认：服务齐全；configure 返回 Transitioning successful；CLI get/activate 受 daemon 发现缓存影响，以服务/日志为准。

`create_lifecycle_publisher` 只在 active 真正发布。

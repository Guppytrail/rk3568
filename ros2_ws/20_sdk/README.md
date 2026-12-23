# 20_sdk

外部依赖/厂商 SDK。

当前：SOEM v1.4.0，EtherCAT 主站库。

板端位置：

    /root/SOEM
    /root/SOEM/build/libsoem.a
    /root/SOEM/build/test/linux/slaveinfo/slaveinfo

使用 v1.4.0 的原因：

- SOEM master 需要 CMake 3.28；
- Ubuntu 22.04 自带 CMake 3.22；
- v1.4.0 的 CMake 最低要求 2.8.4。

约束：外部源码不复制进 30_ros_ws/src，升级时更新本文件。

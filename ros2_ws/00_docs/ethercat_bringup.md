# EtherCAT bring-up 记录

## 拓扑

    RK3568 J13 / eth1  <--网线-->  STM32F407 LAN9252 EtherCAT-IN
    RK3568 J14 / eth0      空闲
    wlan0                   SSH 管理

实测：J13 = eth1，J14 = eth0；两个口都可用于 EtherCAT，当前固定 eth1。

## 从站

    Name: HBI_IO_LAN9252
    Output: 2 bytes
    Input: 6 bytes
    PDI: HBI

固件：03_HBI_IO。SPI 固件配 HBI EEPROM 会卡在 INIT。

## SOEM

    版本：v1.4.0
    路径：/root/SOEM
    构建：/root/SOEM/build
    slaveinfo：/root/SOEM/build/test/linux/slaveinfo/slaveinfo
    simple_test：/root/SOEM/build/test/linux/simple_test/simple_test

## 最小 PDO 测试

源码：50_scripts/soem_pdo_test.c

运行：/root/soem_pdo_test eth1

已验证：WKC 3，周期 5 ms，输出 0x5555/0xAAAA 交替，输入 6 字节随拨码变化。

## 关键坑

- GitHub clone 失败，使用 Gitee 镜像；
- SOEM master 要求 CMake 3.28，改用 v1.4.0；
- OP 下必须 5 ms 级持续发送过程数据，否则看门狗导致 WKC 下降；
- 物理网口以 link 实测为准，不要按 PHY0/PHY1 猜 eth0/eth1。

## ROS2 桥接

包：my_ethercat_io_msgs + my_ethercat_io。

/ethercat_io/state 发布 6 字节输入、WKC、healthy；
/ethercat_io/command 接收 16 位输出。

实测：healthy=true，wkc=3，命令 0xAAAA 反映到 outputs。

## 健康监控

/ethercat_io/health（std_msgs/String）：OK / STALE / UNHEALTHY / WKC_BAD(n)。

启动：ros2 launch my_ethercat_io ethercat_io_health.launch.py

实测：UNKNOWN -> STALE -> OK。

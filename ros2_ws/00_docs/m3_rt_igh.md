# 实时性基线（M3 阶段）

## 内核

    Linux 6.1.118 #1 SMP PREEMPT_VOLUNTARY, HZ=250
    4x Cortex-A55

## 1ms 周期实测

    idle: max_late=167.6us avg=39.7us >100us=112/10000
    load: max_late=620.3us avg=39.2us >100us=419/10000

## IgH 1.5.2

用户态 configure/make 通过；内核模块失败：

    init_timer
    vm_fault.virtual_address
    dev_addr const

没有 /dev/EtherCAT0；需要 RT 内核与匹配的 IgH/BSP。

## 结论

当前只能做用户态 SOEM 学习，不能宣称达到生产级 IgH + 1kHz 能力。

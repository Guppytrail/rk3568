# ForceSample.msg —— 六维力/力矩原始采样（接口契约）
# 话题：/force_raw
# QoS：qos_profile_sensor_data（BEST_EFFORT / VOLATILE / KEEP_LAST 5）
# 单位：力 N，力矩 N·m；坐标系由 header.frame_id 指定
# 边界：只传原始采样，不做滤波/标定。

std_msgs/Header header   # header.stamp=采样时间；header.frame_id=坐标系
uint32 data_no           # 帧号：每帧 +1，监控用它检测丢帧与重复
float64 fx
float64 fy
float64 fz
float64 mx
float64 my
float64 mz

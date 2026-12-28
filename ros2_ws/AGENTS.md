# ros2_ws 约定

- 唯一 colcon 工作空间：`30_ros_ws/`；外部依赖记录在 `20_sdk/`；
- 源码只放 `30_ros_ws/src/`；
- `build/`、`install/`、`log/`、`90_data/` 不进版本管理；
- 包内参数放包 `config/`，主机级环境放 `40_config/`；
- 不在 launch 中写死工作空间绝对路径；
- 新增模块必须同时更新 `00_docs/architecture.md` 和包 README；
- 不放入内部资料、账号、IP、凭据；
- 验证顺序：单测 → 构建 → launch → 数据链。

- 50_scripts 按用途分类：build_ws.sh 在根，bringup/、healthcheck/、test/；教学示例放独立包，不混主链。

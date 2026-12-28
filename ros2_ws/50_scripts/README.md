# 50_scripts

按用途分类的工程运维/开发脚本。命名与分类参考 brain 工程：
启动放 `bringup/`、健康检查放 `healthcheck/`、测试放 `test/`；构建入口 `build_ws.sh` 留在本目录根。

```text
50_scripts/
├── build_ws.sh                     # colcon 构建（无参数全量，可跟包名）
├── bringup/
│   └── start_sensor_health.sh      # 启动 sensor_health.launch.py（R6 systemd 会调用）
├── healthcheck/
│   └── healthcheck.sh              # 读 /force_health，healthy=True → exit 0
└── test/
    └── run_tests.sh                # colcon test + test-result
```

## 常用入口

```bash
50_scripts/build_ws.sh
50_scripts/test/run_tests.sh
50_scripts/bringup/start_sensor_health.sh
50_scripts/healthcheck/healthcheck.sh
```

## 约定

- 新脚本按用途进子目录，不直接堆在 `50_scripts/` 根；
- 入口脚本自己定位 `ros2_ws` 根并 source `40_config/setup_env.sh`，不依赖调用者 cwd；
- 启动脚本 `exec ros2 launch`，让 Ctrl-C/停止信号传给 launch；
- 后续需要诊断工具时再开 `diagnose/`，不要和启动/健康检查混放。

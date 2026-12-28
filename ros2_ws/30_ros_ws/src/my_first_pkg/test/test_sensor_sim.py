import importlib.util
import math
from pathlib import Path


def load_sensor_sim():
    path = Path(__file__).resolve().parents[1] / "scripts" / "sensor_sim.py"
    spec = importlib.util.spec_from_file_location("sensor_sim", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_force_z_center():
    module = load_sensor_sim()
    assert math.isclose(module.compute_force_z(0.0, 10.0, 0.5, 0.5), 10.0)


def test_force_z_peak():
    module = load_sensor_sim()
    # 0.5 Hz 正弦的峰值在 t = 1/(4*f) = 0.5s
    t = 1.0 / (4.0 * 0.5)
    assert math.isclose(module.compute_force_z(t, 10.0, 0.5, 0.5), 10.5)

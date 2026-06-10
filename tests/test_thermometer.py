"""
温度记录器测试
"""
import pytest
import os
import tempfile
import shutil
from emotion_temp.thermometer import Thermometer


@pytest.fixture
def temp_dir():
    """创建临时目录"""
    d = tempfile.mkdtemp()
    yield d
    shutil.rmtree(d, ignore_errors=True)


@pytest.fixture
def thermometer(temp_dir):
    return Thermometer(data_dir=temp_dir)


class TestThermometer:
    """测试温度记录器"""
    
    def test_record_temperature(self, thermometer):
        """测试记录温度"""
        record = thermometer.record(7.5, source="测试")
        assert record["temperature"] == 7.5
        assert record["source"] == "测试"
    
    def test_temperature_range_clamp(self, thermometer):
        """测试温度限制在1-10"""
        thermometer.record(0.5)
        assert thermometer.get_current()["temperature"] == 1.0
        
        thermometer.record(15.0)
        assert thermometer.get_current()["temperature"] == 10.0
    
    def test_get_current(self, thermometer):
        """测试获取当前温度"""
        assert thermometer.get_current() is None
        thermometer.record(6.0)
        assert thermometer.get_current()["temperature"] == 6.0
    
    def test_trend_rising(self, thermometer):
        """测试上升趋势"""
        thermometer.record(3.0)
        thermometer.record(5.0)
        thermometer.record(7.0)
        assert thermometer.get_trend() == "上升"
    
    def test_trend_falling(self, thermometer):
        """测试下降趋势"""
        thermometer.record(7.0)
        thermometer.record(5.0)
        thermometer.record(3.0)
        assert thermometer.get_trend() == "下降"
    
    def test_trend_stable(self, thermometer):
        """测试平稳趋势"""
        thermometer.record(5.0)
        thermometer.record(5.2)
        thermometer.record(5.1)
        assert thermometer.get_trend() == "平稳"
    
    def test_moving_average(self, thermometer):
        """测试移动平均"""
        thermometer.record(4.0)
        thermometer.record(6.0)
        thermometer.record(8.0)
        avg = thermometer.get_moving_average(3)
        assert avg == 6.0
    
    def test_anomaly_sudden_drop(self, thermometer):
        """测试温度骤降检测"""
        thermometer.record(8.0)
        thermometer.record(4.0)  # 下降4度
        anomalies = thermometer.detect_anomalies()
        assert any(a["type"] == "温度骤降" for a in anomalies)
    
    def test_anomaly_sustained_low(self, thermometer):
        """测试持续低迷检测"""
        thermometer.record(3.0)
        thermometer.record(3.5)
        thermometer.record(2.0)  # 连续3次<4
        anomalies = thermometer.detect_anomalies()
        assert any(a["type"] == "持续低迷" for a in anomalies)
    
    def test_anomaly_extreme_low(self, thermometer):
        """测试温度极低检测"""
        thermometer.record(5.0)
        thermometer.record(1.5)  # 极低
        anomalies = thermometer.detect_anomalies()
        assert any(a["type"] == "温度极低" for a in anomalies)
    
    def test_history_persistence(self, temp_dir):
        """测试历史数据持久化"""
        t1 = Thermometer(data_dir=temp_dir)
        t1.record(7.0)
        t1.record(8.0)
        
        # 重新加载
        t2 = Thermometer(data_dir=temp_dir)
        assert len(t2.get_history()) == 2
        assert t2.get_current()["temperature"] == 8.0
    
    def test_clear_history(self, thermometer):
        """测试清空历史"""
        thermometer.record(5.0)
        thermometer.record(6.0)
        thermometer.clear_history()
        assert len(thermometer.get_history()) == 0

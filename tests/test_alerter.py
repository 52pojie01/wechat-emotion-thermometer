"""
预警系统测试
"""
import pytest
from emotion_temp.alerter import Alerter, AlertLevel


@pytest.fixture
def alerter():
    return Alerter()


class TestAlerter:
    """测试预警系统"""
    
    def test_sudden_drop_alert(self, alerter):
        """测试温度骤降预警"""
        anomalies = [{"type": "温度骤降", "drop": 4.0}]
        alerts = alerter.check(
            current_temp=4.0,
            history=[{"temperature": 8.0}, {"temperature": 4.0}],
            anomalies=anomalies,
        )
        assert len(alerts) > 0
        assert any(a["type"] == "温度骤降" for a in alerts)
    
    def test_sustained_low_alert(self, alerter):
        """测试持续低迷预警"""
        anomalies = [{"type": "持续低迷", "temps": [3.0, 3.5, 2.0]}]
        alerts = alerter.check(
            current_temp=2.0,
            history=[{"temperature": 3.0}, {"temperature": 3.5}, {"temperature": 2.0}],
            anomalies=anomalies,
        )
        assert any(a["type"] == "持续低迷" for a in alerts)
    
    def test_extreme_low_alert(self, alerter):
        """测试温度极低预警"""
        anomalies = [{"type": "温度极低", "temperature": 1.5}]
        alerts = alerter.check(
            current_temp=1.5,
            anomalies=anomalies,
        )
        assert any(a["type"] == "温度极低" for a in alerts)
    
    def test_recovery_alert(self, alerter):
        """测试温度回暖预警"""
        alerts = alerter.check(
            current_temp=6.0,
            history=[{"temperature": 3.0}, {"temperature": 6.0}],
        )
        assert any(a["type"] == "温度回暖" for a in alerts)
    
    def test_long_high_alert(self, alerter):
        """测试长期高温预警"""
        alerts = alerter.check(
            current_temp=8.0,
            history=[
                {"temperature": 8.0},
                {"temperature": 8.5},
                {"temperature": 9.0},
            ],
        )
        assert any(a["type"] == "长期高温" for a in alerts)
    
    def test_no_alert_normal(self, alerter):
        """测试正常情况无预警"""
        alerts = alerter.check(
            current_temp=6.0,
            trend="平稳",
            history=[{"temperature": 6.0}],
        )
        # 正常情况不应有紧急预警
        critical = [a for a in alerts if a["level"] == AlertLevel.CRITICAL]
        assert len(critical) == 0
    
    def test_alert_format(self, alerter):
        """测试预警消息格式"""
        anomalies = [{"type": "温度骤降"}]
        alerts = alerter.check(
            current_temp=4.0,
            history=[{"temperature": 8.0}, {"temperature": 4.0}],
            anomalies=anomalies,
        )
        for alert in alerts:
            assert "level" in alert
            assert "type" in alert
            assert "message" in alert
            assert "action" in alert
            assert "example_phrases" in alert
    
    def test_format_alerts_text(self, alerter):
        """测试格式化预警文本"""
        anomalies = [{"type": "温度极低"}]
        alerts = alerter.check(
            current_temp=1.5,
            anomalies=anomalies,
        )
        text = alerter.format_alerts(alerts)
        assert "🚨" in text or "⚠️" in text or "💡" in text
    
    def test_format_no_alerts(self, alerter):
        """测试无预警时的格式化"""
        text = alerter.format_alerts([])
        assert "✅" in text
    
    def test_trend_falling_alert(self, alerter):
        """测试趋势下降预警"""
        alerts = alerter.check(
            current_temp=3.5,
            trend="下降",
            history=[{"temperature": 5.0}, {"temperature": 3.5}],
        )
        assert any(a["type"] == "趋势下降" for a in alerts)

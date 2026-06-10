"""
报告生成器测试
"""
import pytest
import os
import tempfile
from emotion_temp.reporter import Reporter


@pytest.fixture
def reporter():
    return Reporter()


@pytest.fixture
def sample_data():
    return {
        "current_temp": 6.5,
        "trend": "上升",
        "history": [
            {"temperature": 4.0, "timestamp": "2024-01-01 10:00:00"},
            {"temperature": 5.0, "timestamp": "2024-01-01 10:05:00"},
            {"temperature": 6.5, "timestamp": "2024-01-01 10:10:00"},
        ],
        "alerts": [
            {
                "level": "positive",
                "type": "温度回暖",
                "message": "😊 气氛在好转！",
                "action": "保持当前状态",
                "example_phrases": ["继续保持~"],
            }
        ],
    }


class TestReporter:
    """测试报告生成器"""
    
    def test_text_report(self, reporter, sample_data):
        """测试文字版报告"""
        text = reporter.generate_text_report(**sample_data)
        assert "情绪温度" in text
        assert "6.5" in text
        assert "上升" in text
        assert "趋势报告" in text
    
    def test_html_report(self, reporter, sample_data):
        """测试HTML报告"""
        html = reporter.generate_html_report(**sample_data)
        assert "<!DOCTYPE html>" in html
        assert "6.5" in html
        assert "上升" in html
        assert "<svg" in html
    
    def test_html_report_file_output(self, reporter, sample_data):
        """测试HTML报告文件输出"""
        with tempfile.NamedTemporaryFile(suffix=".html", delete=False, mode='w') as f:
            output_path = f.name
        
        try:
            reporter.generate_html_report(output_path=output_path, **sample_data)
            assert os.path.exists(output_path)
            with open(output_path, 'r', encoding='utf-8') as f:
                content = f.read()
            assert "情绪温度" in content
        finally:
            os.unlink(output_path)
    
    def test_text_report_no_alerts(self, reporter):
        """测试无预警时的文字报告"""
        text = reporter.generate_text_report(
            current_temp=7.0,
            trend="平稳",
            history=[{"temperature": 7.0, "timestamp": "2024-01-01"}],
            alerts=[],
        )
        assert "7" in text
        assert "平稳" in text
    
    def test_html_contains_svg(self, reporter, sample_data):
        """测试HTML包含SVG图表"""
        html = reporter.generate_html_report(**sample_data)
        assert "<svg" in html
        assert "M " in html or "L " in html  # SVG路径
    
    def test_report_advice(self, reporter):
        """测试报告包含建议"""
        text = reporter.generate_text_report(
            current_temp=3.0,
            trend="下降",
            history=[],
        )
        assert "建议" in text

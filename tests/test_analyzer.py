"""
情绪分析引擎测试
"""
import pytest
from emotion_temp.fetcher import Message
from emotion_temp.analyzer import EmotionAnalyzer


@pytest.fixture
def analyzer():
    return EmotionAnalyzer()


class TestEmotionAnalyzer:
    """测试情绪分析引擎"""
    
    def test_single_positive(self, analyzer):
        """测试明确正面的消息"""
        score = analyzer.analyze_single("太开心了！今天真棒！")
        assert score > 6, f"正面消息分数应该>6，实际={score}"
    
    def test_single_negative(self, analyzer):
        """测试明确负面的消息"""
        score = analyzer.analyze_single("生气了！讨厌！烦死了！")
        assert score < 4, f"负面消息分数应该<4，实际={score}"
    
    def test_single_neutral(self, analyzer):
        """测试中性消息"""
        score = analyzer.analyze_single("好的，我知道了")
        assert 3 <= score <= 7, f"中性消息分数应在3-7之间，实际={score}"
    
    def test_empty_message(self, analyzer):
        """测试空消息"""
        score = analyzer.analyze_single("")
        assert score == 5.0
    
    def test_emoji_positive(self, analyzer):
        """测试正面emoji消息"""
        score = analyzer.analyze_single("哈哈😂😂😂")
        assert score > 5
    
    def test_emoji_negative(self, analyzer):
        """测试负面emoji消息"""
        score = analyzer.analyze_single("😤😡💢")
        assert score < 5
    
    def test_score_range(self, analyzer):
        """测试分数范围必须在1-10"""
        # 极度正面
        score = analyzer.analyze_single("太开心了高兴快乐幸福棒棒棒👍❤️😊😂")
        assert 1 <= score <= 10, f"分数超范围: {score}"
        
        # 极度负面
        score = analyzer.analyze_single("生气愤怒讨厌烦死了😤😡💢恨恨恨")
        assert 1 <= score <= 10, f"分数超范围: {score}"
    
    def test_batch_analysis(self, analyzer):
        """测试批量分析"""
        messages = [
            Message("A", "今天天气真好"),
            Message("B", "是啊，心情不错"),
            Message("A", "出去走走吧"),
        ]
        result = analyzer.analyze_batch(messages)
        
        assert "overall" in result
        assert "scores" in result
        assert "trend" in result
        assert "turning_points" in result
        assert result["messages_count"] == 3
        assert 1 <= result["overall"] <= 10
    
    def test_batch_trend_detection(self, analyzer):
        """测试趋势检测"""
        # 情绪下降的消息序列
        messages = [
            Message("A", "今天真开心！太棒了！"),
            Message("B", "嗯，还不错"),
            Message("A", "你说什么？"),
            Message("B", "随便吧..."),
        ]
        result = analyzer.analyze_batch(messages)
        # 趋势应该是下降或平稳（取决于具体分数）
        assert result["trend"] in ["下降", "平稳"]
    
    def test_turning_points_detection(self, analyzer):
        """测试拐点检测"""
        messages = [
            Message("A", "开心高兴快乐"),
            Message("B", "嗯"),
            Message("A", "生气愤怒讨厌烦死了恨"),
            Message("B", "好的"),
        ]
        result = analyzer.analyze_batch(messages)
        # 应该能检测到拐点
        assert isinstance(result["turning_points"], list)
    
    def test_single_negative_extreme(self, analyzer):
        """测试极端负面消息"""
        score = analyzer.analyze_single("恨讨厌愤怒生气烦死了😤😡💢")
        assert score < 3, f"极端负面消息分数应<3，实际={score}"
    
    def test_single_positive_extreme(self, analyzer):
        """测试极端正面消息"""
        score = analyzer.analyze_single("太开心了高兴快乐幸福棒棒棒❤️😊😂🥰")
        assert score > 7, f"极端正面消息分数应>7，实际={score}"

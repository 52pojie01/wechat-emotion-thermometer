"""
情绪词库测试
"""
import pytest
from emotion_temp.sentiment_lexicon import (
    POSITIVE_WORDS, NEGATIVE_WORDS, EMOJI_SENTIMENT, PUNCTUATION_WEIGHTS
)


class TestSentimentLexicon:
    """测试情绪词库"""
    
    def test_positive_words_count(self):
        """正面词汇至少50个"""
        assert len(POSITIVE_WORDS) >= 50, f"正面词汇只有{len(POSITIVE_WORDS)}个，需要至少50个"
    
    def test_negative_words_count(self):
        """负面词汇至少50个"""
        assert len(NEGATIVE_WORDS) >= 50, f"负面词汇只有{len(NEGATIVE_WORDS)}个，需要至少50个"
    
    def test_emoji_sentiment_positive(self):
        """测试正面emoji"""
        assert EMOJI_SENTIMENT["😂"] > 0
        assert EMOJI_SENTIMENT["😊"] > 0
        assert EMOJI_SENTIMENT["❤️"] > 0
        assert EMOJI_SENTIMENT["👍"] > 0
    
    def test_emoji_sentiment_negative(self):
        """测试负面emoji"""
        assert EMOJI_SENTIMENT["😤"] < 0
        assert EMOJI_SENTIMENT["😡"] < 0
        assert EMOJI_SENTIMENT["😢"] < 0
        assert EMOJI_SENTIMENT["💔"] < 0
    
    def test_positive_words_content(self):
        """测试正面词汇包含常见词"""
        for word in ["开心", "高兴", "谢谢", "加油", "爱", "喜欢", "棒", "厉害"]:
            assert word in POSITIVE_WORDS, f"缺少正面词汇: {word}"
    
    def test_negative_words_content(self):
        """测试负面词汇包含常见词"""
        for word in ["生气", "难过", "失望", "担心", "讨厌", "烦", "累", "恨"]:
            assert word in NEGATIVE_WORDS, f"缺少负面词汇: {word}"
    
    def test_punctuation_weights(self):
        """测试标点符号权重"""
        assert PUNCTUATION_WEIGHTS["！"] > 0  # 感叹号正面
        assert PUNCTUATION_WEIGHTS["？"] < 0  # 问号略负面
        assert PUNCTUATION_WEIGHTS["..."] < 0  # 省略号略负面

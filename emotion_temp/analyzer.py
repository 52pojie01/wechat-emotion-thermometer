"""
情绪分析引擎
使用规则引擎+关键词库分析消息情绪
留好AI API接口用于后续升级
"""
import re
from typing import List, Dict, Optional, Tuple
from .fetcher import Message
from .sentiment_lexicon import (
    POSITIVE_WORDS, NEGATIVE_WORDS, EMOJI_SENTIMENT, PUNCTUATION_WEIGHTS
)


class EmotionAnalyzer:
    """情绪分析引擎"""
    
    def __init__(self, ai_api_key: str = None, ai_api_url: str = None):
        self.ai_api_key = ai_api_key
        self.ai_api_url = ai_api_url
    
    def analyze_single(self, content: str) -> float:
        """
        分析单条消息的情绪分值（1-10）
        1=极度负面，5=中性，10=极度正面
        """
        if not content or not content.strip():
            return 5.0
        
        score = 5.0  # 基准分
        
        # 1. 正面/负面词汇检测
        score += self._analyze_words(content)
        
        # 2. emoji情绪分析
        score += self._analyze_emoji(content)
        
        # 3. 标点符号分析
        score += self._analyze_punctuation(content)
        
        # 4. 消息长度分析（短消息可能更负面）
        score += self._analyze_length(content)
        
        # 限制在1-10范围内
        return max(1.0, min(10.0, round(score, 1)))
    
    def analyze_batch(self, messages: List[Message]) -> Dict:
        """
        分析一组消息的整体情绪趋势
        返回：整体分数、各消息分数、趋势方向、拐点
        """
        if not messages:
            return {
                "overall": 5.0,
                "scores": [],
                "trend": "平稳",
                "turning_points": [],
                "messages_count": 0,
            }
        
        scores = []
        for msg in messages:
            score = self.analyze_single(msg.content)
            scores.append({
                "sender": msg.sender,
                "content": msg.content,
                "score": score,
                "timestamp": msg.timestamp.strftime("%Y-%m-%d %H:%M:%S") if msg.timestamp else "",
            })
        
        # 计算整体分数（加权平均，最近的消息权重更高）
        weighted_sum = 0
        weight_total = 0
        for i, s in enumerate(scores):
            weight = 1 + i * 0.1  # 越新的消息权重越高
            weighted_sum += s["score"] * weight
            weight_total += weight
        overall = round(weighted_sum / weight_total, 1) if weight_total > 0 else 5.0
        
        # 检测趋势
        trend = self._detect_trend([s["score"] for s in scores])
        
        # 检测拐点
        turning_points = self._detect_turning_points(scores)
        
        # 分析回复速度变化（如果有时间戳）
        reply_speed_change = self._analyze_reply_speed(messages)
        
        return {
            "overall": overall,
            "scores": scores,
            "trend": trend,
            "turning_points": turning_points,
            "messages_count": len(messages),
            "reply_speed_change": reply_speed_change,
        }
    
    def _analyze_words(self, content: str) -> float:
        """分析正面/负面词汇，返回分数调整值"""
        score_adj = 0.0
        content_lower = content.lower()
        
        for word in POSITIVE_WORDS:
            if word in content_lower:
                score_adj += 0.5
        
        for word in NEGATIVE_WORDS:
            if word in content_lower:
                score_adj -= 0.5
        
        return score_adj
    
    def _analyze_emoji(self, content: str) -> float:
        """分析emoji情绪"""
        score_adj = 0.0
        for emoji, weight in EMOJI_SENTIMENT.items():
            if emoji in content:
                score_adj += weight
        return score_adj
    
    def _analyze_punctuation(self, content: str) -> float:
        """分析标点符号密度"""
        score_adj = 0.0
        for punct, weight in PUNCTUATION_WEIGHTS.items():
            count = content.count(punct)
            if count > 0:
                score_adj += weight * count
        return score_adj
    
    def _analyze_length(self, content: str) -> float:
        """分析消息长度（很短的消息可能情绪更强烈）"""
        length = len(content)
        if length <= 2:
            return -0.5  # 极短消息可能负面
        elif length <= 5:
            return -0.2
        return 0.0
    
    def _detect_trend(self, scores: List[float]) -> str:
        """检测情绪趋势方向"""
        if len(scores) < 2:
            return "平稳"
        
        # 计算前后半段平均值
        mid = len(scores) // 2
        first_half = sum(scores[:mid]) / len(scores[:mid]) if scores[:mid] else 5
        second_half = sum(scores[mid:]) / len(scores[mid:]) if scores[mid:] else 5
        
        diff = second_half - first_half
        if diff > 1.0:
            return "上升"
        elif diff < -1.0:
            return "下降"
        return "平稳"
    
    def _detect_turning_points(self, scores: List[Dict]) -> List[Dict]:
        """检测情绪拐点（突然下降或上升）"""
        turning_points = []
        if len(scores) < 3:
            return turning_points
        
        for i in range(1, len(scores) - 1):
            prev_score = scores[i - 1]["score"]
            curr_score = scores[i]["score"]
            next_score = scores[i + 1]["score"]
            
            # 检测下降拐点
            if curr_score < prev_score - 2 and curr_score <= next_score:
                turning_points.append({
                    "index": i,
                    "type": "下降",
                    "score": curr_score,
                    "sender": scores[i]["sender"],
                    "content": scores[i]["content"],
                })
            # 检测上升拐点
            elif curr_score > prev_score + 2 and curr_score >= next_score:
                turning_points.append({
                    "index": i,
                    "type": "上升",
                    "score": curr_score,
                    "sender": scores[i]["sender"],
                    "content": scores[i]["content"],
                })
        
        return turning_points
    
    def _analyze_reply_speed(self, messages: List[Message]) -> str:
        """分析回复速度变化"""
        if len(messages) < 3:
            return "数据不足"
        
        intervals = []
        for i in range(1, len(messages)):
            if messages[i].timestamp and messages[i-1].timestamp:
                diff = (messages[i].timestamp - messages[i-1].timestamp).total_seconds()
                intervals.append(diff)
        
        if len(intervals) < 2:
            return "数据不足"
        
        first_half_avg = sum(intervals[:len(intervals)//2]) / max(1, len(intervals)//2)
        second_half_avg = sum(intervals[len(intervals)//2:]) / max(1, len(intervals) - len(intervals)//2)
        
        if second_half_avg > first_half_avg * 1.5:
            return "变慢（可能不耐烦）"
        elif second_half_avg < first_half_avg * 0.7:
            return "变快（对话活跃）"
        return "稳定"
    
    # 留好AI API接口
    def analyze_with_ai(self, content: str) -> float:
        """
        使用AI API进行情绪分析（桩实现）
        后续可对接OpenAI/Claude等API
        """
        if self.ai_api_key and self.ai_api_url:
            # TODO: 调用AI API
            pass
        # 回退到规则引擎
        return self.analyze_single(content)

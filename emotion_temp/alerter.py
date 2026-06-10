"""
预警系统
根据温度和趋势生成友好提醒消息
"""
from typing import List, Dict, Optional


class AlertLevel:
    """预警级别"""
    INFO = "info"           # 信息
    WARNING = "warning"     # 警告
    CRITICAL = "critical"   # 紧急
    POSITIVE = "positive"   # 积极


class Alerter:
    """预警系统"""
    
    def check(
        self,
        current_temp: float,
        trend: str = "平稳",
        history: List[Dict] = None,
        anomalies: List[Dict] = None,
    ) -> List[Dict]:
        """
        检查并生成预警消息
        返回预警列表，每条包含：级别、类型、消息、建议动作、示例话术
        """
        alerts = []
        history = history or []
        anomalies = anomalies or []
        
        # 1. 处理异常
        for anomaly in anomalies:
            if anomaly["type"] == "温度骤降":
                alerts.append({
                    "level": AlertLevel.WARNING,
                    "type": "温度骤降",
                    "message": "⚠️ 气氛有点僵，要不要缓和一下？",
                    "action": "发送轻松话题或表达关心",
                    "example_phrases": [
                        "哈哈，对了你知道吗...",
                        "不说这个了，最近有什么好玩的事吗？",
                        "不好意思刚才语气有点重~",
                    ],
                })
            elif anomaly["type"] == "持续低迷":
                alerts.append({
                    "level": AlertLevel.WARNING,
                    "type": "持续低迷",
                    "message": "💡 建议发点轻松的内容，比如分享个有趣的视频",
                    "action": "分享有趣内容，转移话题",
                    "example_phrases": [
                        "给你看个好玩的视频~",
                        "最近发现一个超好吃的店，要不要一起试试？",
                        "周末有什么计划吗？",
                    ],
                })
            elif anomaly["type"] == "温度极低":
                alerts.append({
                    "level": AlertLevel.CRITICAL,
                    "type": "温度极低",
                    "message": "🚨 对方情绪很差，建议不要讨论敏感话题",
                    "action": "避免敏感话题，给予空间",
                    "example_phrases": [
                        "嗯嗯，我理解你的感受",
                        "你先忙，我们改天再聊~",
                        "有什么需要帮忙的随时说",
                    ],
                })
        
        # 2. 温度回暖（从低到高）
        if len(history) >= 2:
            prev_temp = history[-2].get("temperature", 5)
            if prev_temp < 4 and current_temp >= 5:
                alerts.append({
                    "level": AlertLevel.POSITIVE,
                    "type": "温度回暖",
                    "message": "😊 气氛在好转！",
                    "action": "保持当前状态，继续积极互动",
                    "example_phrases": [
                        "很高兴和你聊天~",
                        "哈哈确实挺有意思的",
                    ],
                })
        
        # 3. 长期高温
        if len(history) >= 3:
            recent_3 = [h.get("temperature", 5) for h in history[-3:]]
            if all(t > 7 for t in recent_3):
                alerts.append({
                    "level": AlertLevel.POSITIVE,
                    "type": "长期高温",
                    "message": "✨ 你们聊得很开心~",
                    "action": "保持良好互动",
                    "example_phrases": [
                        "和你聊天真开心！",
                        "下次继续~",
                    ],
                })
        
        # 4. 趋势预警
        if trend == "下降" and current_temp < 5:
            alerts.append({
                "level": AlertLevel.WARNING,
                "type": "趋势下降",
                "message": "📉 情绪趋势在下降，注意关注",
                "action": "主动关心对方，换个轻松话题",
                "example_phrases": [
                    "你最近还好吗？",
                    "有什么烦心事可以和我说~",
                ],
            })
        
        return alerts
    
    def format_alerts(self, alerts: List[Dict]) -> str:
        """格式化预警消息为可读文本"""
        if not alerts:
            return "✅ 当前状态良好，无需预警"
        
        lines = []
        for alert in alerts:
            lines.append(f"{'='*40}")
            lines.append(f"级别: {self._level_name(alert['level'])}")
            lines.append(f"类型: {alert['type']}")
            lines.append(f"消息: {alert['message']}")
            lines.append(f"建议: {alert['action']}")
            if alert.get('example_phrases'):
                lines.append("示例话术:")
                for phrase in alert['example_phrases']:
                    lines.append(f"  - \"{phrase}\"")
        
        return "\n".join(lines)
    
    def _level_name(self, level: str) -> str:
        """获取级别中文名"""
        names = {
            AlertLevel.INFO: "ℹ️ 信息",
            AlertLevel.WARNING: "⚠️ 警告",
            AlertLevel.CRITICAL: "🚨 紧急",
            AlertLevel.POSITIVE: "😊 积极",
        }
        return names.get(level, level)

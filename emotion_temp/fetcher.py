"""
聊天记录获取器
支持从文件、手动输入、消息队列获取聊天记录
当前版本使用模拟数据验证流程
"""
import json
import os
from datetime import datetime
from typing import List, Dict, Optional, Any


class Message:
    """消息数据类"""
    def __init__(self, sender: str, content: str, timestamp: str = None):
        self.sender = sender
        self.content = content
        # 解析时间戳，支持多种格式
        if timestamp:
            self.timestamp = self._parse_timestamp(timestamp)
        else:
            self.timestamp = datetime.now()
    
    def _parse_timestamp(self, ts: str) -> datetime:
        """解析时间戳字符串"""
        formats = [
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%dT%H:%M:%S",
            "%Y-%m-%d %H:%M",
            "%Y/%m/%d %H:%M:%S",
        ]
        for fmt in formats:
            try:
                return datetime.strptime(ts, fmt)
            except ValueError:
                continue
        # 尝试解析为时间戳数字
        try:
            return datetime.fromtimestamp(float(ts))
        except (ValueError, TypeError, OSError):
            pass
        return datetime.now()
    
    def to_dict(self) -> Dict[str, str]:
        return {
            "sender": self.sender,
            "content": self.content,
            "timestamp": self.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
        }
    
    def __repr__(self):
        return f"Message({self.sender}: {self.content[:20]}...)"


class ChatFetcher:
    """聊天记录获取器"""
    
    def __init__(self):
        self.messages: List[Message] = []
    
    def load_from_file(self, filepath: str) -> List[Message]:
        """从JSON文件加载聊天记录"""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"文件不存在: {filepath}")
        
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        self.messages = self._parse_messages(data)
        return self.messages
    
    def load_from_json(self, json_str: str) -> List[Message]:
        """从JSON字符串加载聊天记录"""
        data = json.loads(json_str)
        self.messages = self._parse_messages(data)
        return self.messages
    
    def load_from_dicts(self, dicts: List[Dict[str, str]]) -> List[Message]:
        """从字典列表加载聊天记录"""
        self.messages = self._parse_messages(dicts)
        return self.messages
    
    def add_message(self, sender: str, content: str, timestamp: str = None) -> Message:
        """手动添加单条消息"""
        msg = Message(sender, content, timestamp)
        self.messages.append(msg)
        return msg
    
    def _parse_messages(self, data: Any) -> List[Message]:
        """解析消息数据"""
        messages = []
        if isinstance(data, list):
            for item in data:
                if isinstance(item, dict):
                    messages.append(Message(
                        sender=item.get("sender", "未知"),
                        content=item.get("content", ""),
                        timestamp=item.get("timestamp"),
                    ))
        return messages
    
    def get_messages(self) -> List[Message]:
        """获取所有消息"""
        return self.messages
    
    def clear(self):
        """清空消息"""
        self.messages = []


# 留好微信API接口（当前为桩实现）
class WeChatAPIFetcher:
    """
    微信API消息获取器（桩实现）
    后续可对接微信机器人框架（如itchat、wechaty等）
    """
    
    def __init__(self, api_url: str = None, token: str = None):
        self.api_url = api_url
        self.token = token
        self.fetcher = ChatFetcher()
    
    def connect(self) -> bool:
        """连接微信API（桩实现）"""
        # TODO: 实现微信API连接
        return True
    
    def fetch_group_messages(self, group_id: str, limit: int = 100) -> List[Message]:
        """获取群聊消息（桩实现）"""
        # TODO: 从微信API获取群聊消息
        return []
    
    def fetch_private_messages(self, user_id: str, limit: int = 100) -> List[Message]:
        """获取私聊消息（桩实现）"""
        # TODO: 从微信API获取私聊消息
        return []


# 留好消息队列接口
class MessageQueueFetcher:
    """
    消息队列获取器（桩实现）
    可对接RabbitMQ、Kafka等消息队列
    """
    
    def __init__(self, queue_url: str = None):
        self.queue_url = queue_url
    
    def subscribe(self, topic: str, callback=None):
        """订阅消息（桩实现）"""
        # TODO: 实现消息队列订阅
        pass

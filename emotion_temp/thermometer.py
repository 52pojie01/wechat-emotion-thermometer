"""
温度记录器
计算情绪温度、存储历史数据、检测异常
"""
import json
import os
from datetime import datetime
from typing import List, Dict, Optional


# 默认数据存储路径
DEFAULT_DATA_DIR = os.path.join(os.path.expanduser("~"), ".emotion_temp")


class Thermometer:
    """情绪温度记录器"""
    
    def __init__(self, data_dir: str = None):
        self.data_dir = data_dir or DEFAULT_DATA_DIR
        self.history_file = os.path.join(self.data_dir, "temperature_history.json")
        self.history: List[Dict] = []
        self._ensure_data_dir()
        self._load_history()
    
    def _ensure_data_dir(self):
        """确保数据目录存在"""
        os.makedirs(self.data_dir, exist_ok=True)
    
    def _load_history(self):
        """加载历史数据"""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    self.history = json.load(f)
            except (json.JSONDecodeError, IOError):
                self.history = []
    
    def _save_history(self):
        """保存历史数据"""
        with open(self.history_file, 'w', encoding='utf-8') as f:
            json.dump(self.history, f, ensure_ascii=False, indent=2)
    
    def record(self, temperature: float, source: str = "", details: Dict = None) -> Dict:
        """
        记录一次温度值
        temperature: 1-10的温度值
        source: 来源标识（如群名、联系人）
        details: 详细信息
        """
        # 确保在1-10范围内
        temperature = max(1.0, min(10.0, temperature))
        
        record = {
            "temperature": temperature,
            "source": source,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "details": details or {},
        }
        
        self.history.append(record)
        self._save_history()
        
        return record
    
    def get_current(self) -> Optional[Dict]:
        """获取当前（最新）温度"""
        if not self.history:
            return None
        return self.history[-1]
    
    def get_history(self, limit: int = None) -> List[Dict]:
        """获取历史记录"""
        if limit:
            return self.history[-limit:]
        return self.history
    
    def get_trend(self, window: int = 3) -> str:
        """
        计算趋势方向
        window: 用于计算趋势的窗口大小
        """
        if len(self.history) < 2:
            return "平稳"
        
        recent = self.history[-window:] if len(self.history) >= window else self.history
        temps = [r["temperature"] for r in recent]
        
        # 简单线性趋势判断
        first_half = sum(temps[:len(temps)//2]) / max(1, len(temps)//2)
        second_half = sum(temps[len(temps)//2:]) / max(1, len(temps) - len(temps)//2)
        
        diff = second_half - first_half
        if diff > 0.5:
            return "上升"
        elif diff < -0.5:
            return "下降"
        return "平稳"
    
    def get_moving_average(self, window: int = 3) -> float:
        """计算移动平均温度"""
        if not self.history:
            return 5.0
        recent = self.history[-window:]
        temps = [r["temperature"] for r in recent]
        return round(sum(temps) / len(temps), 1)
    
    def detect_anomalies(self) -> List[Dict]:
        """
        检测异常情况
        返回异常列表，每个异常包含类型和详情
        """
        anomalies = []
        
        if len(self.history) < 2:
            return anomalies
        
        latest = self.history[-1]
        prev = self.history[-2]
        
        # 检测温度骤降（单次下降>=3）
        drop = prev["temperature"] - latest["temperature"]
        if drop >= 3:
            anomalies.append({
                "type": "温度骤降",
                "severity": "高",
                "drop": round(drop, 1),
                "from_temp": prev["temperature"],
                "to_temp": latest["temperature"],
                "message": f"温度从{prev['temperature']}骤降到{latest['temperature']}，下降{round(drop, 1)}度",
            })
        
        # 检测持续低迷（连续3次<4）
        if len(self.history) >= 3:
            recent_3 = self.history[-3:]
            if all(r["temperature"] < 4 for r in recent_3):
                anomalies.append({
                    "type": "持续低迷",
                    "severity": "高",
                    "temps": [r["temperature"] for r in recent_3],
                    "message": f"连续3次温度低于4，当前温度{latest['temperature']}",
                })
        
        # 检测温度极低（<2）
        if latest["temperature"] < 2:
            anomalies.append({
                "type": "温度极低",
                "severity": "紧急",
                "temperature": latest["temperature"],
                "message": f"温度极低（{latest['temperature']}），需要特别注意",
            })
        
        return anomalies
    
    def clear_history(self):
        """清空历史数据"""
        self.history = []
        self._save_history()

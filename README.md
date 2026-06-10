# 🌡️ 微信聊天情绪温度计

监控指定微信群/私聊的聊天记录，用AI分析情绪走向，生成1-10的"情绪温度"。

## 功能特性

- 📊 **情绪分析**: 分析单条/批量消息的情绪分值
- 🌡️ **温度计算**: 生成1-10的情绪温度
- ⚠️ **预警系统**: 温度骤降/持续低迷时主动提醒
- 📈 **趋势报告**: 生成文字版和HTML版报告
- 💡 **智能建议**: 提供缓和气氛的话术和建议

## 安装

```bash
pip install -e .
```

## 使用方法

### 分析聊天记录文件
```bash
emotion analyze -f chat.json
```

### 直接输入消息分析
```bash
emotion analyze -t "今天心情真好" -t "开心😊"
```

### 查看当前温度
```bash
emotion status
```

### 查看历史温度
```bash
emotion history
```

### 生成报告
```bash
emotion report
emotion report --text-only
emotion report -o my_report.html
```

### 持续监控模式
```bash
emotion monitor -f chat.json --threshold 4 --interval 60
```

## 消息格式

JSON文件格式：
```json
[
    {"sender": "小明", "content": "今天真开心！", "timestamp": "2024-06-10 09:00:00"},
    {"sender": "小红", "content": "是啊是啊~", "timestamp": "2024-06-10 09:01:00"}
]
```

## 情绪温度说明

| 温度 | 含义 |
|------|------|
| 8-10 | 非常积极，对话氛围很好 |
| 6-7  | 比较积极，对话正常进行 |
| 4-5  | 中性偏冷，需要关注 |
| 2-3  | 偏冷，建议缓和气氛 |
| 1    | 非常冷，需要特别注意 |

## 预警规则

- ⚠️ **温度骤降**: 单次下降≥3度，建议缓和气氛
- 💡 **持续低迷**: 连续3次温度<4，建议发轻松内容
- 🚨 **温度极低**: 温度<2，建议避免敏感话题
- 😊 **温度回暖**: 从低到高回升，继续保持
- ✨ **长期高温**: 持续>7度，氛围很好

## 技术架构

- Python 3.10+
- 规则引擎 + 关键词库（基础版）
- 留好AI API接口（OpenAI/Claude等）
- 留好微信API接口（itchat/wechaty等）
- 纯CSS/SVG图表，无重依赖

## License

MIT

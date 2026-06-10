"""
趋势报告生成器
生成文字版和HTML版报告（含SVG情绪曲线图）
"""
import os
from datetime import datetime
from typing import List, Dict, Optional

from jinja2 import Template


class Reporter:
    """趋势报告生成器"""
    
    def __init__(self, template_dir: str = None):
        self.template_dir = template_dir or os.path.join(
            os.path.dirname(__file__), "templates"
        )
    
    def generate_text_report(
        self,
        current_temp: float,
        trend: str,
        history: List[Dict],
        alerts: List[Dict] = None,
        analysis_details: Dict = None,
    ) -> str:
        """生成文字版报告"""
        lines = []
        lines.append("=" * 50)
        lines.append("🌡️  微信聊天情绪温度计 - 趋势报告")
        lines.append("=" * 50)
        lines.append(f"📅 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("")
        
        # 当前温度
        lines.append(f"🌡️ 当前情绪温度: {current_temp}/10")
        lines.append(f"📊 趋势方向: {self._trend_icon(trend)} {trend}")
        lines.append("")
        
        # 温度描述
        lines.append(f"📋 温度解读: {self._temp_description(current_temp)}")
        lines.append("")
        
        # 历史温度
        if history:
            lines.append("📈 历史温度记录:")
            for i, h in enumerate(history[-10:]):
                temp = h.get("temperature", 0)
                bar = self._make_text_bar(temp)
                ts = h.get("timestamp", "")
                lines.append(f"  {ts}  {bar}  {temp}")
            lines.append("")
        
        # 分析详情
        if analysis_details:
            lines.append("🔍 分析详情:")
            if analysis_details.get("messages_count"):
                lines.append(f"  消息数量: {analysis_details['messages_count']}")
            if analysis_details.get("reply_speed_change"):
                lines.append(f"  回复速度变化: {analysis_details['reply_speed_change']}")
            if analysis_details.get("turning_points"):
                lines.append(f"  情绪拐点: {len(analysis_details['turning_points'])}个")
                for tp in analysis_details["turning_points"]:
                    lines.append(f"    - [{tp['type']}] {tp['sender']}: {tp['content'][:30]}")
            lines.append("")
        
        # 预警信息
        if alerts:
            lines.append("⚠️ 预警信息:")
            for alert in alerts:
                lines.append(f"  {alert['message']}")
                lines.append(f"    建议: {alert['action']}")
            lines.append("")
        
        # 建议
        lines.append("💡 建议:")
        advice = self._generate_advice(current_temp, trend)
        for a in advice:
            lines.append(f"  - {a}")
        
        lines.append("")
        lines.append("=" * 50)
        
        return "\n".join(lines)
    
    def generate_html_report(
        self,
        current_temp: float,
        trend: str,
        history: List[Dict],
        alerts: List[Dict] = None,
        analysis_details: Dict = None,
        output_path: str = None,
    ) -> str:
        """生成HTML报告（含SVG情绪曲线图）"""
        # 准备图表数据
        chart_data = self._prepare_chart_data(history)
        
        # 加载模板
        template_path = os.path.join(self.template_dir, "report.html")
        if os.path.exists(template_path):
            with open(template_path, 'r', encoding='utf-8') as f:
                template = Template(f.read())
        else:
            template = Template(self._get_default_template())
        
        html = template.render(
            current_temp=current_temp,
            trend=trend,
            trend_icon=self._trend_icon(trend),
            temp_description=self._temp_description(current_temp),
            history=history[-20:],
            chart_data=chart_data,
            alerts=alerts or [],
            analysis_details=analysis_details or {},
            advice=self._generate_advice(current_temp, trend),
            generated_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        )
        
        if output_path:
            os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html)
        
        return html
    
    def _prepare_chart_data(self, history: List[Dict]) -> Dict:
        """准备SVG图表数据"""
        if not history:
            return {"points": [], "path": "", "labels": []}
        
        # 取最近20条数据
        recent = history[-20:]
        temps = [h["temperature"] for h in recent]
        labels = [h.get("timestamp", "")[-8:] for h in recent]  # 只取时间部分
        
        # SVG坐标计算
        width = 700
        height = 300
        padding = 50
        chart_width = width - 2 * padding
        chart_height = height - 2 * padding
        
        points = []
        for i, temp in enumerate(temps):
            x = padding + (i / max(1, len(temps) - 1)) * chart_width
            y = padding + (1 - (temp - 1) / 9) * chart_height  # 1-10映射到坐标
            points.append({"x": round(x, 1), "y": round(y, 1), "temp": temp})
        
        # 生成SVG路径
        path_parts = []
        for i, p in enumerate(points):
            if i == 0:
                path_parts.append(f"M {p['x']} {p['y']}")
            else:
                path_parts.append(f"L {p['x']} {p['y']}")
        path = " ".join(path_parts)
        
        return {
            "points": points,
            "path": path,
            "labels": labels,
            "width": width,
            "height": height,
        }
    
    def _make_text_bar(self, temp: float, width: int = 20) -> str:
        """生成文字温度条"""
        filled = int((temp / 10) * width)
        return "█" * filled + "░" * (width - filled)
    
    def _trend_icon(self, trend: str) -> str:
        """趋势图标"""
        return {"上升": "📈", "下降": "📉", "平稳": "➡️"}.get(trend, "➡️")
    
    def _temp_description(self, temp: float) -> str:
        """温度描述"""
        if temp >= 8:
            return "非常积极，对话氛围很好"
        elif temp >= 6:
            return "比较积极，对话正常进行"
        elif temp >= 4:
            return "中性偏冷，需要关注"
        elif temp >= 2:
            return "偏冷，建议缓和气氛"
        else:
            return "非常冷，需要特别注意"
    
    def _generate_advice(self, temp: float, trend: str) -> List[str]:
        """生成建议"""
        advice = []
        
        if temp < 3:
            advice.append("当前情绪很低，建议给对方一些空间")
            advice.append("避免讨论敏感或有争议的话题")
            advice.append("可以发一些轻松有趣的内容")
        elif temp < 5:
            advice.append("气氛偏冷，尝试换个轻松的话题")
            advice.append("多表达关心和理解")
        elif temp < 7:
            advice.append("保持当前的良好互动")
            advice.append("可以适当分享有趣的内容")
        else:
            advice.append("氛围很好，继续保持！")
            advice.append("这是深入交流的好时机")
        
        if trend == "下降":
            advice.append("注意：情绪趋势在下降，建议主动关心")
        elif trend == "上升":
            advice.append("情绪趋势在上升，继续保持")
        
        return advice
    
    def _get_default_template(self) -> str:
        """默认HTML模板（内联）"""
        return """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>情绪温度计报告</title>
<style>
body { font-family: -apple-system, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; background: #f5f5f5; }
.card { background: white; border-radius: 12px; padding: 24px; margin: 16px 0; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }
.temp-display { font-size: 72px; font-weight: bold; text-align: center; }
.temp-label { text-align: center; color: #666; font-size: 18px; }
.alert { padding: 12px 16px; border-radius: 8px; margin: 8px 0; }
.alert-warning { background: #fff3cd; border-left: 4px solid #ffc107; }
.alert-critical { background: #f8d7da; border-left: 4px solid #dc3545; }
.alert-positive { background: #d4edda; border-left: 4px solid #28a745; }
.alert-info { background: #d1ecf1; border-left: 4px solid #17a2b8; }
h2 { color: #333; }
.trend-icon { font-size: 24px; }
</style>
</head>
<body>
<h1>🌡️ 微信聊天情绪温度计</h1>
<div class="card">
<div class="temp-display">{{ current_temp }}</div>
<div class="temp-label">{{ temp_description }}</div>
<p style="text-align:center;"><span class="trend-icon">{{ trend_icon }}</span> 趋势: {{ trend }}</p>
</div>

<div class="card">
<h2>📈 情绪曲线</h2>
<svg width="{{ chart_data.width }}" height="{{ chart_data.height }}" viewBox="0 0 {{ chart_data.width }} {{ chart_data.height }}">
  <!-- 网格线 -->
  {% for y_val in range(0, 11, 2) %}
  {% set y_pos = 50 + (1 - (y_val - 1) / 9) * 200 %}
  <line x1="50" y1="{{ y_pos }}" x2="750" y2="{{ y_pos }}" stroke="#eee" stroke-width="1"/>
  <text x="10" y="{{ y_pos + 4 }}" fill="#999" font-size="12">{{ y_val }}</text>
  {% endfor %}
  <!-- 曲线 -->
  <path d="{{ chart_data.path }}" fill="none" stroke="#4CAF50" stroke-width="3"/>
  <!-- 数据点 -->
  {% for p in chart_data.points %}
  <circle cx="{{ p.x }}" cy="{{ p.y }}" r="5" fill="#4CAF50"/>
  {% endfor %}
</svg>
</div>

{% if alerts %}
<div class="card">
<h2>⚠️ 预警信息</h2>
{% for alert in alerts %}
<div class="alert alert-{{ alert.level }}">
<strong>{{ alert.message }}</strong><br>
建议: {{ alert.action }}
</div>
{% endfor %}
</div>
{% endif %}

<div class="card">
<h2>💡 建议</h2>
<ul>
{% for a in advice %}
<li>{{ a }}</li>
{% endfor %}
</ul>
</div>

<p style="text-align:center; color:#999; font-size:12px;">生成时间: {{ generated_at }}</p>
</body>
</html>"""

"""
CLI接口
提供命令行工具进行情绪分析
"""
import json
import time
import click

from .fetcher import ChatFetcher
from .analyzer import EmotionAnalyzer
from .thermometer import Thermometer
from .alerter import Alerter
from .reporter import Reporter


@click.group()
def cli():
    """🌡️ 微信聊天情绪温度计 - 社交关系预警系统"""
    pass


@cli.command()
@click.option('-f', '--file', 'filepath', help='聊天记录JSON文件路径')
@click.option('-t', '--text', 'texts', multiple=True, help='直接输入消息文本')
@click.option('--source', default='', help='来源标识（群名/联系人）')
def analyze(filepath, texts, source):
    """分析聊天记录或消息文本的情绪"""
    fetcher = ChatFetcher()
    analyzer = EmotionAnalyzer()
    thermometer = Thermometer()
    alerter = Alerter()
    
    if filepath:
        try:
            messages = fetcher.load_from_file(filepath)
        except FileNotFoundError as e:
            click.echo(f"❌ {e}")
            return
    elif texts:
        for text in texts:
            fetcher.add_message("用户", text)
        messages = fetcher.get_messages()
    else:
        click.echo("❌ 请提供 -f 文件路径或 -t 消息文本")
        return
    
    if not messages:
        click.echo("❌ 没有找到可分析的消息")
        return
    
    # 分析情绪
    result = analyzer.analyze_batch(messages)
    overall = result["overall"]
    
    # 记录温度
    thermometer.record(overall, source=source, details=result)
    
    # 检查异常和预警
    anomalies = thermometer.detect_anomalies()
    alerts = alerter.check(
        current_temp=overall,
        trend=result["trend"],
        history=thermometer.get_history(),
        anomalies=anomalies,
    )
    
    # 输出结果
    click.echo(f"\n🌡️ 情绪温度: {overall}/10")
    click.echo(f"📊 趋势: {result['trend']}")
    click.echo(f"💬 分析消息数: {result['messages_count']}")
    
    if result.get("turning_points"):
        click.echo(f"\n🔄 情绪拐点:")
        for tp in result["turning_points"]:
            click.echo(f"  - [{tp['type']}] {tp['sender']}: {tp['content'][:30]}")
    
    if alerts:
        click.echo(f"\n{alerter.format_alerts(alerts)}")
    else:
        click.echo("\n✅ 当前状态良好，无需预警")


@cli.command()
def status():
    """查看当前温度和趋势"""
    thermometer = Thermometer()
    alerter = Alerter()
    
    current = thermometer.get_current()
    if not current:
        click.echo("📊 暂无温度数据，请先用 analyze 命令分析聊天记录")
        return
    
    temp = current["temperature"]
    trend = thermometer.get_trend()
    avg_3 = thermometer.get_moving_average(3)
    avg_5 = thermometer.get_moving_average(5)
    anomalies = thermometer.detect_anomalies()
    
    click.echo(f"\n🌡️ 当前情绪温度: {temp}/10")
    click.echo(f"📊 趋势方向: {trend}")
    click.echo(f"📈 3次移动平均: {avg_3}")
    click.echo(f"📈 5次移动平均: {avg_5}")
    click.echo(f"🕐 记录时间: {current['timestamp']}")
    
    if anomalies:
        click.echo(f"\n⚠️ 异常检测:")
        for a in anomalies:
            click.echo(f"  - {a['message']}")
    
    alerts = alerter.check(
        current_temp=temp,
        trend=trend,
        history=thermometer.get_history(),
        anomalies=anomalies,
    )
    if alerts:
        click.echo(f"\n{alerter.format_alerts(alerts)}")


@cli.command()
@click.option('-n', '--limit', default=20, help='显示记录数量')
def history(limit):
    """查看历史温度记录"""
    thermometer = Thermometer()
    records = thermometer.get_history(limit)
    
    if not records:
        click.echo("📊 暂无历史数据")
        return
    
    click.echo(f"\n📊 最近 {len(records)} 条温度记录:\n")
    for r in records:
        temp = r["temperature"]
        bar_len = int((temp / 10) * 20)
        bar = "█" * bar_len + "░" * (20 - bar_len)
        ts = r["timestamp"]
        click.echo(f"  {ts}  {bar}  {temp}")


@cli.command()
@click.option('-o', '--output', default='report.html', help='HTML报告输出路径')
@click.option('--text-only', is_flag=True, help='只输出文字版报告')
def report(output, text_only):
    """生成情绪趋势报告"""
    thermometer = Thermometer()
    alerter = Alerter()
    reporter = Reporter()
    
    current = thermometer.get_current()
    if not current:
        click.echo("📊 暂无数据，无法生成报告")
        return
    
    temp = current["temperature"]
    trend = thermometer.get_trend()
    history_data = thermometer.get_history()
    anomalies = thermometer.detect_anomalies()
    alerts = alerter.check(
        current_temp=temp,
        trend=trend,
        history=history_data,
        anomalies=anomalies,
    )
    
    if text_only:
        text_report = reporter.generate_text_report(
            current_temp=temp,
            trend=trend,
            history=history_data,
            alerts=alerts,
        )
        click.echo(text_report)
    else:
        html = reporter.generate_html_report(
            current_temp=temp,
            trend=trend,
            history=history_data,
            alerts=alerts,
            output_path=output,
        )
        click.echo(f"✅ HTML报告已生成: {output}")
        
        # 同时输出文字版
        text_report = reporter.generate_text_report(
            current_temp=temp,
            trend=trend,
            history=history_data,
            alerts=alerts,
        )
        click.echo(text_report)


@cli.command()
@click.option('-f', '--file', 'filepath', required=True, help='聊天记录JSON文件路径')
@click.option('--threshold', default=4.0, type=float, help='温度阈值（低于此值触发预警）')
@click.option('--interval', default=60, type=int, help='监控间隔（秒）')
@click.option('--source', default='', help='来源标识')
def monitor(filepath, threshold, interval, source):
    """持续监控模式"""
    fetcher = ChatFetcher()
    analyzer = EmotionAnalyzer()
    thermometer = Thermometer()
    alerter = Alerter()
    
    click.echo(f"🔍 开始监控: {filepath}")
    click.echo(f"📋 预警阈值: {threshold}")
    click.echo(f"⏱️ 检查间隔: {interval}秒")
    click.echo("按 Ctrl+C 停止监控\n")
    
    try:
        while True:
            try:
                messages = fetcher.load_from_file(filepath)
                if messages:
                    result = analyzer.analyze_batch(messages)
                    temp = result["overall"]
                    thermometer.record(temp, source=source, details=result)
                    
                    trend = thermometer.get_trend()
                    anomalies = thermometer.detect_anomalies()
                    
                    # 输出当前状态
                    click.echo(f"[{time.strftime('%H:%M:%S')}] 温度: {temp} | 趋势: {trend}")
                    
                    # 检查预警
                    alerts = alerter.check(
                        current_temp=temp,
                        trend=trend,
                        history=thermometer.get_history(),
                        anomalies=anomalies,
                    )
                    if temp < threshold or alerts:
                        for alert in alerts:
                            click.echo(f"  {alert['message']}")
                
            except FileNotFoundError:
                click.echo(f"❌ 文件不存在: {filepath}")
            except json.JSONDecodeError:
                click.echo(f"❌ JSON格式错误: {filepath}")
            
            time.sleep(interval)
    except KeyboardInterrupt:
        click.echo("\n🛑 监控已停止")


if __name__ == '__main__':
    cli()

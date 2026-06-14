# -*- coding: utf-8 -*-
"""
下载历史管理模块
记录已下载视频信息，提供查重和用户确认功能
"""
import os
import json
from datetime import datetime
from ui import (
    console, print_info, print_success, print_warning,
    print_error, print_divider, print_stats
)

# 历史记录文件路径
HISTORY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'download_history.json')


def load_history():
    """
    加载下载历史记录

    Returns:
        dict: {video_id: {url, filepath, date, title}}
    """
    if not os.path.exists(HISTORY_FILE):
        return {}
    try:
        with open(HISTORY_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return data.get('videos', {})
    except (json.JSONDecodeError, IOError) as e:
        print_warning(f"读取历史记录失败: {e}")
        return {}


def save_history(history):
    """
    保存下载历史记录

    Args:
        history: dict {video_id: {url, filepath, date, title}}
    """
    try:
        data = {
            'version': 1,
            'total': len(history),
            'videos': history
        }
        with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except IOError as e:
        print_warning(f"保存历史记录失败: {e}")


def add_to_history(video_id, url, filepath, title=''):
    """
    添加一条下载记录

    Args:
        video_id: 视频番号（如 snos-165）
        url: 视频URL
        filepath: 本地文件路径
        title: 视频标题（可选）
    """
    history = load_history()
    history[video_id] = {
        'url': url,
        'filepath': filepath,
        'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'title': title or video_id,
    }
    save_history(history)
    print_info(f"已记录下载历史: {video_id}")


def check_duplicate(video_id, url=''):
    """
    检查视频是否已下载过

    Args:
        video_id: 视频番号
        url: 视频URL（仅供显示）

    Returns:
        dict or None: 如果重复返回历史记录，否则返回 None
    """
    if not video_id:
        return None

    history = load_history()
    if video_id in history:
        return history[video_id]
    return None


def prompt_duplicate(video_id, history_record, auto_confirm=False):
    """
    发现重复时，显示信息并询问用户是否继续

    Args:
        video_id: 视频番号
        history_record: 历史记录 dict
        auto_confirm: 如果为 True，跳过确认（等价于 --force）

    Returns:
        bool: True=继续下载, False=跳过
    """
    if auto_confirm:
        return True

    print_warning(f"发现重复视频: [bold yellow]{video_id}[/bold yellow]")

    # 显示历史信息
    print_stats("已下载记录", [
        ("番号", video_id),
        ("下载日期", history_record.get('date', '未知')),
        ("文件路径", history_record.get('filepath', '未知')),
        ("视频URL", history_record.get('url', '未知')),
    ])

    # 询问用户
    from rich.prompt import Confirm
    print_divider()
    result = Confirm.ask(
        f"[bold yellow]视频 {video_id} 已存在下载记录，是否重新下载?[/bold yellow]",
        default=False
    )
    print_divider()
    return result


def get_history_count():
    """获取已下载视频总数"""
    return len(load_history())


def show_history():
    """显示下载历史"""
    history = load_history()
    if not history:
        print_info("暂无下载历史记录")
        return

    print_info(f"下载历史记录（共 {len(history)} 个视频）:")
    print_divider()

    # 按日期降序排序
    sorted_items = sorted(
        history.items(),
        key=lambda x: x[1].get('date', ''),
        reverse=True
    )

    for video_id, record in sorted_items:
        date = record.get('date', '未知')
        title = record.get('title', video_id)
        filepath = record.get('filepath', '')
        exists = os.path.exists(filepath) if filepath else False
        status = "[green]文件存在[/green]" if exists else "[red]文件缺失[/red]"
        console.print(f"  [cyan]{video_id}[/cyan] | {date} | {status}")
        if title and title != video_id:
            console.print(f"         {title}")

    print_divider()
    print_info(f"共 {len(history)} 条记录")


def remove_from_history(video_id):
    """从历史记录中删除一条记录"""
    history = load_history()
    if video_id in history:
        del history[video_id]
        save_history(history)
        print_success(f"已从历史记录中移除: {video_id}")
    else:
        print_warning(f"历史记录中未找到: {video_id}")

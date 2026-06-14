# -*- coding: utf-8 -*-
"""
统一 UI 工具模块
基于 Rich 库提供现代化的终端界面

支持 Windows（启用 VT 处理）和 Unix 系统
"""
import sys
import io

# ── Windows VT 处理 ──
# 在 Windows 10+ 上启用 ANSI 转义序列支持，避免 Rich 回退到 Legacy API
if sys.platform == 'win32':
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
        mode = ctypes.c_uint32(0)
        if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
            # ENABLE_VIRTUAL_TERMINAL_PROCESSING = 0x0004
            mode.value |= 0x0004
            kernel32.SetConsoleMode(handle, mode)
    except Exception:
        pass

# ── 强制 stdout 使用 UTF-8 ──
if hasattr(sys.stdout, 'reconfigure'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
elif hasattr(sys.stdout, 'buffer'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# ── Rich 导入 ──
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import (
    Progress, BarColumn, TextColumn,
    TimeElapsedColumn, TimeRemainingColumn, DownloadColumn,
    TransferSpeedColumn
)
from rich.text import Text
from rich import box

# 全局控制台实例
console = Console()


def print_app_header():
    """显示应用标题横幅"""
    header = Panel.fit(
        "[bold yellow]JableTV Downloader[/bold yellow]\n"
        "[dim]Japanese Adult Video Download Tool[/dim]",
        border_style="bright_blue",
        padding=(1, 2),
    )
    console.print(header)
    console.print()


def print_step(step_num, title):
    """显示步骤标题"""
    separator = "-" * 50
    console.print(
        f"\n[bold bright_blue]{separator}[/bold bright_blue]"
        f"\n[bold white]Step {step_num}[/bold white]: "
        f"[bold cyan]{title}[/bold cyan]"
        f"\n[bold bright_blue]{separator}[/bold bright_blue]"
    )


def print_info(message):
    """信息消息"""
    console.print(f"[bold blue][i][/bold blue] {message}")


def print_success(message):
    """成功消息"""
    console.print(f"[bold green][+][/bold green] {message}")


def print_warning(message):
    """警告消息"""
    console.print(f"[bold yellow][!][/bold yellow] {message}")


def print_error(message):
    """错误消息"""
    console.print(f"[bold red][-][/bold red] {message}")


def print_url(url):
    """打印可点击的URL"""
    console.print(f"   [link={url}]{url}[/link]")


def print_param_table(params):
    """
    显示参数表格

    Args:
        params: list of (name, value) tuples
    """
    table = Table(box=box.ROUNDED, border_style="dim", padding=(0, 1))
    table.add_column("参数", style="cyan", no_wrap=True)
    table.add_column("值", style="white")
    for name, value in params:
        table.add_row(name, str(value))
    console.print(table)


def create_progress(description="处理中", color="cyan", transient=False):
    """
    创建进度条（不含 spinner，避免 Windows GBK 问题）

    Args:
        description: 进度条描述
        color: 进度条颜色
        transient: 完成后是否消失

    Returns:
        Progress: Rich Progress 实例
    """
    progress = Progress(
        TextColumn(f"[bold {color}]{{task.description}}[/bold {color}]"),
        BarColumn(bar_width=40),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        TextColumn("({task.completed}/{task.total})"),
        TimeElapsedColumn(),
        "<",
        TimeRemainingColumn(),
        console=console,
        transient=transient,
    )
    return progress


def print_tag_table(tags):
    """
    用表格显示可用标签列表（两列布局）

    Args:
        tags: list of (slug, name) tuples
    """
    half = (len(tags) + 1) // 2
    table = Table(box=box.SIMPLE, border_style="dim", padding=(0, 2))
    table.add_column("标签名", style="cyan", no_wrap=True)
    table.add_column("说明", style="white")
    table.add_column("标签名", style="cyan", no_wrap=True)
    table.add_column("说明", style="white")

    for i in range(half):
        left = tags[i]
        right = tags[i + half] if i + half < len(tags) else ('', '')
        table.add_row(left[0], left[1], right[0], right[1])

    console.print(table)


def print_divider():
    """打印分隔线"""
    console.print(f"[dim]{'-' * 60}[/dim]")


def print_status(message, color="cyan"):
    """显示状态消息（无 spinner，纯文本）"""
    console.print(f"[bold {color}]{'>>>'} {message}[/bold {color}]")


def print_menu(title, options):
    """
    显示交互菜单

    Args:
        title: 菜单标题
        options: list of (key, description) tuples
    """
    table = Table(box=box.SIMPLE, border_style="dim", padding=(0, 2), show_header=False)
    table.add_column("键", style="bold cyan", no_wrap=True, width=6)
    table.add_column("功能", style="white")
    for key, desc in options:
        table.add_row(f"  [{key}]", desc)
    console.print(Panel(table, title=title, border_style="bright_blue", padding=(1, 2)))


def print_stats(title, stats):
    """
    显示统计信息表格

    Args:
        title: 标题
        stats: list of (label, value) tuples
    """
    table = Table(box=box.SIMPLE, border_style="dim", padding=(0, 2))
    table.add_column("项目", style="cyan", no_wrap=True)
    table.add_column("数值", style="bold white")
    for label, value in stats:
        table.add_row(label, str(value))
    console.print(Panel(table, title=title, border_style="dim"))

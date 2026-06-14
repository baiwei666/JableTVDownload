# author: hcjohn463
#!/usr/bin/env python
# coding: utf-8
from args import *
from download import download
from movies import movieLinks
from tag_downloader import download_random_by_tag, AVAILABLE_TAGS
from ui import (
    console, print_app_header, print_info, print_success,
    print_warning, print_error, print_tag_table, print_divider,
    print_menu
)
from history import show_history, get_history_count


def menu_download_url():
    """菜单1: 下载指定 URL"""
    from rich.prompt import Prompt
    url = Prompt.ask("[bold cyan]请输入 jable 视频网址[/bold cyan]")
    if url.strip():
        force = Prompt.ask("[bold yellow]遇到重复是否跳过?[/bold yellow]",
                           choices=["y", "n"], default="y") == "n"
        download(url.strip(), force=force)


def menu_random():
    """菜单2: 随机下载"""
    print_info("正在从首页随机选取视频...")
    url = av_recommand()
    print_success(f"选中视频: {url}")
    from rich.prompt import Confirm
    if Confirm.ask("[bold cyan]确认下载?[/bold cyan]", default=True):
        download(url)


def menu_tag_download():
    """菜单3: 标签筛选下载"""
    from rich.prompt import Prompt

    # 显示标签
    print_tag_table(AVAILABLE_TAGS)
    print_divider()

    # 输入标签
    tag = Prompt.ask("[bold cyan]输入标签名[/bold cyan] (如 big-tits)")
    if not tag:
        print_warning("未输入标签")
        return

    # 输入最低收藏数
    fav_str = Prompt.ask("[bold cyan]最低收藏数[/bold cyan]", default="500")
    try:
        min_fav = int(fav_str)
    except ValueError:
        min_fav = 500

    # 输入下载数量
    num_str = Prompt.ask("[bold cyan]下载数量[/bold cyan]", default="1")
    try:
        count = int(num_str)
    except ValueError:
        count = 1

    force = Prompt.ask("[bold yellow]遇到重复是否跳过?[/bold yellow]",
                       choices=["y", "n"], default="y") == "n"

    download_random_by_tag(tag, min_fav, count, force=force)


def menu_all_urls():
    """菜单4: 批量下载演员视频"""
    from rich.prompt import Prompt, Confirm
    url = Prompt.ask("[bold cyan]请输入演员主页网址[/bold cyan]")
    if not url.strip():
        print_warning("未输入网址")
        return
    print_info(f"正在获取 {url} 下的所有视频链接...")
    urls = movieLinks(url)
    if not urls:
        print_warning("未获取到视频链接")
        return
    print_success(f"获取到 {len(urls)} 个视频")
    if not Confirm.ask(f"[bold yellow]确认下载全部 {len(urls)} 个视频?[/bold yellow]", default=False):
        print_info("已取消")
        return
    print_divider()
    for i, url in enumerate(urls, 1):
        print_info(f"[{i}/{len(urls)}] 正在下载: {url}")
        download(url)
        print_divider()


def menu_list_tags():
    """菜单5: 列出标签"""
    print_info("可用标签列表：")
    print_tag_table(AVAILABLE_TAGS)
    print_info(f"共 {len(AVAILABLE_TAGS)} 个标签")


def menu_show_history():
    """菜单6: 查看下载历史"""
    show_history()


def menu_clear_history():
    """菜单7: 清空下载历史"""
    from history import load_history, save_history
    from rich.prompt import Confirm
    count = get_history_count()
    if count == 0:
        print_info("暂无下载历史记录")
    else:
        if Confirm.ask(f"[bold yellow]确认删除全部 {count} 条下载历史记录?[/bold yellow]", default=False):
            save_history({})
            print_success("历史记录已清空")


def show_menu():
    """显示主菜单并处理用户选择"""
    MENU_OPTIONS = [
        ("1", "下载指定 URL"),
        ("2", "随机下载首页视频"),
        ("3", "按标签筛选随机下载"),
        ("4", "批量下载演员所有视频"),
        ("5", "列出可用标签"),
        ("6", "查看下载历史"),
        ("7", "清空下载历史"),
        ("0", "退出"),
    ]

    while True:
        print_app_header()
        print_menu("主菜单", MENU_OPTIONS)

        from rich.prompt import IntPrompt
        choice = IntPrompt.ask("[bold cyan]请输入选项[/bold cyan]", default=0)

        print_divider()

        if choice == 1:
            menu_download_url()
        elif choice == 2:
            menu_random()
        elif choice == 3:
            menu_tag_download()
        elif choice == 4:
            menu_all_urls()
        elif choice == 5:
            menu_list_tags()
        elif choice == 6:
            menu_show_history()
        elif choice == 7:
            menu_clear_history()
        elif choice == 0:
            print_info("再见！")
            break
        else:
            print_warning("无效选项，请重新选择")

        if choice != 0:
            from rich.prompt import Confirm
            print_divider()
            if not Confirm.ask("[bold cyan]返回主菜单?[/bold cyan]", default=True):
                print_info("再见！")
                break
            console.clear()


def main():
    """主入口：根据 CLI 参数或交互菜单执行"""
    parser = get_parser()
    args = parser.parse_args()

    # 判断是否传入了任何有效参数
    has_args = any([
        args.url,
        args.random,
        args.all_urls,
        args.tag,
        args.list_tags,
        args.show_history,
        args.clear_history,
        args.force,
    ])

    if has_args:
        # CLI 模式
        print_app_header()

        if args.list_tags:
            menu_list_tags()

        elif args.show_history:
            menu_show_history()

        elif args.clear_history:
            menu_clear_history()

        elif args.tag:
            download_random_by_tag(args.tag, args.min_fav, args.download_num, force=args.force)

        elif args.url:
            print_info(f"开始下载指定 URL: {args.url}")
            download(args.url, force=args.force)

        elif args.random:
            print_info("正在从首页随机选取视频...")
            url = av_recommand()
            print_success(f"选中视频: {url}")
            download(url, force=args.force)

        elif args.all_urls:
            print_info(f"正在获取 {args.all_urls} 下的所有视频链接...")
            urls = movieLinks(args.all_urls)
            print_success(f"获取到 {len(urls)} 个视频")
            print_divider()
            for i, url in enumerate(urls, 1):
                print_info(f"[{i}/{len(urls)}] 正在下载: {url}")
                download(url, force=args.force)
                print_divider()
    else:
        # 交互菜单模式
        show_menu()


if __name__ == '__main__':
    main()

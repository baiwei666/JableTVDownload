# -*- coding: utf-8 -*-
"""
标签随机下载模块
按标签筛选视频，根据收藏数阈值过滤，随机下载指定数量的视频
"""
import re
import random
import time
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from download import download
from ui import (
    console, print_info, print_success, print_warning,
    print_error, print_url, print_divider, print_param_table,
    print_status, create_progress
)


def _create_driver():
    """创建 headless Chrome 实例"""
    options = Options()
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-extensions')
    options.add_argument('--headless')
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
    return webdriver.Chrome(options=options)


def get_tag_video_urls(tag, max_pages=10):
    """
    获取标签下所有视频链接（自动翻页）

    Args:
        tag: 标签 slug，如 'big-tits', 'school-uniform'
        max_pages: 最大翻页数，默认 10

    Returns:
        list[str]: 视频URL列表
    """
    base_url = f'https://jable.tv/tags/{tag}/'
    all_links = []
    seen = set()

    dr = _create_driver()
    try:
        progress = create_progress("获取标签页", color="cyan")
        with progress:
            task = progress.add_task("获取标签页", total=max_pages)

            for page in range(1, max_pages + 1):
                url = f'{base_url}{page}/' if page > 1 else base_url
                progress.update(task, description=f"获取第{page}页", advance=1)
                dr.get(url)
                time.sleep(1)

                soup = BeautifulSoup(dr.page_source, 'html.parser')
                links = []
                for a in soup.select('div.img-box > a'):
                    href = a.get('href')
                    if href and '/videos/' in href and href not in seen:
                        seen.add(href)
                        links.append(href)

                if not links:
                    break

                all_links.extend(links)

                # 检查是否有下一页
                pagination = soup.find('ul', class_='pagination')
                if pagination:
                    page_links = pagination.find_all('a', href=True)
                    next_page = f'{page + 1}/'
                    has_next = any(next_page in a['href'] for a in page_links)
                    if not has_next:
                        break
                else:
                    break
    finally:
        dr.quit()

    return all_links


def get_favorites_count(page_source):
    """
    从视频详情页HTML中提取收藏数

    Args:
        page_source: 页面 HTML 源码

    Returns:
        int: 收藏数，解析失败返回 0
    """
    soup = BeautifulSoup(page_source, 'html.parser')
    fav_btn = soup.find('button', class_='fav')
    if fav_btn:
        text = fav_btn.text.strip()
        digits = re.sub(r'[^\d]', '', text)
        if digits:
            return int(digits)
    return 0


def select_videos_by_favorites(urls, min_fav, count):
    """
    根据收藏数阈值筛选视频，随机选取指定数量

    Args:
        urls: 视频URL列表
        min_fav: 最低收藏数
        count: 需要选取的视频数量

    Returns:
        list[str]: 筛选后的视频URL列表
    """
    if not urls:
        print_warning("没有找到任何视频")
        return []

    random.shuffle(urls)
    selected = []
    checked = 0

    dr = _create_driver()
    try:
        for url in urls:
            if len(selected) >= count:
                break

            checked += 1
            print_status(f"检查收藏数 [{checked}/{len(urls)}]: {url.split('/')[-2]}", "cyan")

            try:
                dr.get(url)
                time.sleep(0.5)
                fav = get_favorites_count(dr.page_source)

                if fav >= min_fav:
                    selected.append(url)
                    print_success(
                        f"[{checked}/{len(urls)}] {url.split('/')[-2]} "
                        f"收藏数: {fav} | 已选中 ({len(selected)}/{count})"
                    )
                else:
                    print_info(
                        f"[{checked}/{len(urls)}] {url.split('/')[-2]} "
                        f"收藏数: {fav} (需 >= {min_fav})"
                    )
            except Exception as e:
                print_warning(f"[{checked}/{len(urls)}] 检查失败: {e}")
                continue

    finally:
        dr.quit()

    if not selected:
        print_warning(f"在 {checked} 个视频中未找到收藏数 >= {min_fav} 的视频")
    elif len(selected) < count:
        print_warning(f"仅找到 {len(selected)} 个符合条件的视频（目标 {count} 个）")

    return selected


# 可用标签列表（共 111 个，从 JableTV 首页自动采集）
AVAILABLE_TAGS = [
    ('10-times-a-day', '一日十回'), ('3p', '3P'), ('Cosplay', 'Cosplay'),
    ('affair', '出轨'), ('age-difference', '年龄差'), ('anal-sex', '肛交'),
    ('avenge', '复仇'), ('bathing-place', '洗浴场'), ('beautiful-butt', '美尻'),
    ('beautiful-leg', '美腿'), ('big-tits', '巨乳'), ('black', '黑人'),
    ('black-pantyhose', '黑丝'), ('blowjob', '口交'), ('bondage', '捆绑'),
    ('breast-milk', '母乳'), ('bunny-girl', '兔女郎'), ('car', '汽车'),
    ('cheongsam', '旗袍'), ('chikan', '痴汉'), ('chizyo', '痴女'),
    ('club-hostess-and-sex-worker', '风俗娘'), ('couple', '情侣'),
    ('crapulence', '泥醉'), ('creampie', '中出'), ('cum-in-mouth', '口爆'),
    ('dainty', '娇小'), ('debut-retires', '处女作/引退作'), ('deep-throat', '深喉'),
    ('detective', '搜查官'), ('doctor', '医生'), ('facial', '颜射'),
    ('female-anchor', '主播'), ('festival', '节日主题'), ('first-night', '处女'),
    ('fishnets', '网袜'), ('flesh-toned-pantyhose', '肉丝'),
    ('flexible-body', '软件'), ('flight-attendant', '空姐'), ('footjob', '脚交'),
    ('fugitive', '逃犯'), ('gang-intrusion', '集团进犯'), ('giant', '巨汉'),
    ('girl', '少女'), ('glasses', '眼镜娘'), ('grip', '刑具'),
    ('groupsex', '多P'), ('gym-room', '健身房'), ('hairless-pussy', '白虎'),
    ('hot-spring', '温泉'), ('housewife', '家政妇'), ('hypnosis', '催眠'),
    ('idol', '偶像'), ('insult', '凌辱'), ('intrusion', '进犯'),
    ('kemonomimi', '兽耳'), ('kimono', '和服'), ('kinship', '亲属'),
    ('kiss', '接吻'), ('knee-socks', '过膝袜'), ('library', '图书馆'),
    ('love-potion', '媚药'), ('magic-mirror', '魔镜号'), ('maid', '女仆'),
    ('masochism-guy', '男M'), ('massage', '按摩'), ('mature-woman', '熟女'),
    ('more-than-4-hours', '4小时以上'), ('ntr', 'NTR'), ('nurse', '护士'),
    ('ol', 'OL'), ('outdoor', '露出'), ('pantyhose', '丝袜'),
    ('piss', '放尿'), ('prison', '监狱'), ('private-cam', '偷拍'),
    ('private-teacher', '家庭教师'), ('quickie', '瞬间插入'),
    ('rainy-day', '下雨天'), ('school', '学校'), ('school-uniform', '校服'),
    ('sex-beside-husband', '夫目前犯'), ('short-hair', '短发'),
    ('small-tits', '贫乳'), ('soapland', '泡姬'), ('spasms', '痉挛'),
    ('sportswear', '运动装'), ('squirting', '潮吹'), ('stockings', '吊带袜'),
    ('store', '便利店'), ('suntan', '黑肉'), ('swimming-pool', '泳池'),
    ('swimsuit', '泳装'), ('tall', '长身'), ('tattoo', '纹身'),
    ('teacher', '老师'), ('team-manager', '球队经理'), ('temptation', '诱惑'),
    ('thanksgiving', '感谢祭'), ('time-stop', '时间停止'), ('tit-wank', '乳交'),
    ('toilet', '厕所'), ('tram', '电车'), ('tune', '调教'),
    ('ugly-man', '丑男'), ('variety-show', '综艺'), ('video-recording', '录像'),
    ('virginity', '童贞'), ('wedding-dress', '婚纱'), ('widow', '未亡人'),
    ('wife', '人妻'),
]


def download_random_by_tag(tag, min_fav=0, count=1, force=False):
    """
    按标签随机下载视频（主入口）

    流程：
    1. 获取标签下所有视频URL
    2. 按收藏数阈值筛选
    3. 随机选取指定数量
    4. 依次下载
    """

    # 显示参数
    print_info("标签筛选下载模式")
    print_param_table([
        ("标签", tag),
        ("最低收藏数", str(min_fav)),
        ("下载数量", str(count)),
    ])

    # Step 1: 获取所有视频链接
    print_info("正在获取标签页视频列表...")
    all_urls = get_tag_video_urls(tag)
    if not all_urls:
        print_warning("标签下没有找到任何视频")
        return

    print_success(f"共获取 {len(all_urls)} 个视频")

    # Step 2: 筛选
    print_divider()
    selected = select_videos_by_favorites(all_urls, min_fav, count)

    if not selected:
        print_warning("没有符合条件的视频可下载")
        return

    print_divider()
    print_success(f"筛选完成: 共选中 [bold]{len(selected)}[/bold] 个视频")

    # Step 3: 依次下载
    print_divider()
    print_info(f"开始下载 {len(selected)} 个视频")
    print_divider()

    for i, url in enumerate(selected, 1):
        print_info(f"[{i}/{len(selected)}] 正在下载: {url}")
        print_url(url)
        try:
            download(url, force=force)
            print_success(f"[{i}/{len(selected)}] 下载完成")
        except Exception as e:
            print_error(f"[{i}/{len(selected)}] 下载失败: {e}")
        print_divider()

import requests
import os
import re
import urllib.request
import m3u8
from config import headers
from crawler import prepareCrawl
from merge import mergeMp4
from encode import ffmpegEncode
from delete import deleteM3u8, deleteMp4
from cover import getCover
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from ui import (
    console, print_step, print_info, print_success,
    print_warning, print_error, print_url, print_divider
)
from history import check_duplicate, prompt_duplicate, add_to_history


def download(url, force=False):
    step = 0

    # ── 查重检查 ──
    urlSplit = url.split('/')
    dirName = urlSplit[-2]
    duplicate = check_duplicate(dirName, url)
    if duplicate:
        if not prompt_duplicate(dirName, duplicate, auto_confirm=force):
            print_info(f"已跳过: {dirName}")
            return
        print_info(f"继续下载: {dirName}")

    # ── Step 1: 初始化 ──
    step += 1
    print_step(step, "初始化")

    print_info(f"视频地址: {url}")
    downloadDir = 'download'
    outputPath = os.path.join(os.getcwd(), downloadDir, dirName, f'{dirName}.mp4')
    if os.path.exists(outputPath):
        print_warning(f"文件已存在，跳过: {outputPath}")
        return
    folderPath = os.path.join(os.getcwd(), downloadDir, dirName)
    os.makedirs(folderPath, exist_ok=True)
    print_success(f"输出目录: {folderPath}")

    # ── Step 2: 获取 m3u8 ──
    step += 1
    print_step(step, "获取 m3u8 播放列表")

    options = Options()
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-extensions')
    options.add_argument('--headless')
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 6.1; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/84.0.4147.125 Safari/537.36"
    )
    dr = webdriver.Chrome(options=options)
    try:
        dr.get(url)
        result = re.search("https://.+m3u8", dr.page_source)
        if not result:
            print_error("未在页面中找到 m3u8 链接")
            return
        m3u8url = result[0]
        print_success("成功找到 m3u8 链接")
        print_url(m3u8url)

        # 保存页面源码以备封面使用
        page_source = dr.page_source
    finally:
        dr.quit()
        print_info("Chrome 浏览器已关闭")

    # 得到 m3u8 基础 URL
    m3u8urlList = m3u8url.split('/')
    m3u8urlList.pop(-1)
    downloadurl = '/'.join(m3u8urlList)

    # 下载 m3u8 文件
    m3u8file = os.path.join(folderPath, dirName + '.m3u8')
    urllib.request.urlretrieve(m3u8url, m3u8file)
    print_info(f"m3u8 文件已保存")

    # ── Step 3: 解析加密信息 ──
    step += 1
    print_step(step, "解析加密信息")

    m3u8obj = m3u8.load(m3u8file)
    m3u8uri = ''
    m3u8iv = ''

    for key in m3u8obj.keys:
        if key:
            m3u8uri = key.uri
            m3u8iv = key.iv

    # 存储 TS 链接
    tsList = []
    for seg in m3u8obj.segments:
        tsUrl = downloadurl + '/' + seg.uri
        tsList.append(tsUrl)

    print_info(f"共 {len(tsList)} 个 TS 片段")

    # 处理 AES 加密
    if m3u8uri:
        m3u8keyurl = downloadurl + '/' + m3u8uri
        response = requests.get(m3u8keyurl, headers=headers, timeout=10)
        contentKey = response.content
        vt = m3u8iv.replace("0x", "")[:16].encode()
        ci_params = {'key': contentKey, 'iv': vt}
        print_info("视频已加密 (AES-128 CBC)，已获取解密密钥")
    else:
        ci_params = None
        print_info("视频未加密")

    # 删除 m3u8 文件（清理）
    deleteM3u8(folderPath)
    print_info("临时 m3u8 文件已清理")

    # ── Step 4: 下载 TS 片段 ──
    step += 1
    print_step(step, "并发下载 TS 片段")
    prepareCrawl(ci_params, folderPath, tsList)

    # ── Step 5: 准备合成清单 ──
    step += 1
    print_step(step, "准备合成清单")
    mergeMp4(folderPath, tsList)

    # ── Step 6: FFmpeg 合成 ──
    step += 1
    print_step(step, "FFmpeg 无损合成")
    ffmpegEncode(folderPath, dirName, 1)

    # ── Step 7: 清理 ──
    step += 1
    print_step(step, "清理临时文件")
    deleteMp4(folderPath)
    print_success("临时 TS 文件已清理")

    # ── Step 8: 获取封面 ──
    step += 1
    print_step(step, "获取封面")
    getCover(html_file=page_source, folder_path=folderPath)

    # ── 记录历史 ──
    add_to_history(dirName, url, outputPath)

    print_divider()
    print_success(f"[bold green]全部完成！视频保存在: {outputPath}[/bold green]")
    print_divider()

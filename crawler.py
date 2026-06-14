import os
import requests
from config import headers
from functools import partial
import concurrent.futures
import time
import copy
import threading
from Crypto.Cipher import AES
from ui import (
    console, print_info, print_success, print_warning,
    print_error, print_divider, print_status, create_progress
)


def scrape(ci_params, folderPath, progress, task_id, lock, session, urls):
    """
    下载单个 TS 片段并解密
    """
    fileName = urls.split('/')[-1][0:-3]
    saveName = os.path.join(folderPath, fileName + ".mp4")

    # 如果文件已存在，进度的 advance 由调用方处理
    try:
        response = session.get(urls, headers=headers, timeout=30)
        if response.status_code == 200:
            content_ts = response.content
            if ci_params:
                ci = AES.new(ci_params['key'], AES.MODE_CBC, ci_params['iv'])
                content_ts = ci.decrypt(content_ts)
            with open(saveName, 'ab') as f:
                f.write(content_ts)

            with lock:
                progress.update(task_id, advance=1)
            return True
    except Exception:
        pass

    return False


def measureSpeed(tsList, sample_count=3):
    """并行测速"""
    sample = tsList[:sample_count]
    times = []
    sizes = []

    def _fetch(url):
        t0 = time.time()
        try:
            with requests.Session() as s:
                response = s.get(url, headers=headers, timeout=15)
            size_kb = len(response.content) / 1024
            return time.time() - t0, size_kb
        except Exception:
            return 2.0, 0

    print_status(f"正在测试网速（抽样 {sample_count} 个片段，并行）")
    with concurrent.futures.ThreadPoolExecutor(max_workers=sample_count) as ex:
        results = list(ex.map(_fetch, sample))
    times = [r[0] for r in results]
    sizes = [r[1] for r in results]

    avg_sec = sum(times) / len(times) if times else 2.0
    avg_speed_kb = sum(sizes) / sum(times) if sum(times) > 0 else 0
    print_info(f"平均网速: {avg_speed_kb:.0f} KB/s ({avg_sec:.2f} 秒/片段)")
    return avg_sec, avg_speed_kb


def prepareCrawl(ci_params, folderPath, tsList):
    downloadList = copy.deepcopy(tsList)
    total = len(downloadList)

    avg_sec_per_ts, avg_speed_kb = measureSpeed(tsList)
    # 提高并发：上限 32、下限 8
    workers = min(32, max(8, int(avg_speed_kb / 200)))
    print_info(f"开始下载 {total} 个片段（使用 {workers} 个线程）")

    estimated_sec = (total * avg_sec_per_ts) / workers
    est_m = int(estimated_sec // 60)
    est_s = int(estimated_sec % 60)
    print_info(f"预计等待时间: {est_m} 分 {est_s} 秒")

    start_time = time.time()
    startCrawl(ci_params, folderPath, downloadList, total, workers)
    end_time = time.time()

    actual_sec = end_time - start_time
    act_m = int(actual_sec // 60)
    act_s = int(actual_sec % 60)
    print_success(f"花费 {act_m} 分 {act_s} 秒 下载完成！")


def startCrawl(ci_params, folderPath, downloadList, total, workers):
    lock = threading.Lock()
    with requests.Session() as session:
        _run_crawl(ci_params, folderPath, downloadList, total, workers, lock, session)


def _run_crawl(ci_params, folderPath, downloadList, total, workers, lock, session):
    round_num = 0

    # 使用 Rich Progress 替代 tqdm
    progress = create_progress(description="下载进度", color="cyan")
    with progress:
        task_id = progress.add_task("下载进度", total=total)

        # 先检查已下载的文件，更新进度
        existing_count = 0
        initial_list = list(downloadList)
        for url in initial_list:
            file_ts = url.split('/')[-1][0:-3] + '.mp4'
            if os.path.exists(os.path.join(folderPath, file_ts)):
                existing_count += 1
                downloadList.remove(url)

        if existing_count > 0:
            progress.update(task_id, advance=existing_count)

        while downloadList:
            round_num += 1
            batch = list(downloadList)

            with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as executor:
                executor.map(
                    partial(scrape, ci_params, folderPath, progress, task_id, lock, session),
                    batch
                )

            # 更新剩余列表：移除已成功下载的
            new_download_list = []
            for url in downloadList:
                file_ts = url.split('/')[-1][0:-3] + '.mp4'
                if not os.path.exists(os.path.join(folderPath, file_ts)):
                    new_download_list.append(url)

            downloadList = new_download_list

            if downloadList:
                print_warning(
                    f"第 {round_num} 轮结束，还有 {len(downloadList)} 个片段失败，准备重试..."
                )
                time.sleep(1)

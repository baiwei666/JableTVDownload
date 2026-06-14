import requests
import os
from bs4 import BeautifulSoup
from ui import print_info, print_success, print_warning


def getCover(html_file, folder_path):
    """下载视频封面图"""
    soup = BeautifulSoup(html_file, "html.parser")
    cover_name = f"{os.path.basename(folder_path)}.jpg"
    cover_path = os.path.join(folder_path, cover_name)

    found = False
    for meta in soup.find_all("meta"):
        meta_content = meta.get("content")
        if not meta_content:
            continue
        if "preview.jpg" not in meta_content:
            continue
        try:
            r = requests.get(meta_content, stream=True)
            with open(cover_path, "wb") as cover_fh:
                r.raw.decode_content = True
                for chunk in r.iter_content(chunk_size=1024):
                    if chunk:
                        cover_fh.write(chunk)
            print_success(f"封面已下载: {cover_name}")
            found = True
        except Exception as e:
            print_warning(f"无法下载封面: {e}")

    if not found:
        print_info("未找到封面图片")

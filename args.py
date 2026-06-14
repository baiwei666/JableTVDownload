import argparse
from bs4 import BeautifulSoup
import random
from config import headers
import re
from selenium import webdriver
from selenium.webdriver.chrome.options import Options


def get_parser():
    parser = argparse.ArgumentParser(description="Jable TV Downloader")
    parser.add_argument("--url", type=str, default="",
                        help="Jable TV URL to download")
    parser.add_argument("--random", type=bool, default=False,
                        help="Enter True for download random video from homepage")
    parser.add_argument("--all-urls", type=str, default="",
                        help="Jable URL contains multiple avs")
    parser.add_argument("--tag", type=str, default="",
                        help="Download random videos by tag (e.g., 'big-tits', 'school-uniform')")
    parser.add_argument("--min-fav", type=int, default=0,
                        help="Minimum favorites count for tag filtering (default: 0)")
    parser.add_argument("--download-num", type=int, default=1,
                        help="Number of videos to download when using --tag (default: 1)")
    parser.add_argument("--list-tags", action="store_true",
                        help="List all available tags and exit")
    parser.add_argument("--force", action="store_true",
                        help="Skip duplicate check and download anyway")
    parser.add_argument("--show-history", action="store_true",
                        help="Show download history")
    parser.add_argument("--clear-history", action="store_true",
                        help="Clear all download history records")

    return parser


def av_recommand():
    url = 'https://jable.tv/'
    options = Options()
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-extensions')
    options.add_argument('--headless')
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    dr = webdriver.Chrome(options=options)
    dr.get(url)
    soup = BeautifulSoup(dr.page_source, 'html.parser')
    dr.quit()
    h6_tags = soup.find_all('h6', class_='title')
    av_list = re.findall(r'https[^"]+', str(h6_tags))
    if not av_list:
        raise RuntimeError('无法从首页提取视频链接，网站结构可能已变更')
    return random.choice(av_list)


# print(av_recommand())

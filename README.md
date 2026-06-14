# JableTV Downloader

<div align="center">

![Python](https://img.shields.io/badge/Python-3.8+-blue)
![License](https://img.shields.io/badge/License-Apache%202.0-green)
![Docker](https://img.shields.io/badge/Docker-Supported-2496ED)
![Kubernetes](https://img.shields.io/badge/K8s-Supported-326CE5)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)

**JableTV 视频下载工具 —— 摆脱在线播放卡顿，一键下载到本地畅快观看**

[English](#english) | [中文](#chinese)

</div>

---

<a name="chinese"></a>

## 📖 项目简介

JableTV Downloader 是一款基于 Python 的 JableTV 视频下载工具。它通过解析网页中的 m3u8 播放列表，实现了多线程并发下载 TS 视频片段，并自动解密（AES-128）、合成与转码，最终输出完整的 MP4 文件。

**本项目改写自 [hcjohn463/JableTVDownload](https://github.com/hcjohn463/JableTVDownload)**，在原项目的基础上进行了大量增强：
- ✨ **全新的交互式终端 UI**：基于 Rich 库的现代化菜单界面
- 🔖 **标签筛选下载**：支持按 111 个标签分类，按收藏数阈值筛选后随机下载
- 📊 **实时进度显示**：下载、合成均带进度条、速度显示和预估时间
- 🐳 **Docker 容器化**：一键部署，无需手动配置环境
- ☸️ **Kubernetes 支持**：完整 K8s Job/PVC/ConfigMap 配置
- 🔄 **智能断点续传**：自动跳过已下载片段，失败自动重试
- 📜 **下载历史管理**：记录下载记录，避免重复下载

---

## ✨ 功能特性

| 功能 | 说明 |
| :--- | :--- |
| 🎯 **指定 URL 下载** | 输入视频链接直接下载 |
| 🎲 **随机推荐下载** | 从首页随机选取热门视频 |
| 🏷️ **标签筛选下载** | 按 111 个标签分类，按收藏数筛选 |
| 👩‍🎤 **演员全集下载** | 批量下载某演员所有视频 |
| 🔐 **自动解密** | 自动识别并解密 AES-128 加密的视频 |
| ⚡ **多线程并发** | 根据网速动态调整并发数（最高 32 线程） |
| 🔄 **失败自动重试** | 下载失败片段自动重试，确保完整性 |
| 🖼️ **封面自动下载** | 自动抓取视频封面图片 |
| 📦 **FFmpeg 无损合成** | 直接复制流，不重新编码，画质无损 |
| 📜 **下载历史记录** | 记录已下载视频，避免重复下载 |
| 🐳 **Docker 支持** | 容器化一键运行 |
| ☸️ **Kubernetes 支持** | 集群化部署下载任务 |

---

## 🚀 快速开始

### 🐳 方式一：Docker 一键启动（推荐）

无需手动安装 ChromeDriver、FFmpeg、Python 环境，全部封装在容器内。

**前置需求：** 安装 [Docker Desktop](https://www.docker.com/products/docker-desktop/)

```bash
# 1. 构建镜像
docker build -t jable-downloader .

# 2. 运行（交互模式，下载文件存至本机 downloads 文件夹）
docker run -it -v D:\downloads:/downloads jable-downloader
```

或使用 Docker Compose：

```bash
docker compose up -d
```

### 💻 方式二：本地安装（Windows）

#### 前置需求

1. 安装 [FFmpeg](https://www.ffmpeg.org/) 并加入系统 PATH
2. 安装 [Chrome 浏览器](https://www.google.com/chrome/)（用于网页解析）

#### 安装步骤

```bash
# 1. 克隆仓库
git clone https://github.com/baiwei666/JableTVDownload.git
cd JableTVDownload

# 2. 创建并激活虚拟环境
python -m venv jable
jable\Scripts\activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 下载 ChromeDriver（或直接运行 INIT.bat 一键安装）
python getchromedriver.py
```

或者直接双击运行 `INIT.bat` 一键完成环境初始化。

#### 运行

```bash
# 方式一：双击 RUN.bat
# 方式二：手动运行
jable\Scripts\activate
python main.py
```

### 🐧 方式三：本地安装（Linux / macOS）

```bash
# 1. 克隆仓库
git clone https://github.com/baiwei666/JableTVDownload.git
cd JableTVDownload

# 2. 创建并激活虚拟环境
python3 -m venv jable
source jable/bin/activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 安装系统依赖
# Ubuntu / Debian:
sudo apt-get install ffmpeg chromium-browser chromium-chromedriver
# macOS:
brew install ffmpeg chromedriver

# 5. 运行
python main.py
```

---

## 📖 使用指南

### 🖥️ 交互菜单模式

直接运行 `python main.py` 进入交互菜单：

```
┌──────────────────────────────────────────────┐
│           JableTV Downloader                 │
│     Japanese Adult Video Download Tool       │
└──────────────────────────────────────────────┘

┌─ 主菜单 ─────────────────────────────────────┐
│  [1] 下载指定 URL                             │
│  [2] 随机下载首页视频                          │
│  [3] 按标签筛选随机下载                        │
│  [4] 批量下载演员所有视频                      │
│  [5] 列出可用标签                              │
│  [6] 查看下载历史                              │
│  [7] 清空下载历史                              │
│  [0] 退出                                     │
└──────────────────────────────────────────────┘
请选择 [0]:
```

### 🎯 命令行参数模式

适用于脚本化、自动化下载场景：

```bash
# 查看帮助
python main.py -h

# 下载指定 URL
python main.py --url https://jable.tv/videos/xxx-000/

# 下载随机热门视频
python main.py --random True

# 按标签下载（如巨乳标签），最低收藏数 500，下载 3 部
python main.py --tag big-tits --min-fav 500 --download-num 3

# 下载演员所有视频
python main.py --all_urls https://jable.tv/actresses/xxx/

# 列出所有可用标签
python main.py --list-tags

# 查看下载历史
python main.py --show-history

# 清空下载历史
python main.py --clear-history

# 强制下载（跳过重复检查）
python main.py --url https://jable.tv/videos/xxx-000/ --force
```

### 🏷️ 标签筛选下载详解

支持 111 个标签分类，覆盖主流内容分类：

1. 在菜单中选择 `[3] 按标签筛选随机下载`
2. 输入标签名（如 `big-tits`、`school-uniform`）
3. 设置最低收藏数（默认 500）
4. 设置下载数量（默认 1）
5. 程序自动翻页采集所有视频 → 按收藏数筛选 → 随机选取目标数量 → 依次下载

**部分可用标签：**

| 标签名 | 说明 | 标签名 | 说明 |
| :--- | :--- | :--- | :--- |
| `big-tits` | 巨乳 | `school-uniform` | 校服 |
| `creampie` | 中出 | `blowjob` | 口交 |
| `anal-sex` | 肛交 | `bondage` | 捆绑 |
| `squirting` | 潮吹 | `pantyhose` | 丝袜 |
| `ntr` | NTR | `wife` | 人妻 |
| `maid` | 女仆 | `nurse` | 护士 |
| `teacher` | 老师 | `cosplay` | Cosplay |
| `swimsuit` | 泳装 | `massage` | 按摩 |

运行 `python main.py --list-tags` 或选择菜单 [5] 查看完整列表。

---

## 📁 项目结构

```
JableTVDownload/
├── main.py                 # 主入口：CLI 参数解析 + 交互菜单
├── args.py                 # 命令行参数解析 & 首页随机推荐
├── download.py             # 核心下载流程（8 个步骤）
├── crawler.py              # 多线程 TS 片段下载 & AES 解密
├── merge.py                # FFmpeg concat 清单生成
├── encode.py               # FFmpeg 无损合成与转码
├── cover.py                # 视频封面下载
├── tag_downloader.py       # 标签筛选 & 随机下载模块
├── history.py              # 下载历史管理（JSON 持久化）
├── ui.py                   # Rich 终端 UI 工具模块
├── movies.py               # 演员页面视频链接采集
├── config.py               # 全局配置（请求头等）
├── delete.py               # 临时文件清理
├── getchromedriver.py      # ChromeDriver 自动下载脚本
│
├── requirements.txt        # Python 依赖清单
├── Dockerfile              # Docker 镜像构建
├── docker-compose.yml      # Docker Compose 配置
├── INIT.bat                # Windows 一键初始化脚本
├── RUN.bat                 # Windows 一键运行脚本
├── LICENSE                 # Apache 2.0 开源协议
│
├── k8s/                    # Kubernetes 部署配置
│   ├── pvc.yaml            # 持久化存储声明
│   ├── configmap.yaml      # 配置映射
│   └── job.yaml            # 下载任务 Job
│
├── img/                    # 截图资源
└── download/               # 下载输出目录（已在 .gitignore 中排除）
```

---

## 🐳 Docker 部署

### 构建镜像

```bash
docker build -t jable-downloader .
```

### 运行容器

```bash
# 交互模式
docker run -it -v D:\downloads:/downloads jable-downloader

# 命令行模式（指定 URL）
docker run -it -e URL="https://jable.tv/videos/xxx-000/" -v D:\downloads:/downloads jable-downloader
```

### Docker Compose

```bash
# 启动
docker compose up -d

# 停止
docker compose down
```

Docker Compose 还包含一个可选的 Redis 服务，为未来多任务排队下载扩展预留。

### 环境变量

| 变量 | 说明 | 默认值 |
| :--- | :--- | :--- |
| `URL` | 视频网页地址 | 空（交互模式） |

---

## ☸️ Kubernetes 部署

适合在 Kubernetes 集群中运行批量下载任务。

```bash
# 1. 创建持久化存储
kubectl apply -f k8s/pvc.yaml

# 2. 配置下载参数
kubectl apply -f k8s/configmap.yaml

# 3. 启动下载任务
kubectl apply -f k8s/job.yaml

# 4. 查看任务状态
kubectl get jobs
kubectl logs -l job-name=jable-download
```

---

## 🛠️ 技术细节

### 下载流程

```
Step 1: 初始化环境 & 创建输出目录
Step 2: 通过 Selenium 获取页面中的 m3u8 链接
Step 3: 解析 m3u8 & 提取 AES 加密信息
Step 4: 多线程并发下载 TS 片段（自动解密）
Step 5: 生成 FFmpeg concat 合成清单
Step 6: FFmpeg 无损合成（copy 模式，不重新编码）
Step 7: 清理临时 TS 文件
Step 8: 自动下载视频封面
```

### 并发策略

- 自动测速：下载前抽样 3 个 TS 片段测速
- 动态并发：根据测速结果自动调整线程数（8～32 线程）
- 失败重试：下载失败片段自动重试，最多重试至全部完成

### 加密处理

- 自动检测视频是否加密（AES-128 CBC）
- 自动从 m3u8 中提取密钥（URI）和初始向量（IV）
- 使用 PyCryptodome 实时解密

---

## ❓ 常见问题

**Q: 下载到一半中断了怎么办？**
A: 重新运行下载命令即可，程序会自动跳过已下载完成的 TS 片段，继续下载未完成的片段。

**Q: 提示 ChromeDriver 找不到？**
A: 运行 `python getchromedriver.py` 自动下载匹配版本的 ChromeDriver，或运行 `INIT.bat` 一键安装。

**Q: 下载速度很慢？**
A: 程序会自动根据网速调整并发线程数。如果仍然很慢，可能是网络环境限制，建议使用 Docker 部署或考虑代理。

**Q: 提示 FFmpeg 未安装？**
A: Docker 方式运行无需安装 FFmpeg。本地运行请从 [ffmpeg.org](https://www.ffmpeg.org/) 下载并加入 PATH。

**Q: 是否支持 macOS / Linux？**
A: 支持，请参考"方式三"的安装步骤。

---

## 📜 更新日志

| 版本 | 日期 | 内容 |
| :--- | :--- | :--- |
| **v2.0** | 2026-03-15 | 🐳 Docker 容器化、☸️ K8s 支持 🎨 Rich UI 重写 🏷️ 标签筛选下载 |
| **v1.11** | 2023-04-19 | 🦕 FFmpeg 自动转档 |
| **v1.10** | 2023-04-19 | 🏹 兼容 Ubuntu Server |
| **v1.9** | 2023-04-15 | 🦅 下載演員所有相關影片 |
| **v1.8** | 2022-01-25 | 🚗 自動抓取封面 |
| **v1.7** | 2021-06-04 | 🐶 更改 m3u8 獲取方法 |
| **v1.6** | 2021-05-28 | 🌏 支援 Unix 系統 |
| **v1.5** | 2021-05-27 | 🍎 更新爬蟲方法 |
| **v1.4** | 2021-05-20 | 🌳 修正編碼問題 |
| **v1.3** | 2021-05-06 | 🌈 增加下載進度提示 |
| **v1.2** | 2021-05-05 | ⭐ 穩定版本 |

---

## 🙏 致谢

本项目改写自 [hcjohn463/JableTVDownload](https://github.com/hcjohn463/JableTVDownload)，感谢原作者的卓越工作。在此基础之上，我们进行了以下增强：

- 使用 **Rich** 库重构终端 UI，提供现代化的交互体验
- 新增 **标签筛选下载** 功能，支持按收藏数阈值筛选
- 新增 **下载历史管理** 模块，支持查重和记录管理
- 优化 **多线程下载引擎**，引入测速和动态并发调整
- 新增 **Docker 容器化** 和 **Kubernetes** 部署支持
- 完整的 **异常处理** 和 **用户提示** 优化

---

## 📄 许可证

本项目基于 [Apache License 2.0](LICENSE) 开源。

---

<a name="english"></a>

## 📖 English Introduction

JableTV Downloader is a Python-based video download tool for JableTV. It parses m3u8 playlists from web pages, downloads TS segments with multi-threading, automatically decrypts (AES-128 CBC), merges, and transcodes into a complete MP4 file.

**This project is a fork/enhanced rewrite of [hcjohn463/JableTVDownload](https://github.com/hcjohn463/JableTVDownload).**

### Key Features

- Interactive terminal UI powered by Rich
- Tag-based filtering (111 tags) with favorite count threshold
- Multi-threaded concurrent downloading (up to 32 threads)
- Automatic AES-128 decryption
- FFmpeg lossless merging (stream copy, no re-encode)
- Download history management with duplicate detection
- Docker & Kubernetes support

### Quick Start (Docker)

```bash
docker build -t jable-downloader .
docker run -it -v D:\downloads:/downloads jable-downloader
```

### CLI Usage

```bash
python main.py --url https://jable.tv/videos/xxx-000/
python main.py --tag big-tits --min-fav 500 --download-num 3
python main.py --list-tags
```

---

<p align="center">
  <b>如果觉得好用，欢迎给个 ⭐ Star 支持！</b>
</p>

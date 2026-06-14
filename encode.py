import os
import subprocess
from ui import (
    console, print_info, print_success, print_warning,
    print_error, create_progress
)


def get_segment_count(folder_path):
    """取得 concat_list.txt 中的片段总数"""
    try:
        with open(os.path.join(folder_path, 'concat_list.txt'), 'r', encoding='utf-8') as f:
            return sum(1 for line in f if line.startswith('file'))
    except Exception:
        return None


def ffmpegEncode(folder_path, file_name, action=1):
    """
    结合合成与快速无损转档
    - 使用 concat demuxer 避免两次读写
    - 不重新压缩画面，画质完全不変
    - 修正音频封装格式（ADTS -> ASC）
    - 加上 faststart
    """
    if action == 0:
        return

    # 使用绝对路径，避免 os.chdir 影响全局 CWD
    concat_list = os.path.join(folder_path, 'concat_list.txt')
    dst = os.path.join(folder_path, f'{file_name}.mp4')

    if not os.path.exists(concat_list):
        print_error(f"找不到合成清单 {concat_list}")
        return

    # 取得片段总数
    total_segments = get_segment_count(folder_path)
    print_info(f"共 {total_segments or '?'} 个片段等待合成")

    cmd = ['ffmpeg', '-y',
           '-f', 'concat',
           '-safe', '0',
           '-i', concat_list,
           '-c', 'copy',
           '-bsf:a', 'aac_adtstoasc',
           '-movflags', '+faststart',
           '-progress', 'pipe:1',
           '-nostats',
           '-loglevel', 'info',
           dst]

    process = subprocess.Popen(cmd, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True,
                                bufsize=1, encoding='utf-8')

    if total_segments:
        progress = create_progress("合成与转档", color="yellow")
        with progress:
            task = progress.add_task("合成与转档", total=total_segments)
            processed_segments = 0

            for line in process.stdout:
                if 'Opening' in line and 'for reading' in line:
                    processed_segments += 1
                    if processed_segments <= total_segments:
                        progress.update(task, advance=1)

                if 'frame=' in line:
                    try:
                        parts = line.split('=')
                        if len(parts) > 1:
                            frame_val = parts[1].split()[0]
                            if frame_val.isdigit():
                                progress.update(task, description=f"合成与转档 (帧:{frame_val})")
                    except Exception:
                        pass

                if line.startswith('progress=end'):
                    if processed_segments < total_segments:
                        progress.update(task, advance=total_segments - processed_segments)
    else:
        # 没有总数信息时用 spinner
        with console.status("[bold yellow]正在合成与转档...") as status:
            for line in process.stdout:
                if 'Opening' in line and 'for reading' in line:
                    status.update(f"[bold yellow]正在合成与转档... (已处理片段)")
                if line.startswith('progress=end'):
                    break

    process.wait()

    if process.returncode == 0:
        if os.path.exists(concat_list):
            os.remove(concat_list)
        print_success("合成与转档成功!")
    else:
        print_error("合成与转档失败!")

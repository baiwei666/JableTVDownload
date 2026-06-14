import os
import time
from ui import print_info, print_success, print_warning


def mergeMp4(folderPath, tsList):
    """生成 FFmpeg concat 用的清单文件"""
    start_time = time.time()
    concat_list_path = os.path.join(folderPath, 'concat_list.txt')

    print_info("正在准备合成清单...")
    total = len(tsList)
    missing = 0
    with open(concat_list_path, 'w', encoding='utf-8') as f:
        for i in range(total):
            file = tsList[i].split('/')[-1][0:-3] + '.mp4'
            full_path = os.path.join(folderPath, file)
            if os.path.exists(full_path):
                f.write(f"file '{file}'\n")
            else:
                missing += 1
                print_warning(f"缺少片段 {file}")

    elapsed = time.time() - start_time
    print_success(f"合成清单准备完成: {total - missing}/{total} 片段 ({elapsed:.2f}秒)")

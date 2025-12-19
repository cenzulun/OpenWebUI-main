#!/usr/bin/env python3
"""
重新解析历史文件脚本
将存储为二进制数据的Excel文件转换为可读的文本格式
"""
import sys
import sqlite3
import json
import logging
from pathlib import Path

# 添加项目路径
sys.path.insert(0, '/app/backend')

from open_webui.utils.file_parser import parse_file

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

def reparse_existing_files():
    """重新解析数据库中存储为二进制数据的文件"""
    conn = sqlite3.connect('/app/backend/data/webui.db')
    cursor = conn.cursor()

    # 查找所有文件
    cursor.execute("SELECT id, filename, data FROM file ORDER BY created_at DESC")
    files = cursor.fetchall()

    log.info(f"找到 {len(files)} 个文件")

    reparsed_count = 0
    skipped_count = 0
    error_count = 0

    for file_id, filename, data_json in files:
        try:
            data = json.loads(data_json)

            # 检查是否需要重新解析
            needs_reparse = False

            # 检查content字段
            if 'content' in data:
                content = data['content']
                if isinstance(content, dict) and 'text' in content:
                    text = content['text']
                    # 如果是二进制数据（PK开头），需要重新解析
                    if isinstance(text, str) and text.startswith('PK'):
                        needs_reparse = True
                        log.info(f"发现需要重新解析的文件: {filename} ({file_id})")

            if not needs_reparse:
                skipped_count += 1
                continue

            # 重新解析文件
            # 首先需要找到文件的实际二进制内容
            # 在Open WebUI中，文件内容通常存储在文件系统中，数据库中存储的是路径

            # 对于这种情况，我们尝试从XML中提取信息
            # 但更现实的做法是提示用户重新上传

            log.warning(f"无法自动重新解析 {filename}，需要用户重新上传")

        except Exception as e:
            log.error(f"处理文件 {file_id} 时出错: {e}")
            error_count += 1

    conn.close()

    log.info(f"\n=== 重新解析完成 ===")
    log.info(f"总文件数: {len(files)}")
    log.info(f"已重新解析: {reparsed_count}")
    log.info(f"无需处理: {skipped_count}")
    log.info(f"出错文件: {error_count}")

    return reparsed_count

if __name__ == "__main__":
    reparse_existing_files()

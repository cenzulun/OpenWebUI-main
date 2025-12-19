"""
智能上下文管理插件

根据文件大小和模型上下文限制，智能选择处理策略：
- 小文件：直接全文传递
- 大文件：保守压缩或分段处理
"""
from .plugin import SmartContextExtension

def create_extension():
    return SmartContextExtension()

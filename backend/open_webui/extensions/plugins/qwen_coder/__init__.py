"""
Qwen2.5-Coder 插件

使用 Qwen2.5-Coder 进行代码分析和处理
"""
from .plugin import QwenCoderExtension

def create_extension():
    """创建扩展实例"""
    return QwenCoderExtension()

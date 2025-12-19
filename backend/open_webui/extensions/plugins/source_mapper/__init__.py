"""
原文回溯插件

提供压缩内容到原文的映射和回溯功能
"""
from .plugin import SourceMapperExtension

def create_extension():
    """创建扩展实例"""
    return SourceMapperExtension()

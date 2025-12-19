"""
LLMLingua 智能压缩插件

使用 LLMLingua 进行文档内容压缩，支持分层压缩和原文回溯
"""
from .plugin import LLMLinguaExtension

def create_extension():
    """创建扩展实例"""
    return LLMLinguaExtension()

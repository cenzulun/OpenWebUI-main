"""
安全代码执行插件

提供安全的代码执行环境，支持沙箱和 Jupyter 集成
"""
from .plugin import CodeExecutorExtension

def create_extension():
    """创建扩展实例"""
    return CodeExecutorExtension()

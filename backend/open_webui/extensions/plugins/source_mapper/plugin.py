"""
原文回溯插件

提供压缩内容到原文的映射和回溯功能
"""
import json
import logging
from typing import Optional, List, Dict, Any
from ...base import ExtensionBase, ExtensionResult, ExtensionPriority, ProcessingContext

log = logging.getLogger(__name__)

class SourceMapperExtension(ExtensionBase):
    """原文回溯扩展"""

    def __init__(self):
        self._source_maps: Dict[str, dict] = {}

    @property
    def id(self) -> str:
        return "source_mapper"

    @property
    def name(self) -> str:
        return "原文回溯器"

    @property
    def priority(self) -> ExtensionPriority:
        return ExtensionPriority.LOW

    @property
    def supported_file_types(self) -> List[str]:
        return ['*']  # 支持所有文件类型

    @property
    def enabled(self) -> bool:
        return True  # 默认启用

    def should_process(self, context: ProcessingContext) -> bool:
        """总是处理，为其他扩展提供源映射支持"""
        return True

    def pre_process(self, context: ProcessingContext, config: dict) -> Optional[ExtensionResult]:
        """保存源映射"""
        # 检查是否有其他扩展生成的源映射
        for ext_id, ext_data in context.extension_data.items():
            if isinstance(ext_data, dict) and 'source_map' in ext_data:
                # 保存源映射
                file_id = getattr(context.file_item, 'id', 'unknown') if context.file_item else 'unknown'
                self._source_maps[file_id] = ext_data['source_map']

        return None  # 不需要返回值

    def traceback(self, file_id: str, compressed_text: str, context_window: int = 100) -> Dict[str, Any]:
        """根据压缩文本回溯原文"""
        if file_id not in self._source_maps:
            return {'error': 'Source map not found for this file'}

        source_map = self._source_maps[file_id]

        # 查找压缩文本位置
        position = self._find_text_position(source_map, compressed_text)

        if position is None:
            return {'error': 'Text not found in compressed content'}

        # 回溯原文
        original_text = self._get_original_range(source_map, position, position + len(compressed_text))

        # 获取上下文
        context = self._get_context(source_map, original_text, context_window)

        return {
            'original_text': original_text,
            'context_before': context['before'],
            'context_after': context['after'],
            'layer': self._identify_layer(source_map, position)
        }

    def _find_text_position(self, source_map: dict, text: str) -> Optional[int]:
        """查找文本在压缩内容中的位置"""
        # 简单实现：在第一层中查找
        if 'layers' in source_map:
            for layer_name, layer_data in source_map['layers'].items():
                content = layer_data.get('content', '')
                pos = content.find(text)
                if pos != -1:
                    return pos
        return None

    def _get_original_range(self, source_map: dict, start: int, end: int) -> str:
        """根据压缩位置获取原文"""
        # 简单实现：使用 word_map 进行映射
        if 'word_map' in source_map:
            # 这里需要更复杂的映射逻辑
            # 暂时返回简化版本
            return f"[Original content for range {start}-{end}]"

        # 如果有分层结构
        if 'layers' in source_map:
            for layer_name, layer_data in source_map['layers'].items():
                layer_content = layer_data.get('content', '')
                if start < len(layer_content):
                    actual_end = min(end, len(layer_content))
                    return layer_content[start:actual_end]

        return ""

    def _get_context(self, source_map: dict, text: str, window: int) -> dict:
        """获取上下文"""
        # 简单实现
        return {'before': '', 'after': ''}

    def _identify_layer(self, source_map: dict, position: int) -> str:
        """识别文本所在的层"""
        if 'layers' in source_map:
            for layer_name, layer_data in source_map['layers'].items():
                layer_content = layer_data.get('content', '')
                if position < len(layer_content):
                    return layer_name
        return 'unknown'

    def get_description(self) -> str:
        return "提供压缩内容到原文的映射和回溯功能"

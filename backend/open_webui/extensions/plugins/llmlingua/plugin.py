"""
LLMLingua 智能压缩插件

使用 LLMLingua 进行文档内容压缩，支持分层压缩和原文回溯
"""
import asyncio
import logging
from typing import Optional, List, Dict, Tuple
from ...base import ExtensionBase, ExtensionResult, ExtensionPriority, ProcessingContext

log = logging.getLogger(__name__)

class LLMLinguaExtension(ExtensionBase):
    """LLMLingua 内容压缩扩展"""

    def __init__(self):
        self._compressor = None

    @property
    def id(self) -> str:
        return "llmlingua"

    @property
    def name(self) -> str:
        return "LLMLingua 智能压缩"

    @property
    def priority(self) -> ExtensionPriority:
        return ExtensionPriority.NORMAL

    @property
    def supported_file_types(self) -> List[str]:
        return ['txt', 'md', 'rst', 'markdown']

    @property
    def enabled(self) -> bool:
        return False

    def _ensure_compressor(self, config: dict):
        """确保压缩器已加载"""
        if self._compressor is None:
            try:
                from llmlingua import PromptCompressor
                # LLMLingua 2.0 API - 使用 model_name 参数
                model_name = config.get('model_name', 'microsoft/llmlingua-2-xlm-roberta-large-meetingbank')
                self._compressor = PromptCompressor(
                    model_name=model_name,
                    use_llmlingua2=True
                )
                log.info(f"LLMLingua compressor initialized with model: {model_name}")
            except ImportError:
                log.warning("LLMLingua not installed, skipping compression")
                raise
            except Exception as e:
                log.warning(f"LLMLingua initialization failed: {e}")
                raise

    def should_process(self, context: ProcessingContext) -> bool:
        """判断是否应该处理此文件"""
        if not context.file or not context.file.filename:
            return False

        ext = context.file.filename.split('.')[-1].lower()

        # 检查文件大小（只有大文件才压缩）
        try:
            if context.file_path and context.file_path != "":
                import os
                file_size = os.path.getsize(context.file_path)
                min_size = context.file_metadata.get('compression_min_size', 1000)
                return ext in self.supported_file_types and file_size > min_size
            else:
                # 没有文件路径时，检查 file_content 长度
                content = getattr(context, 'file_content', '')
                min_size = context.file_metadata.get('compression_min_size', 1000)
                return ext in self.supported_file_types and len(content) > min_size
        except Exception as e:
            log.warning(f"Error checking file size: {e}")
            return ext in self.supported_file_types

    def pre_process(self, context: ProcessingContext, config: dict) -> Optional[ExtensionResult]:
        """执行分层压缩"""
        try:
            self._ensure_compressor(config)

            with open(context.file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # 检查是否为空内容
            if not content.strip():
                return ExtensionResult(
                    success=True,
                    metadata={'skipped': True, 'reason': 'empty_content'}
                )

            # 执行分层压缩
            if config.get('hierarchical', True):
                result = self._hierarchical_compress(content, config)
            else:
                result = self._simple_compress(content, config)

            return result

        except Exception as e:
            log.error(f"LLMLingua compression failed: {e}")
            return ExtensionResult(
                success=False,
                warnings=[f"Compression failed: {str(e)}"]
            )

    def _hierarchical_compress(self, content: str, config: dict) -> ExtensionResult:
        """分层压缩实现"""
        ratio = config.get('compression_ratio', 0.5)

        # 创建层次结构
        layers = {
            'document': content,
            'sections': self._extract_sections(content),
            'key_points': self._extract_key_points(content),
        }

        # 过滤空层
        layers = {k: v for k, v in layers.items() if v.strip()}

        if not layers:
            return ExtensionResult(
                success=True,
                metadata={'skipped': True, 'reason': 'no_content_to_compress'}
            )

        # 不同层使用不同压缩率
        layer_ratios = {
            'key_points': ratio * 0.95,   # 关键点几乎不压缩
            'sections': ratio * 0.8,      # 章节保留更多
            'document': ratio * 0.6,      # 文档层压缩更多
        }

        compressed_layers = {}
        source_mappings = []

        for layer_name, layer_content in layers.items():
            layer_ratio = layer_ratios.get(layer_name, ratio)

            result = self._compressor.compress_prompt(
                context=[layer_content],
                rate=layer_ratio,
                return_word_map=True
            )

            compressed_layers[layer_name] = result['compressed_prompt']
            source_mappings.append({
                'layer': layer_name,
                'original_length': len(layer_content),
                'compressed_length': len(result['compressed_prompt']),
                'word_map': result.get('word_map', {})
            })

        # 构建源映射
        source_map = SourceMapBuilder.build(content, compressed_layers, source_mappings)

        # 组合压缩内容
        combined = self._combine_layers(compressed_layers, config.get('layer_order',
            ['key_points', 'sections', 'document']))

        return ExtensionResult(
            success=True,
            compressed_content=combined,
            source_map=source_map,
            metadata={
                'compression_type': 'hierarchical',
                'original_length': len(content),
                'compressed_length': len(combined),
                'compression_ratio': len(combined) / len(content) if content else 0,
                'layers': list(compressed_layers.keys()),
            },
            data={
                'layer_contents': compressed_layers,
                'layer_stats': {
                    name: {
                        'original': len(layers.get(name, '')),
                        'compressed': len(compressed_layers.get(name, '')),
                        'ratio': len(compressed_layers.get(name, '')) / len(layers.get(name, '')) if layers.get(name, '') else 0
                    }
                    for name in layers
                }
            }
        )

    def _simple_compress(self, content: str, config: dict) -> ExtensionResult:
        """简单压缩（无分层）"""
        ratio = config.get('compression_ratio', 0.5)

        result = self._compressor.compress_prompt(
            context=[content],
            rate=ratio,
            return_word_map=True
        )

        compressed = result['compressed_prompt']
        source_map = SourceMapBuilder.build_simple(
            content,
            compressed,
            result.get('word_map', {})
        )

        return ExtensionResult(
            success=True,
            compressed_content=compressed,
            source_map=source_map,
            metadata={
                'compression_type': 'simple',
                'original_length': len(content),
                'compressed_length': len(compressed),
                'compression_ratio': len(compressed) / len(content) if content else 0,
            }
        )

    def _extract_sections(self, content: str) -> str:
        """提取章节标题"""
        import re
        sections = re.findall(r'^#{1,6}\s+.+$', content, re.MULTILINE)
        return '\n'.join(sections)

    def _extract_key_points(self, content: str) -> str:
        """提取关键点"""
        import re
        patterns = [
            r'^\s*[-*]\s+.+$',    # 列表项
            r'^\s*\d+\.\s+.+$',   # 编号列表
            r'\*\*.+?\*\*',       # 加粗文本
            r'`.+?`',            # 行内代码
        ]

        key_points = []
        for pattern in patterns:
            matches = re.findall(pattern, content, re.MULTILINE)
            key_points.extend(matches[:20])  # 限制数量

        return '\n'.join(key_points)

    def _combine_layers(self, layers: Dict[str, str], order: List[str]) -> str:
        """按顺序组合层"""
        parts = []
        for layer_name in order:
            if layer_name in layers and layers[layer_name]:
                parts.append(f"[{layer_name.upper()}]\n{layers[layer_name]}")
        return '\n\n'.join(parts)

    def get_default_config(self) -> dict:
        return {
            'model_name': 'microsoft/llmlingua-2',
            'compression_ratio': 0.5,
            'hierarchical': True,
            'layer_order': ['key_points', 'sections', 'document'],
            'preserve_code_blocks': True,
        }

    def get_description(self) -> str:
        return "使用 LLMLingua 进行智能文档压缩，支持分层压缩和原文回溯"

class SourceMapBuilder:
    """源映射构建器"""

    @staticmethod
    def build(original: str, layers: Dict[str, str], mappings: list) -> dict:
        """构建分层源映射"""
        return {
            'type': 'hierarchical',
            'original_hash': hash(original),
            'original_length': len(original),
            'layers': {
                name: {
                    'content': content,
                    'mapping': next(
                        (m['word_map'] for m in mappings if m['layer'] == name),
                        {}
                    )
                }
                for name, content in layers.items()
            }
        }

    @staticmethod
    def build_simple(original: str, compressed: str, word_map: dict) -> dict:
        """构建简单源映射"""
        return {
            'type': 'simple',
            'original_hash': hash(original),
            'original_length': len(original),
            'compressed_length': len(compressed),
            'word_map': word_map
        }

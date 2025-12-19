"""
智能上下文管理插件

根据文件大小和模型上下文限制，智能选择处理策略
"""
import logging
from typing import Optional, List, Dict, Any
from ...base import ExtensionBase, ExtensionResult, ExtensionPriority, ProcessingContext

log = logging.getLogger(__name__)


class SmartContextExtension(ExtensionBase):
    """智能上下文管理扩展"""

    # Token 估算：中文约 1.5 字符/token，英文约 4 字符/token
    # 保守估算使用 2 字符/token
    CHARS_PER_TOKEN = 2

    @property
    def id(self) -> str:
        return "smart_context"

    @property
    def name(self) -> str:
        return "智能上下文管理"

    @property
    def priority(self) -> ExtensionPriority:
        return ExtensionPriority.HIGH

    @property
    def supported_file_types(self) -> List[str]:
        # 支持所有文本类文件
        return ['txt', 'md', 'csv', 'json', 'xml', 'yaml', 'yml',
                'py', 'js', 'ts', 'java', 'cpp', 'c', 'go', 'rs',
                'html', 'css', 'sql', 'sh', 'bat', 'log', 'conf', 'ini']

    @property
    def enabled(self) -> bool:
        return True

    def should_process(self, context: ProcessingContext) -> bool:
        """判断是否应该处理"""
        if not context.file or not context.file.filename:
            return False
        ext = context.file.filename.split('.')[-1].lower()
        # 对于所有文件类型都进行大小检测
        return True

    def pre_process(self, context: ProcessingContext, config: dict) -> Optional[ExtensionResult]:
        """智能处理文件内容"""
        try:
            # 获取配置
            max_context_tokens = config.get('max_context_tokens', 128000)
            safe_threshold = config.get('safe_threshold', 0.75)  # 安全阈值 75%
            warning_threshold = config.get('warning_threshold', 0.9)  # 警告阈值 90%

            safe_tokens = int(max_context_tokens * safe_threshold)
            warning_tokens = int(max_context_tokens * warning_threshold)

            # 获取文件内容
            content = self._get_file_content(context)
            if not content:
                return ExtensionResult(
                    success=True,
                    metadata={'skipped': True, 'reason': 'no_content'}
                )

            # 估算 token 数
            estimated_tokens = len(content) // self.CHARS_PER_TOKEN
            content_size_kb = len(content.encode('utf-8')) / 1024

            log.info(f"Smart context: file size={content_size_kb:.1f}KB, "
                     f"estimated_tokens={estimated_tokens}, max={max_context_tokens}")

            # 策略选择
            if estimated_tokens <= safe_tokens:
                # 安全区：直接全文
                strategy = 'full_content'
                processed_content = content
                warnings = []

            elif estimated_tokens <= warning_tokens:
                # 警告区：全文但提示用户
                strategy = 'full_content_with_warning'
                processed_content = content
                warnings = [
                    f"⚠️ 文件较大 ({content_size_kb:.1f}KB, ~{estimated_tokens} tokens)，"
                    f"接近模型上下文限制 ({max_context_tokens} tokens)，可能影响对话质量"
                ]

            else:
                # 超限区：需要压缩或分段
                strategy = 'chunked'
                processed_content, chunk_info = self._smart_chunk(
                    content, safe_tokens, config
                )
                warnings = [
                    f"⚠️ 文件过大 ({content_size_kb:.1f}KB, ~{estimated_tokens} tokens)，"
                    f"已智能分段处理，当前显示第 {chunk_info['current']}/{chunk_info['total']} 段"
                ]

            return ExtensionResult(
                success=True,
                metadata={
                    'smart_context': {
                        'strategy': strategy,
                        'original_size_kb': content_size_kb,
                        'estimated_tokens': estimated_tokens,
                        'max_context_tokens': max_context_tokens,
                        'processed': strategy != 'full_content'
                    }
                },
                data={
                    'full_content': processed_content,
                    'original_tokens': estimated_tokens,
                    'strategy': strategy,
                },
                warnings=warnings
            )

        except Exception as e:
            log.error(f"Smart context processing failed: {e}")
            return ExtensionResult(
                success=False,
                warnings=[f"智能上下文处理失败: {str(e)}"]
            )

    def _get_file_content(self, context: ProcessingContext) -> str:
        """获取文件内容"""
        # 优先从 context.file_content 获取
        if hasattr(context, 'file_content') and context.file_content:
            return context.file_content

        # 尝试从文件路径读取
        if context.file_path and context.file_path != "":
            try:
                with open(context.file_path, 'r', encoding='utf-8') as f:
                    return f.read()
            except Exception as e:
                log.warning(f"Could not read file {context.file_path}: {e}")

        return ""

    def _smart_chunk(self, content: str, max_tokens: int, config: dict) -> tuple:
        """智能分段处理"""
        max_chars = max_tokens * self.CHARS_PER_TOKEN

        # 按段落分割
        paragraphs = content.split('\n\n')

        chunks = []
        current_chunk = []
        current_size = 0

        for para in paragraphs:
            para_size = len(para)
            if current_size + para_size > max_chars and current_chunk:
                chunks.append('\n\n'.join(current_chunk))
                current_chunk = [para]
                current_size = para_size
            else:
                current_chunk.append(para)
                current_size += para_size

        if current_chunk:
            chunks.append('\n\n'.join(current_chunk))

        # 返回第一段（后续可以通过交互获取其他段）
        chunk_info = {
            'current': 1,
            'total': len(chunks),
            'chunks': chunks  # 存储所有分段供后续使用
        }

        return chunks[0] if chunks else content, chunk_info

    def get_default_config(self) -> dict:
        return {
            'max_context_tokens': 128000,  # 模型最大上下文
            'safe_threshold': 0.75,        # 安全阈值（75%以下直接传）
            'warning_threshold': 0.9,      # 警告阈值（90%以下带警告传）
            'compression_enabled': True,    # 是否启用压缩
            'compression_ratio': 0.7,      # 压缩比例（保留70%）
        }

    def get_description(self) -> str:
        return "智能管理上下文长度，确保数据完整性的同时避免超过模型限制"

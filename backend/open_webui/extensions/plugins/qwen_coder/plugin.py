"""
Qwen2.5-Coder 代码分析插件

使用 Qwen2.5-Coder 模型分析代码文件，生成代码结构、质量评分和建议
"""
import asyncio
import aiohttp
import logging
from typing import Optional, List
from ...base import ExtensionBase, ExtensionResult, ExtensionPriority, ProcessingContext

log = logging.getLogger(__name__)

class QwenCoderExtension(ExtensionBase):
    """Qwen2.5-Coder 代码分析扩展"""

    @property
    def id(self) -> str:
        return "qwen_coder"

    @property
    def name(self) -> str:
        return "Qwen2.5-Coder 代码分析"

    @property
    def priority(self) -> ExtensionPriority:
        return ExtensionPriority.HIGH  # 高优先级，先执行

    @property
    def supported_file_types(self) -> List[str]:
        return ['py', 'js', 'ts', 'java', 'cpp', 'c', 'go', 'rs', 'rb', 'php', 'kt', 'swift']

    @property
    def enabled(self) -> bool:
        return False  # 默认禁用，需要通过环境变量启用

    def should_process(self, context: ProcessingContext) -> bool:
        """判断是否应该处理此文件"""
        if not context.file or not context.file.filename:
            return False

        # 检查文件扩展名
        ext = context.file.filename.split('.')[-1].lower()
        return ext in self.supported_file_types

    def pre_process(self, context: ProcessingContext, config: dict) -> Optional[ExtensionResult]:
        """使用 Qwen2.5-Coder 分析代码"""
        try:
            # 检查文件路径是否存在
            if not context.file_path or context.file_path == "":
                # 如果没有文件路径，尝试从 file_content 获取内容
                content = getattr(context, 'file_content', '')
                if not content:
                    log.warning("No file path or content available for Qwen analysis")
                    return ExtensionResult(
                        success=True,
                        metadata={'skipped': True, 'reason': 'no_content'}
                    )
            else:
                # 尝试读取文件
                try:
                    with open(context.file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                except Exception as e:
                    log.warning(f"Could not read file {context.file_path}: {e}")
                    # 尝试从 file_content 获取
                    content = getattr(context, 'file_content', '')
                    if not content:
                        return ExtensionResult(
                            success=True,
                            metadata={'skipped': True, 'reason': 'file_not_readable'}
                        )

            # 检查文件大小（避免处理过大的文件）
            max_size = config.get('max_file_size', 50000)
            if len(content) > max_size:
                log.info(f"File too large ({len(content)} chars), skipping analysis")
                return ExtensionResult(
                    success=True,
                    metadata={'skipped': True, 'reason': 'file_too_large'}
                )

            # 运行异步分析
            analysis = asyncio.run(self._analyze_code(content, config))

            # 获取文件名（如果存在）
            filename = getattr(context.file, 'filename', '') if context.file else ''
            language = self._detect_language(filename) if filename else 'unknown'

            return ExtensionResult(
                success=True,
                metadata={
                    'qwen_analysis': analysis,
                    'code_language': language,
                    'analysis_version': 'qwen2.5-coder'
                },
                data={
                    'functions': analysis.get('functions', []),
                    'classes': analysis.get('classes', []),
                    'imports': analysis.get('imports', []),
                    'quality_score': analysis.get('quality_score', 0),
                    'security_issues': analysis.get('security_issues', []),
                    'suggestions': analysis.get('suggestions', []),
                }
            )

        except Exception as e:
            log.error(f"Qwen analysis failed: {e}")
            return ExtensionResult(
                success=False,
                warnings=[f"Qwen analysis failed: {str(e)}"]
            )

    async def _analyze_code(self, content: str, config: dict) -> dict:
        """使用 Qwen2.5-Coder 分析代码"""
        ollama_url = config.get('ollama_url', 'http://localhost:11434')
        model_id = config.get('model_id', 'qwen2.5-coder:7b')
        max_content = config.get('max_content_length', 10000)

        # 截取内容（避免超出模型上下文限制）
        analysis_content = content[:max_content]

        prompt = f"""请分析以下代码并以JSON格式返回结果，包含以下字段：
1. functions: 函数列表（每个包含name, params, return_type, description）
2. classes: 类列表（每个包含name, methods, properties）
3. imports: 导入的模块列表
4. quality_score: 代码质量评分(1-10)
5. security_issues: 安全问题列表
6. suggestions: 改进建议列表
7. complexity: 复杂度评估

请只返回有效的JSON，不要其他内容。

代码：
```
{analysis_content}
```"""

        async with aiohttp.ClientSession() as session:
            try:
                async with session.post(
                    f"{ollama_url}/api/generate",
                    json={
                        "model": model_id,
                        "prompt": prompt,
                        "stream": False,
                        "format": "json"
                    },
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        analysis = self._parse_analysis(result.get('response', '{}'))
                        return analysis
                    else:
                        log.error(f"API error: {response.status}")
                        return {'error': f'API error: {response.status}'}
            except Exception as e:
                log.error(f"Request failed: {e}")
                return {'error': str(e)}

    def _parse_analysis(self, response: str) -> dict:
        """解析分析结果"""
        import json
        try:
            # 尝试直接解析 JSON
            return json.loads(response)
        except json.JSONDecodeError:
            # 如果解析失败，尝试提取 JSON 部分
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                try:
                    return json.loads(json_match.group())
                except:
                    pass
            return {'raw_response': response}

    def _detect_language(self, filename: str) -> str:
        """检测编程语言"""
        ext_map = {
            'py': 'python',
            'js': 'javascript',
            'ts': 'typescript',
            'java': 'java',
            'cpp': 'cpp',
            'c': 'c',
            'go': 'go',
            'rs': 'rust',
            'rb': 'ruby',
            'php': 'php',
            'kt': 'kotlin',
            'swift': 'swift',
        }
        ext = filename.split('.')[-1].lower()
        return ext_map.get(ext, 'unknown')

    def get_default_config(self) -> dict:
        return {
            'ollama_url': 'http://localhost:11434',
            'model_id': 'qwen2.5-coder:7b',
            'max_file_size': 50000,
            'max_content_length': 10000,
            'timeout': 60,
            'analyze_security': True,
            'generate_documentation': False,
        }

    def get_description(self) -> str:
        return "使用 Qwen2.5-Coder 模型分析代码文件，提供代码结构、质量评分和安全建议"

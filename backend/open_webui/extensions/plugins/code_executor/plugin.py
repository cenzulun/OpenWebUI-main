"""
安全代码执行插件

提供安全的代码执行环境，支持沙箱和 Jupyter 集成
"""
import ast
import hashlib
import asyncio
import logging
from typing import Optional, List, Dict, Any
from ...base import ExtensionBase, ExtensionResult, ExtensionPriority, ProcessingContext

log = logging.getLogger(__name__)

class CodeExecutorExtension(ExtensionBase):
    """安全代码执行扩展"""

    @property
    def id(self) -> str:
        return "code_executor"

    @property
    def name(self) -> str:
        return "安全代码执行器"

    @property
    def priority(self) -> ExtensionPriority:
        return ExtensionPriority.BACKGROUND  # 较低优先级

    @property
    def supported_file_types(self) -> List[str]:
        return ['py', 'js']

    @property
    def enabled(self) -> bool:
        return False

    def should_process(self, context: ProcessingContext) -> bool:
        """只有明确标记为可执行的代码才处理"""
        return context.file_metadata.get('execute_code', False)

    def pre_process(self, context: ProcessingContext, config: dict) -> Optional[ExtensionResult]:
        """执行代码"""
        try:
            # 获取代码内容
            if context.file_path and context.file_path != "":
                try:
                    with open(context.file_path, 'r', encoding='utf-8') as f:
                        code = f.read()
                except Exception as e:
                    log.warning(f"Could not read file {context.file_path}: {e}")
                    code = getattr(context, 'file_content', '')
                    if not code:
                        return ExtensionResult(
                            success=True,
                            metadata={'skipped': True, 'reason': 'no_code_content'}
                        )
            else:
                code = getattr(context, 'file_content', '')
                if not code:
                    return ExtensionResult(
                        success=True,
                        metadata={'skipped': True, 'reason': 'no_code_content'}
                    )

            # 1. 安全验证
            security_check = self._security_check(code, config)
            if not security_check['safe']:
                return ExtensionResult(
                    success=False,
                    metadata={'security_violation': security_check['reason']},
                    warnings=[f"Security check failed: {security_check['reason']}"]
                )

            # 2. 签名验证（如果需要）
            if config.get('require_signature', False):
                signature = context.file_metadata.get('code_signature')
                if not self._verify_signature(code, signature, config.get('secret_key')):
                    return ExtensionResult(
                        success=False,
                        warnings=["Invalid code signature"]
                    )

            # 3. 执行代码
            execution_result = asyncio.run(
                self._execute_code(code, config, context)
            )

            return ExtensionResult(
                success=execution_result.get('success', False),
                metadata={
                    'execution_completed': True,
                    'execution_time': execution_result.get('execution_time', 0),
                    'code_hash': hashlib.sha256(code.encode()).hexdigest(),
                },
                data={
                    'stdout': execution_result.get('stdout', ''),
                    'stderr': execution_result.get('stderr', ''),
                    'result': execution_result.get('result'),
                },
                warnings=execution_result.get('warnings', [])
            )

        except Exception as e:
            log.error(f"Code execution failed: {e}")
            return ExtensionResult(
                success=False,
                warnings=[f"Code execution failed: {str(e)}"]
            )

    def _security_check(self, code: str, config: dict) -> dict:
        """AST 级别安全检查"""
        allowed_modules = set(config.get('allowed_modules', [
            'math', 'json', 'datetime', 'collections', 'itertools', 're',
            'functools', 'operator', 'string', 'textwrap'
        ]))

        forbidden_calls = {
            'eval', 'exec', '__import__', 'compile', 'open',
            'input', 'breakpoint', 'globals', 'locals', 'vars'
        }

        forbidden_attributes = {
            '__code__', '__globals__', '__builtins__', '__subclasses__',
            '__mro__', '__bases__', '__class__'
        }

        try:
            tree = ast.parse(code)

            for node in ast.walk(tree):
                # 检查导入
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        module_name = alias.name.split('.')[0]
                        if module_name not in allowed_modules:
                            return {
                                'safe': False,
                                'reason': f'Forbidden module: {alias.name}'
                            }

                if isinstance(node, ast.ImportFrom):
                    if node.module:
                        module_name = node.module.split('.')[0]
                        if module_name not in allowed_modules:
                            return {
                                'safe': False,
                                'reason': f'Forbidden module: {node.module}'
                            }

                # 检查函数调用
                if isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Name):
                        if node.func.id in forbidden_calls:
                            return {
                                'safe': False,
                                'reason': f'Forbidden function: {node.func.id}'
                            }

                # 检查属性访问
                if isinstance(node, ast.Attribute):
                    if node.attr in forbidden_attributes:
                        return {
                            'safe': False,
                            'reason': f'Forbidden attribute: {node.attr}'
                        }

            return {'safe': True}

        except SyntaxError as e:
            return {'safe': False, 'reason': f'Syntax error: {e}'}

    def _verify_signature(self, code: str, signature: str, secret_key: str) -> bool:
        """验证代码签名"""
        if not signature or not secret_key:
            return False
        import hmac
        expected = hmac.new(
            secret_key.encode(),
            code.encode(),
            hashlib.sha256
        ).hexdigest()
        return hmac.compare_digest(expected, signature)

    async def _execute_code(
        self,
        code: str,
        config: dict,
        context
    ) -> dict:
        """执行代码"""
        executor_type = config.get('executor', 'sandbox')

        if executor_type == 'jupyter':
            return await self._execute_jupyter(code, config)
        else:
            return await self._execute_sandbox(code, config)

    async def _execute_jupyter(self, code: str, config: dict) -> dict:
        """在 Jupyter 中执行"""
        try:
            from open_webui.utils.code_interpreter import execute_code_jupyter
        except ImportError:
            return {
                'success': False,
                'stderr': 'Jupyter not available',
                'warnings': ['Jupyter integration not installed']
            }

        jupyter_url = config.get('jupyter_url', 'http://localhost:8888')
        timeout = config.get('timeout', 30)

        try:
            result = await execute_code_jupyter(
                base_url=jupyter_url,
                code=code,
                timeout=timeout
            )

            return {
                'success': not result.get('stderr'),
                'stdout': result.get('stdout', ''),
                'stderr': result.get('stderr', ''),
                'result': result.get('result'),
                'execution_time': 0
            }
        except Exception as e:
            return {
                'success': False,
                'stderr': str(e),
                'warnings': [f'Jupyter execution failed: {str(e)}']
            }

    async def _execute_sandbox(self, code: str, config: dict) -> dict:
        """在本地沙箱中执行"""
        import time
        import io
        import sys
        from contextlib import redirect_stdout, redirect_stderr

        timeout = config.get('timeout', 30)
        allowed_modules = config.get('allowed_modules', [])

        # 构建安全的执行环境
        safe_builtins = {
            'print': print,
            'len': len,
            'range': range,
            'enumerate': enumerate,
            'zip': zip,
            'map': map,
            'filter': filter,
            'sorted': sorted,
            'reversed': reversed,
            'list': list,
            'dict': dict,
            'set': set,
            'tuple': tuple,
            'str': str,
            'int': int,
            'float': float,
            'bool': bool,
            'sum': sum,
            'min': min,
            'max': max,
            'abs': abs,
            'round': round,
            'isinstance': isinstance,
            'type': type,
            'hasattr': hasattr,
            'getattr': getattr,
        }

        safe_globals = {'__builtins__': safe_builtins}

        # 导入允许的模块
        for module_name in allowed_modules:
            try:
                safe_globals[module_name] = __import__(module_name)
            except ImportError:
                pass

        # 捕获输出
        stdout_buffer = io.StringIO()
        stderr_buffer = io.StringIO()
        local_vars = {}

        start_time = time.time()

        try:
            with redirect_stdout(stdout_buffer), redirect_stderr(stderr_buffer):
                exec(code, safe_globals, local_vars)

            execution_time = time.time() - start_time

            return {
                'success': True,
                'stdout': stdout_buffer.getvalue(),
                'stderr': stderr_buffer.getvalue(),
                'result': local_vars.get('result'),
                'execution_time': execution_time
            }

        except Exception as e:
            execution_time = time.time() - start_time
            return {
                'success': False,
                'stdout': stdout_buffer.getvalue(),
                'stderr': f"{type(e).__name__}: {str(e)}",
                'result': None,
                'execution_time': execution_time
            }

    def get_default_config(self) -> dict:
        return {
            'executor': 'sandbox',  # 'sandbox' or 'jupyter'
            'jupyter_url': 'http://localhost:8888',
            'timeout': 30,
            'allowed_modules': [
                'math', 'json', 'datetime', 'collections',
                'itertools', 're', 'functools', 'operator'
            ],
            'require_signature': False,
            'secret_key': '',
        }

    def get_description(self) -> str:
        return "提供安全的代码执行环境，支持沙箱和 Jupyter 集成"

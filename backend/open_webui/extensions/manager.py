"""
扩展管理器

负责扩展的发现、注册、加载和执行
"""
import logging
import importlib
import pkgutil
from pathlib import Path
from typing import Optional, Dict, Any, List, Type
import asyncio
import time

from .base import ExtensionBase, ExtensionResult, ProcessingContext
from .config import config_manager

log = logging.getLogger(__name__)

class ExtensionManager:
    """扩展管理器（单例模式）"""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return

        self._extensions: Dict[str, ExtensionBase] = {}
        self._extension_classes: Dict[str, Type[ExtensionBase]] = {}
        self._initialized = True

        # 自动发现并加载扩展
        self._discover_extensions()
        log.info(f"Extension manager initialized with {len(self._extensions)} extensions")

    def _discover_extensions(self):
        """自动发现并加载扩展插件"""
        plugins_path = Path(__file__).parent / 'plugins'

        if not plugins_path.exists():
            log.warning(f"Plugins directory not found: {plugins_path}")
            return

        for plugin_dir in plugins_path.iterdir():
            if not plugin_dir.is_dir():
                continue

            plugin_id = plugin_dir.name

            try:
                # 尝试导入插件模块
                module_path = f"open_webui.extensions.plugins.{plugin_id}"
                module = importlib.import_module(module_path)

                # 查找 create_extension 函数
                if hasattr(module, 'create_extension'):
                    extension_class = getattr(module, 'create_extension')
                    if callable(extension_class):
                        self._extension_classes[plugin_id] = extension_class
                        log.info(f"Discovered extension plugin: {plugin_id}")
                    else:
                        log.warning(f"create_extension in {plugin_id} is not callable")
                else:
                    log.warning(f"No create_extension function in {plugin_id}")

            except ImportError as e:
                log.debug(f"Failed to import plugin {plugin_id}: {e}")
            except Exception as e:
                log.error(f"Error loading plugin {plugin_id}: {e}")

    def _load_extension(self, extension_id: str) -> Optional[ExtensionBase]:
        """加载扩展实例"""
        if extension_id in self._extensions:
            return self._extensions[extension_id]

        if extension_id not in self._extension_classes:
            return None

        try:
            extension_class = self._extension_classes[extension_id]
            extension = extension_class()
            self._extensions[extension_id] = extension
            log.info(f"Loaded extension: {extension_id}")
            return extension
        except Exception as e:
            log.error(f"Failed to load extension {extension_id}: {e}")
            return None

    def get_active_extensions(self) -> List[ExtensionBase]:
        """获取所有激活的扩展"""
        active_extensions = []

        for ext_id, extension_class in self._extension_classes.items():
            # 检查是否启用
            if not config_manager.is_enabled(ext_id):
                continue

            # 加载扩展实例
            extension = self._load_extension(ext_id)
            if extension:
                active_extensions.append(extension)

        # 按优先级排序
        active_extensions.sort(key=lambda x: x.priority.value)
        return active_extensions

    def has_active_extensions(self) -> bool:
        """检查是否有激活的扩展"""
        return len(self.get_active_extensions()) > 0

    def pre_process(
        self,
        request,
        file,
        file_path: str,
        file_item,
        file_metadata: dict,
        user
    ) -> Optional[ExtensionResult]:
        """执行预处理钩子"""
        context = ProcessingContext(
            request=request,
            file=file,
            file_path=file_path,
            file_item=file_item,
            file_metadata=file_metadata,
            user=user
        )

        active_extensions = self.get_active_extensions()
        if not active_extensions:
            return None

        combined_result = ExtensionResult()
        context.extension_data = {}

        for extension in active_extensions:
            try:
                # 检查是否应该处理
                if not extension.should_process(context):
                    continue

                # 获取配置
                config = config_manager.get_config(extension.id).get_all()

                # 执行预处理
                start_time = time.time()
                result = extension.pre_process(context, config)
                result.execution_time = time.time() - start_time

                if result:
                    combined_result.merge(result)
                    # 传递给下一个扩展
                    context.extension_data[extension.id] = result.data

            except Exception as e:
                log.error(f"Extension {extension.id} pre_process error: {e}")
                combined_result.warnings.append(f"{extension.id}: {str(e)}")

        return combined_result

    def post_process(
        self,
        request,
        file_item,
        extension_result: Optional[ExtensionResult],
        user
    ):
        """执行后处理钩子"""
        if not extension_result:
            return

        context = ProcessingContext(
            request=request,
            file=None,
            file_path="",
            file_item=file_item,
            file_metadata={},
            user=user,
            extension_data={}
        )

        active_extensions = self.get_active_extensions()

        for extension in active_extensions:
            try:
                config = config_manager.get_config(extension.id).get_all()
                extension.post_process(context, extension_result, config)
            except Exception as e:
                log.error(f"Extension {extension.id} post_process error: {e}")

    def execute_pre_process_hooks(
        self,
        file_content: str,
        file_metadata: dict,
        user_id: str
    ) -> Optional[ExtensionResult]:
        """执行预处理钩子（简化版）"""
        # 创建一个简单的处理上下文
        from open_webui.models.files import Files
        from open_webui.models.users import Users

        try:
            # 获取用户
            user = Users.get_user_by_id(user_id)
            if not user:
                log.warning(f"User {user_id} not found")
                return None

            # 创建一个临时的文件项
            file_item = type('FileItem', (), {'id': 'temp', 'user_id': user_id})()

            context = ProcessingContext(
                request=None,
                file=None,
                file_path="",
                file_item=file_item,
                file_metadata=file_metadata,
                user=user,
                extension_data={}
            )

            # 为上下文添加文件内容
            context.file_content = file_content

            active_extensions = self.get_active_extensions()
            if not active_extensions:
                return None

            combined_result = ExtensionResult()

            for extension in active_extensions:
                try:
                    # 检查是否应该处理此文件
                    if not extension.should_process(context):
                        continue

                    config = config_manager.get_config(extension.id).get_all()

                    # 检查扩展是否启用
                    if not config.get('enabled', True):
                        continue

                    start_time = time.time()
                    result = extension.pre_process(context, config)

                    if result:
                        if hasattr(result, 'execution_time'):
                            result.execution_time = time.time() - start_time
                        combined_result.merge(result)
                        context.extension_data[extension.id] = result.data

                except Exception as e:
                    log.error(f"Extension {extension.id} pre_process error: {e}")
                    combined_result.warnings.append(f"{extension.id}: {str(e)}")

            return combined_result if combined_result.data else None

        except Exception as e:
            log.error(f"execute_pre_process_hooks error: {e}")
            return None

    def execute_post_process_hooks(
        self,
        file_item,
        extension_result: Optional[ExtensionResult],
        user_id: str
    ):
        """执行后处理钩子（简化版）"""
        try:
            from open_webui.models.users import Users

            user = Users.get_user_by_id(user_id)
            if not user:
                return

            self.post_process(None, file_item, extension_result, user)

        except Exception as e:
            log.error(f"execute_post_process_hooks error: {e}")

    def get_extension_status(self) -> Dict[str, Any]:
        """获取所有扩展状态"""
        status = {}

        for ext_id in self._extension_classes.keys():
            extension = self._load_extension(ext_id)
            if extension:
                config = config_manager.get_config(ext_id)
                status[ext_id] = {
                    'id': extension.id,
                    'name': extension.name,
                    'version': extension.get_version(),
                    'description': extension.get_description(),
                    'author': extension.get_author(),
                    'priority': extension.priority.value,
                    'supported_file_types': extension.supported_file_types,
                    'enabled': config.is_enabled(),
                    'config': config.to_dict()
                }

        return status

    def reload_extensions(self):
        """重新加载扩展（用于热重载）"""
        log.info("Reloading extensions...")
        self._extensions.clear()
        self._extension_classes.clear()
        self._discover_extensions()
        log.info(f"Reloaded {len(self._extensions)} extensions")

# 全局单例
extension_manager = ExtensionManager()

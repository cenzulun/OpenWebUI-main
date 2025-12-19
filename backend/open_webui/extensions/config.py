"""
扩展配置管理模块

支持从环境变量和配置文件读取扩展配置
"""
import os
from typing import Dict, Any, Optional
import logging

log = logging.getLogger(__name__)

class ExtensionConfig:
    """扩展配置项"""

    def __init__(self, env_prefix: str, default_enabled: bool = False):
        self.env_prefix = env_prefix
        self.default_enabled = default_enabled
        self._config: Dict[str, Any] = {}
        self._load_from_env()

    def _load_from_env(self):
        """从环境变量加载配置"""
        # 加载启用状态
        enabled_key = f"{self.env_prefix}_ENABLED"
        self._enabled = os.environ.get(enabled_key, str(self.default_enabled)).lower() in ('true', '1', 'yes', 'on')

        # 加载所有以该前缀开头的环境变量
        prefix = f"{self.env_prefix}_"
        for key, value in os.environ.items():
            if key.startswith(prefix):
                config_key = key[len(prefix):].lower()
                self._config[config_key] = self._parse_value(value)

    def _parse_value(self, value: str) -> Any:
        """解析环境变量值"""
        # 尝试解析为数字
        try:
            if '.' in value:
                return float(value)
            return int(value)
        except ValueError:
            pass

        # 尝试解析为布尔值
        if value.lower() in ('true', '1', 'yes', 'on'):
            return True
        elif value.lower() in ('false', '0', 'no', 'off'):
            return False

        # 尝试解析为列表（逗号分隔）
        if ',' in value:
            return [item.strip() for item in value.split(',')]

        # 返回字符串
        return value

    def get(self, key: str, default: Any = None) -> Any:
        """获取配置值"""
        return self._config.get(key, default)

    def get_all(self) -> Dict[str, Any]:
        """获取所有配置值"""
        return self._config.copy()

    def is_enabled(self) -> bool:
        """检查扩展是否启用"""
        return self._enabled

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'enabled': self._enabled,
            'config': self._config.copy()
        }

class ExtensionConfigManager:
    """扩展配置管理器"""

    def __init__(self):
        self._configs: Dict[str, ExtensionConfig] = {}

    def get_config(self, extension_id: str) -> ExtensionConfig:
        """获取扩展配置（懒加载）"""
        if extension_id not in self._configs:
            # 从扩展ID生成环境变量前缀
            # 例如：qwen_coder -> EXTENSION_QWEN_CODER
            env_prefix = f"EXTENSION_{extension_id.upper()}"
            self._configs[extension_id] = ExtensionConfig(env_prefix)

        return self._configs[extension_id]

    def is_enabled(self, extension_id: str) -> bool:
        """检查扩展是否启用"""
        return self.get_config(extension_id).is_enabled()

    def get_value(self, extension_id: str, key: str, default: Any = None) -> Any:
        """获取扩展配置值"""
        return self.get_config(extension_id).get(key, default)

    def get_extension_configs(self) -> Dict[str, Dict[str, Any]]:
        """获取所有扩展配置"""
        configs = {}
        for ext_id in self._configs.keys():
            configs[ext_id] = self.get_config(ext_id).to_dict()
        return configs

# 全局配置管理器实例
config_manager = ExtensionConfigManager()

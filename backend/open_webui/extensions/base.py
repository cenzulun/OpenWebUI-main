"""
扩展基类和通用接口定义

这个模块定义了所有扩展必须实现的基类和接口。
"""
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field
from enum import Enum

class ExtensionPriority(Enum):
    """扩展执行优先级"""
    CRITICAL = 0     # 最高优先级，关键路径
    HIGH = 25        # 高优先级，核心功能
    NORMAL = 50      # 标准优先级
    LOW = 75         # 低优先级，辅助功能
    BACKGROUND = 100 # 后台任务，最低优先级

@dataclass
class ProcessingContext:
    """处理上下文"""
    request: Any
    file: Any
    file_path: str
    file_item: Any
    file_metadata: dict
    user: Any
    extension_data: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        if self.extension_data is None:
            self.extension_data = {}

@dataclass
class ExtensionResult:
    """扩展处理结果"""
    success: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)
    data: Dict[str, Any] = field(default_factory=dict)
    compressed_content: Optional[str] = None
    source_map: Optional[Any] = None
    warnings: List[str] = field(default_factory=list)
    execution_time: float = 0.0

    def merge(self, other: 'ExtensionResult'):
        """合并另一个结果"""
        if not other:
            return
        self.metadata.update(other.metadata)
        self.data.update(other.data)
        if other.compressed_content:
            self.compressed_content = other.compressed_content
        if other.source_map:
            self.source_map = other.source_map
        self.warnings.extend(other.warnings)
        self.execution_time += other.execution_time

class ExtensionBase(ABC):
    """扩展基类 - 所有扩展必须继承此类"""

    @property
    @abstractmethod
    def id(self) -> str:
        """扩展唯一ID（用于配置和注册）"""
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """扩展显示名称"""
        pass

    @property
    def priority(self) -> ExtensionPriority:
        """执行优先级（数字越小越先执行）"""
        return ExtensionPriority.NORMAL

    @property
    def supported_file_types(self) -> List[str]:
        """支持的文件类型（文件扩展名）"""
        return ['*']  # 默认支持所有类型

    @property
    def enabled(self) -> bool:
        """扩展是否默认启用"""
        return False  # 默认禁用，需要显式启用

    @abstractmethod
    def should_process(self, context: ProcessingContext) -> bool:
        """判断是否应该处理此文件

        Args:
            context: 处理上下文

        Returns:
            bool: True 如果应该处理此文件
        """
        pass

    @abstractmethod
    def pre_process(self, context: ProcessingContext, config: dict) -> Optional[ExtensionResult]:
        """预处理阶段

        Args:
            context: 处理上下文
            config: 扩展配置

        Returns:
            ExtensionResult or None: 处理结果，None表示跳过
        """
        pass

    def post_process(self, context: ProcessingContext, result: Optional[ExtensionResult], config: dict):
        """后处理阶段（可选实现）

        Args:
            context: 处理上下文
            result: 预处理结果
            config: 扩展配置
        """
        pass

    def get_default_config(self) -> dict:
        """获取默认配置"""
        return {}

    def validate_config(self, config: dict) -> tuple[bool, str]:
        """验证配置

        Args:
            config: 要验证的配置

        Returns:
            tuple: (是否有效, 错误信息)
        """
        return True, ""

    def get_version(self) -> str:
        """获取扩展版本"""
        return "1.0.0"

    def get_description(self) -> str:
        """获取扩展描述"""
        return ""

    def get_author(self) -> str:
        """获取扩展作者"""
        return "Open WebUI"

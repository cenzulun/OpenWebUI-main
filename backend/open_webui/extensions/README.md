# Open WebUI Extensions System

## 概述

Open WebUI 扩展系统提供了一种插件化的方式来扩展文件处理功能。通过扩展系统，您可以：

- 使用 Qwen2.5-Coder 进行代码分析
- 使用 LLMLingua 进行智能文档压缩
- 安全执行代码
- 实现原文回溯功能

## 快速开始

### 1. 启用扩展

通过环境变量启用扩展：

```bash
# 启用 Qwen2.5-Coder 代码分析
export EXTENSION_QWEN_CODER_ENABLED=true
export EXTENSION_QWEN_CODER_MODEL_ID=qwen2.5-coder:7b
export EXTENSION_QWEN_CODER_OLLAMA_URL=http://localhost:11434

# 启用 LLMLingua 压缩
export EXTENSION_LLMLINGUA_ENABLED=true
export EXTENSION_LLMLINGUA_COMPRESSION_RATIO=0.5

# 启用代码执行器
export EXTENSION_CODE_EXECUTOR_ENABLED=true
export EXTENSION_CODE_EXECUTOR_TIMEOUT=30

# 启用原文回溯器（默认启用）
export EXTENSION_SOURCE_MAPPER_ENABLED=true
```

### 2. 安装依赖

某些扩展需要额外的 Python 包：

```bash
# LLMLingua 压缩
pip install llmlingua

# Qwen2.5-Coder (通过 Ollama)
# 需要先安装并运行 Ollama，然后拉取模型：
ollama pull qwen2.5-coder:7b
```

### 3. 重启 Open WebUI

重启后端服务以加载扩展。

### 4. 检查扩展状态

访问扩展管理 API：
```bash
curl http://localhost:8080/api/v1/extensions/
```

## 可用扩展

### Qwen2.5-Coder 代码分析

**功能**：分析代码文件，提取函数、类、导入等信息，评估代码质量

**支持的类型**：Python, JavaScript, TypeScript, Java, C/C++, Go, Rust, Ruby, PHP, Kotlin, Swift

**配置选项**：
- `EXTENSION_QWEN_CODER_MODEL_ID`：模型 ID（默认：qwen2.5-coder:7b）
- `EXTENSION_QWEN_CODER_OLLAMA_URL`：Ollama 服务地址（默认：http://localhost:11434）
- `EXTENSION_QWEN_CODER_MAX_FILE_SIZE`：最大文件大小（字节，默认：50000）

### LLMLingua 智能压缩

**功能**：对文档进行分层压缩，保留关键信息，支持原文回溯

**支持的类型**：TXT, MD, RST, Markdown

**配置选项**：
- `EXTENSION_LLMLINGUA_COMPRESSION_RATIO`：压缩比例（0.1-0.9，默认：0.5）
- `EXTENSION_LLMLINGUA_HIERARCHICAL`：是否启用分层压缩（true/false，默认：true）

### 安全代码执行器

**功能**：在安全沙箱中执行 Python 和 JavaScript 代码

**配置选项**：
- `EXTENSION_CODE_EXECUTOR_TIMEOUT`：执行超时（秒，默认：30）
- `EXTENSION_CODE_EXECUTOR_ALLOWED_MODULES`：允许导入的模块（逗号分隔）

**安全限制**：
- 禁止执行 `eval`, `exec`, `__import__` 等危险函数
- 禁止导入未授权的模块
- 禁止访问敏感属性

### 原文回溯器

**功能**：根据压缩文本回溯到原始文档位置

**注意**：此扩展通常与其他扩展结合使用，自动启用。

## API 端点

### 列出所有扩展
```
GET /api/v1/extensions/
```

### 获取扩展详情
```
GET /api/v1/extensions/{extension_id}
```

### 更新扩展配置（管理员）
```
PUT /api/v1/extensions/{extension_id}
Body: {
  "enabled": true,
  "config": {
    "key": "value"
  }
}
```

### 重新加载扩展（管理员）
```
POST /api/v1/extensions/reload
```

## 开发新扩展

### 1. 创建扩展目录

在 `backend/open_webui/extensions/plugins/` 下创建新目录：
```bash
mkdir backend/open_webui/extensions/plugins/my_extension
```

### 2. 实现扩展类

继承 `ExtensionBase` 类：

```python
from ...base import ExtensionBase, ExtensionResult, ExtensionPriority

class MyExtension(ExtensionBase):
    @property
    def id(self) -> str:
        return "my_extension"

    @property
    def name(self) -> str:
        return "我的扩展"

    @property
    def priority(self) -> ExtensionPriority:
        return ExtensionPriority.NORMAL

    @property
    def supported_file_types(self) -> List[str]:
        return ['txt', 'md']

    def should_process(self, context: ProcessingContext) -> bool:
        # 判断是否处理此文件
        return True

    def pre_process(self, context: ProcessingContext, config: dict) -> Optional[ExtensionResult]:
        # 预处理逻辑
        return ExtensionResult(
            success=True,
            metadata={'key': 'value'},
            data={'result': 'data'}
        )
```

### 3. 创建工厂函数

在 `__init__.py` 中导出：

```python
from .plugin import MyExtension

def create_extension():
    return MyExtension()
```

### 4. 配置扩展

通过环境变量配置：

```bash
export EXTENSION_MY_EXTENSION_ENABLED=true
export EXTENSION_MY_EXTENSION_PARAM1=value1
```

## 工作流程

### 文件上传流程

1. **文件上传**：用户通过前端上传文件
2. **预处理钩子**：调用所有启用的扩展的 `pre_process` 方法
3. **文件处理**：调用现有的 `process_file` 进行文档解析和向量化
4. **后处理钩子**：调用所有启用的扩展的 `post_process` 方法
5. **返回结果**：返回处理结果给用户

### 扩展执行顺序

扩展按 `priority` 属性值从小到大执行：
- `CRITICAL = 0` - 最高优先级
- `HIGH = 25`
- `NORMAL = 50` - 默认优先级
- `LOW = 75`
- `BACKGROUND = 100` - 最低优先级

## 故障排除

### 扩展未加载

检查：
1. 扩展目录是否存在且结构正确
2. 是否有 `create_extension` 函数
3. 日志中是否有加载错误

### 扩展未执行

检查：
1. 环境变量是否正确设置
2. 扩展是否在 `/api/v1/extensions/` 列表中显示为启用
3. `should_process` 方法返回是否为 true

### 扩展执行失败

检查：
1. 扩展日志中的错误信息
2. 依赖是否正确安装
3. 配置参数是否正确

## 示例配置

完整的 `.env` 文件示例：

```bash
# Qwen2.5-Coder
EXTENSION_QWEN_CODER_ENABLED=true
EXTENSION_QWEN_CODER_MODEL_ID=qwen2.5-coder:7b
EXTENSION_QWEN_CODER_OLLAMA_URL=http://localhost:11434
EXTENSION_QWEN_CODER_MAX_FILE_SIZE=50000

# LLMLingua
EXTENSION_LLMLINGUA_ENABLED=true
EXTENSION_LLMLINGUA_COMPRESSION_RATIO=0.5
EXTENSION_LLMLINGUA_HIERARCHICAL=true

# Code Executor
EXTENSION_CODE_EXECUTOR_ENABLED=true
EXTENSION_CODE_EXECUTOR_TIMEOUT=30
EXTENSION_CODE_EXECUTOR_ALLOWED_MODULES=math,json,datetime,collections,itertools,re

# Source Mapper (默认启用)
EXTENSION_SOURCE_MAPPER_ENABLED=true
```

## 许可证

扩展系统遵循 Open WebUI 的许可证。

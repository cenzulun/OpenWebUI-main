# Open WebUI 离线环境部署指南

## 📋 概述

本指南说明如何将Open WebUI（包括文件解析功能）部署到完全离线的Docker环境中。

## 🎯 功能特性

✅ **文件自动解析**
- Excel: `.xlsx`, `.xlsm`
- Word: `.docx`
- CSV: `.csv`
- 文本: `.txt`

✅ **智能回退机制**
- Vector DB不可用时自动从数据库获取
- 解决"Collection does not exists"错误

✅ **数据持久化**
- 文件内容存储在Docker卷
- 支持历史数据迁移

## 📦 离线迁移清单

### 必需文件

```
offline-setup/
├── 01-save-images.sh          # 镜像保存脚本
├── 02-cache-models.sh         # 模型缓存脚本
├── 03-deploy-offline.sh       # 部署脚本
├── 04-verify.sh               # 验证脚本
├── docker-compose.offline.yaml # 离线配置
├── open-webui-main.tar.gz     # Docker镜像文件
├── model-cache/               # 模型缓存目录（可选）
└── README.md                  # 本文档
```

### 代码修改文件

```
backend/
├── open_webui/
│   ├── routers/
│   │   └── files.py           # 文件上传处理
│   ├── retrieval/
│   │   └── utils.py           # 检索回退机制
│   └── utils/
│       └── file_parser.py     # 文件解析器
```

## 🚀 部署流程

### 步骤1: 准备在线环境

```bash
# 1. 保存Docker镜像
chmod +x 01-save-images.sh
./01-save-images.sh

# 2. 缓存模型（可选）
chmod +x 02-cache-models.sh
./02-cache-models.sh
```

### 步骤2: 传输到离线环境

将以下文件复制到离线环境：

```bash
# 必需
offline-setup/
├── open-webui-main.tar.gz
├── docker-compose.offline.yaml
├── 03-deploy-offline.sh
├── 04-verify.sh
└── backend/                   # 整个backend目录
```

### 步骤3: 离线部署

```bash
# 1. 赋予执行权限
chmod +x 03-deploy-offline.sh
chmod +x 04-verify.sh

# 2. 执行部署
./03-deploy-offline.sh

# 3. 验证部署
./04-verify.sh
```

## 🔧 配置说明

### docker-compose.offline.yaml 关键配置

```yaml
volumes:
  # 数据持久化 - 重要！
  - open-webui-data:/app/backend/data

  # 挂载修改的代码
  - ./backend/open_webui/routers/files.py:/app/backend/open_webui/routers/files.py:ro
  - ./backend/open_webui/retrieval/utils.py:/app/backend/open_webui/retrieval/utils.py:ro
  - ./backend/open_webui/utils/file_parser.py:/app/backend/open_webui/utils/file_parser.py:ro
```

### 环境变量

```yaml
# 文件解析功能
- EXTENSION_SMART_CONTEXT_ENABLED=true
- EXTENSION_SMART_CONTEXT_MAX_CONTEXT_TOKENS=128000

# RAG配置 - 智能压缩模式（推荐）
- RAG_FULL_CONTEXT=true
- MAX_CONTEXT_TOKENS=100000
- ENABLE_COMPRESSION=true
- COMPRESSION_THRESHOLD=80000
- COMPRESSION_PROMPT="请提炼以下文档的关键信息，包括：1)核心事实和数据 2)重要结论和发现 3)关键技术细节。保持原文准确性，压缩冗余描述。"

# 安全配置
- ENABLE_SIGNUP=false
- ENABLE_LOGIN_FORM=true
```

### 🧠 智能压缩模式（推荐）

**工作流程：**
1. ✅ 首先尝试注入完整文件内容
2. ✅ 检测Token数是否超过阈值（80K）
3. ✅ 如果超过，自动调用LLM进行压缩
4. ✅ 压缩后保留关键信息，丢弃冗余
5. ✅ 注入压缩版本

**优点：**
- ✅ 保留完整性和准确性
- ✅ 自动处理大文件
- ✅ 智能压缩不丢失关键信息
- ✅ 适合所有文件大小

**技术细节：**
- **阈值**：COMPRESSION_THRESHOLD=80000（可调整）
- **压缩策略**：保留核心事实、数据、结论和技术细节
- **压缩比**：通常可以压缩到30-50%
- **LLM调用**：仅在需要时调用，不影响小文件性能

## 📊 文件处理逻辑

### 上传流程

```
用户上传文件
    ↓
自动检测文件类型
    ↓
调用对应解析器
    ├─ .xlsx/.xlsm → openpyxl / XML解析
    ├─ .docx      → XML解析
    ├─ .csv       → 多编码解析
    └─ .txt       → 多编码解析
    ↓
文本存储到数据库
    ↓
文件可被聊天引用
```

### 检索流程

```
聊天引用文件
    ↓
尝试从Vector DB获取
    ↓
失败 → 回退到数据库
    ↓
从files表获取文本
    ↓
返回给聊天系统
```

## 🔍 验证方法

### 自动验证

```bash
./04-verify.sh
```

### 手动验证

1. **访问Web UI**
   ```
   http://localhost:3000
   ```

2. **上传测试文件**
   - 创建CSV文件: `Name,Age\n张三,28\n李四,32`
   - 上传并验证解析结果

3. **测试聊天引用**
   - 创建聊天
   - 引用上传的文件
   - 验证文件内容被正确检索

## 🗄️ 数据迁移

### 从在线环境迁移数据

```bash
# 1. 导出数据（在线环境）
docker exec open-webui-extensions-local sqlite3 /app/backend/data/webui.db ".dump" > webui-data.sql

# 2. 导入数据（离线环境）
docker cp webui-data.sql open-webui-offline:/tmp/
docker exec open-webui-offline sqlite3 /app/backend/data/webui.db < /tmp/webui-data.sql
```

### 注意事项

- ⚠️ 历史二进制文件需要重新上传
- ✅ 新文件会自动解析为文本
- ✅ CSV文件已验证可正确解析

## 🐛 故障排除

### 常见问题

**1. 容器无法启动**
```bash
# 检查日志
docker logs open-webui-offline

# 检查挂载权限
ls -la backend/open_webui/
```

**2. 文件解析失败**
```bash
# 验证解析器
docker exec open-webui-offline python3 -c "
from open_webui.utils.file_parser import parse_file
print(parse_file(b'test,data', 'test.csv', 'text/csv'))
"
```

**3. 数据库错误**
```bash
# 检查数据库
docker exec open-webui-offline sqlite3 /app/backend/data/webui.db ".tables"
```

## 📝 更新日志

- ✅ 2025-12-19: 文件解析功能集成完成
- ✅ 2025-12-19: 检索回退机制优化
- ✅ 2025-12-19: 离线部署方案完成

## 📞 支持

如有问题，请检查：
1. 容器日志: `docker logs open-webui-offline`
2. 验证脚本: `./04-verify.sh`
3. 文件权限: 确保代码文件可读

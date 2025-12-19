# Open WebUI Extensions - Docker 部署指南

本指南说明如何使用 Docker 在本地启动和验证 Open WebUI 扩展系统。

## 🚀 快速开始

### 方法 1: 使用启动脚本（推荐）

```bash
# 1. 构建并启动服务
./start-extensions.sh

# 2. 在新终端验证服务
./verify-extensions.sh

# 3. 拉取 Qwen2.5-Coder 模型（可选）
docker exec -it open-webui-ollama ollama pull qwen2.5-coder:7b
```

### 方法 2: 手动启动

```bash
# 1. 构建镜像
docker-compose -f docker-compose.extensions.yaml build

# 2. 启动服务
docker-compose -f docker-compose.extensions.yaml up -d

# 3. 查看日志
docker-compose -f docker-compose.extensions.yaml logs -f
```

## 📋 文件说明

### Docker 配置文件

- **docker-compose.extensions.yaml**: 主要的 Docker Compose 配置
  - Open WebUI 服务（端口 3000）
  - Ollama 服务（端口 11434，可选）
  - 所有必要的环境变量

- **Dockerfile**: 修改后的 Dockerfile
  - 添加了 `llmlingua` 依赖
  - 保持原有的 Open WebUI 构建流程

### 脚本文件

- **start-extensions.sh**: 交互式启动脚本
  - 提供菜单选择启动方式
  - 包含日志查看、状态检查等功能
  - 自动处理 Ollama 服务

- **verify-extensions.sh**: 验证脚本
  - 检查服务是否运行
  - 验证扩展配置
  - 创建测试文件

### 配置和环境

- **.env.extensions**: 环境变量配置模板
  - 所有扩展相关配置
  - 复制到 `.env` 并修改

- **EXTENSIONS_VERIFICATION.md**: 详细验证指南
  - 完整测试步骤
  - 故障排除指南
  - 高级测试方法

## 🔧 配置说明

### 环境变量

主要的环境变量（在 `docker-compose.extensions.yaml` 中设置）:

#### Qwen2.5-Coder 配置
```bash
EXTENSION_QWEN_CODER_ENABLED=true              # 启用/禁用
EXTENSION_QWEN_CODER_MODEL_ID=qwen2.5-coder:7b # 模型ID
EXTENSION_QWEN_CODER_OLLAMA_URL=http://host.docker.internal:11434
```

#### LLMLingua 配置
```bash
EXTENSION_LLMLINGUA_ENABLED=true               # 启用/禁用
EXTENSION_LLMLINGUA_COMPRESSION_RATIO=0.5      # 压缩比例 (0.1-0.9)
EXTENSION_LLMLINGUA_HIERARCHICAL=true          # 分层压缩
```

#### 代码执行器配置
```bash
EXTENSION_CODE_EXECUTOR_ENABLED=true           # 启用/禁用
EXTENSION_CODE_EXECUTOR_TIMEOUT=30             # 超时时间(秒)
EXTENSION_CODE_EXECUTOR_ALLOWED_MODULES=math,json,datetime
```

### 修改配置

#### 方法 1: 直接修改 docker-compose 文件

编辑 `docker-compose.extensions.yaml` 中的 environment 部分:

```yaml
environment:
  - EXTENSION_LLMLINGUA_COMPRESSION_RATIO=0.3  # 改为30%压缩
```

#### 方法 2: 使用 .env 文件

```bash
# 1. 复制环境变量文件
cp .env.extensions .env

# 2. 编辑 .env 文件
vim .env

# 3. 在 docker-compose.yaml 中引用
environment:
  - EXTENSION_LLMLINGUA_COMPRESSION_RATIO=${EXTENSION_LLMLINGUA_COMPRESSION_RATIO}
```

#### 方法 3: 使用环境变量

```bash
# 启动时设置环境变量
EXTENSION_LLMLINGUA_COMPRESSION_RATIO=0.3 docker-compose -f docker-compose.extensions.yaml up -d
```

## 📦 服务架构

```
┌─────────────────────────────────────┐
│         Docker Host                 │
│                                     │
│  ┌─────────────────────────────┐    │
│  │   open-webui-extensions     │    │
│  │   (Port 3000)               │    │
│  │                             │    │
│  │   ┌─────────────────────┐  │    │
│  │   │   Extensions System │  │    │
│  │   │                     │  │    │
│  │   │   - Qwen Coder      │  │    │
│  │   │   - LLMLingua       │  │    │
│  │   │   - Code Executor   │  │    │
│  │   │   - Source Mapper   │  │    │
│  │   └─────────────────────┘  │    │
│  └─────────────────────────────┘    │
│             ▲                       │
│             │ API                    │
│             │                       │
│  ┌─────────────────────────────┐    │
│  │   open-webui-ollama         │    │
│  │   (Port 11434)              │    │
│  │                             │    │
│  │   Qwen2.5-Coder:7b Model    │    │
│  └─────────────────────────────┘    │
│                                     │
└─────────────────────────────────────┘
```

## 🧪 测试和验证

### 自动验证

```bash
./verify-extensions.sh
```

这将检查:
- [x] Open WebUI 服务是否运行
- [x] Extensions API 是否可访问
- [x] 各个扩展是否已启用
- [x] 创建测试文件

### 手动验证

#### 1. 检查扩展列表

```bash
curl http://localhost:3000/api/v1/extensions/ | jq
```

#### 2. 上传测试文件

访问 http://localhost:3000 并上传:
- Python 代码文件 (测试 Qwen2.5-Coder)
- 文本文件 (测试 LLMLingua)

#### 3. 查看处理结果

```bash
# 查看所有文件
curl http://localhost:3000/api/v1/files/ | jq

# 查看特定文件处理状态
curl http://localhost:3000/api/v1/files/{file_id}/process/status
```

#### 4. 检查日志

```bash
# 查看实时日志
docker logs open-webui-extensions -f

# 查看扩展相关日志
docker logs open-webui-extensions 2>&1 | grep -i extension
```

## 🛠️ 常用操作

### 启动服务

```bash
# 后台启动
docker-compose -f docker-compose.extensions.yaml up -d

# 前台启动（查看日志）
docker-compose -f docker-compose.extensions.yaml up
```

### 停止服务

```bash
docker-compose -f docker-compose.extensions.yaml down
```

### 重启服务

```bash
docker-compose -f docker-compose.extensions.yaml restart
```

### 查看日志

```bash
# 所有服务日志
docker-compose -f docker-compose.extensions.yaml logs

# 特定服务日志
docker logs open-webui-extensions

# 实时日志
docker logs -f open-webui-extensions
```

### 进入容器

```bash
# 进入 Open WebUI 容器
docker exec -it open-webui-extensions bash

# 进入 Ollama 容器
docker exec -it open-webui-ollama bash
```

### 查看资源使用

```bash
docker stats
```

## 🔄 更新和升级

### 更新镜像

```bash
# 重新构建镜像
docker-compose -f docker-compose.extensions.yaml build

# 拉取最新基础镜像
docker-compose -f docker-compose.extensions.yaml pull

# 重新启动
docker-compose -f docker-compose.extensions.yaml up -d
```

### 更新扩展代码

如果您修改了扩展代码:

```bash
# 重新构建镜像
docker-compose -f docker-compose.extensions.yaml build --no-cache

# 重启服务
docker-compose -f docker-compose.extensions.yaml up -d
```

## 🗑️ 清理

### 删除所有数据

```bash
# 停止服务并删除卷
docker-compose -f docker-compose.extensions.yaml down -v

# 删除镜像
docker rmi open-webui:extensions
```

### 清理缓存

```bash
# 清理 Docker 缓存
docker system prune -a

# 清理卷（慎用！会删除所有数据）
docker volume prune
```

## 🐛 故障排除

### 服务无法启动

```bash
# 检查端口是否被占用
netstat -tulpn | grep 3000
netstat -tulpn | grep 11434

# 查看详细错误
docker-compose -f docker-compose.extensions.yaml logs
```

### 扩展不工作

1. 检查环境变量:
   ```bash
   docker exec open-webui-extensions env | grep EXTENSION
   ```

2. 检查扩展日志:
   ```bash
   docker logs open-webui-extensions 2>&1 | grep -i extension
   ```

3. 重启服务:
   ```bash
   docker-compose -f docker-compose.extensions.yaml restart
   ```

### Ollama 无法连接

1. 检查 Ollama 服务:
   ```bash
   curl http://localhost:11434/api/tags
   ```

2. 检查网络连接:
   ```bash
   docker network ls
   docker network inspect open-webui-network
   ```

### 模型下载失败

```bash
# 进入 Ollama 容器手动下载
docker exec -it open-webui-ollama ollama pull qwen2.5-coder:7b

# 检查磁盘空间
docker exec -it open-webui-ollama df -h

# 查看下载日志
docker logs open-webui-ollama
```

## 📚 更多资源

- [EXTENSIONS_VERIFICATION.md](EXTENSIONS_VERIFICATION.md) - 详细验证指南
- [backend/open_webui/extensions/README.md](backend/open_webui/extensions/README.md) - 技术文档
- [Open WebUI 官方文档](https://docs.openwebui.com)

## ❓ 常见问题

### Q: 如何禁用某个扩展？
A: 在 `docker-compose.extensions.yaml` 中设置对应环境变量为 `false`:
```yaml
- EXTENSION_QWEN_CODER_ENABLED=false
```

### Q: 可以同时运行多个 Open WebUI 实例吗？
A: 可以，但需要修改端口映射和容器名称。

### Q: 如何备份用户数据？
A: 数据存储在 Docker 卷 `open-webui_open-webui` 中:
```bash
docker run --rm -v open-webui_open-webui:/data -v $(pwd):/backup alpine tar czf /backup/open-webui-backup.tar.gz /data
```

### Q: 如何升级到新版本？
A: 1. 备份数据
   2. 拉取最新代码
   3. 重新构建镜像
   4. 启动服务

## 🎉 完成！

恭喜！您现在可以使用 Docker 轻松部署和管理 Open WebUI 扩展系统了。

如有问题，请参考故障排除部分或提交 Issue。

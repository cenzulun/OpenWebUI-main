# Open WebUI Extensions - 双版本部署指南

本项目提供两个版本的部署配置，满足不同环境的需求。

## 📋 版本对比

| 特性 | 服务器版本 | 本地 Windows 版本 |
|------|-----------|-------------------|
| **Qwen 模型** | 2.5-Coder:7B (高质量) | 2.5-Coder:0.5B (轻量级) |
| **模型大小** | ~4GB | ~500MB |
| **Ollama 部署** | Docker 内置服务 | 本地安装 |
| **端口占用** | 3000, 11434 | 3000 (Ollama 本地 11434) |
| **适用场景** | 生产环境、高性能需求 | 开发测试、资源有限 |
| **内存要求** | 8GB+ | 4GB+ |

## 🚀 快速开始

### 服务器版本 (推荐用于生产环境)

```bash
# 1. 启动服务 (包含内置 Ollama)
./start-server.sh
# 选择选项 1

# 2. 验证服务 (新终端)
./verify-server.sh

# 3. 拉取 7B 模型 (需要 4GB 下载)
docker exec -it open-webui-ollama-server ollama pull qwen2.5-coder:7b

# 4. 访问 Open WebUI
# 浏览器打开: http://localhost:3000
```

### 本地 Windows 版本 (推荐用于测试)

```bash
# 1. 安装并启动本地 Ollama
# 下载: https://ollama.com/download
# 终端 1: ollama serve
# 终端 2: ollama pull qwen2.5-coder:0.5b

# 2. 启动 Open WebUI
./start-local.sh
# 选择选项 1

# 3. 验证服务 (新终端)
./verify-local.sh

# 4. 访问 Open WebUI
# 浏览器打开: http://localhost:3000
```

## 📁 文件说明

### 服务器版本文件

| 文件 | 用途 |
|------|------|
| `docker-compose.server.yaml` | 服务器 Docker 配置 (7B + 内置 Ollama) |
| `start-server.sh` | 服务器启动脚本 (交互式) |
| `verify-server.sh` | 服务器验证脚本 |
| `.env.server` | 服务器环境变量模板 |

### 本地 Windows 版本文件

| 文件 | 用途 |
|------|------|
| `docker-compose.local.yaml` | 本地 Docker 配置 (0.5B + 本地 Ollama) |
| `start-local.sh` | 本地启动脚本 (交互式) |
| `verify-local.sh` | 本地验证脚本 |
| `.env.local` | 本地环境变量模板 |

## 🔧 配置差异

### 服务器版本配置

```yaml
# docker-compose.server.yaml
environment:
  - EXTENSION_QWEN_CODER_MODEL_ID=qwen2.5-coder:7b
  - EXTENSION_QWEN_CODER_OLLAMA_URL=http://host.docker.internal:11434
  # Ollama 服务通过 Docker 容器提供
```

### 本地版本配置

```yaml
# docker-compose.local.yaml
environment:
  - EXTENSION_QWEN_CODER_MODEL_ID=qwen2.5-coder:0.5b
  - EXTENSION_QWEN_CODER_OLLAMA_URL=http://host.docker.internal:11434
  # 使用本地安装的 Ollama
```

## 🛠️ 操作指南

### 服务器版本操作

```bash
# 启动
./start-server.sh

# 查看日志
docker-compose -f docker-compose.server.yaml logs -f

# 停止
docker-compose -f docker-compose.server.yaml down

# 重启
docker-compose -f docker-compose.server.yaml restart

# 进入容器
docker exec -it open-webui-extensions-server bash
docker exec -it open-webui-ollama-server bash

# 拉取模型
docker exec -it open-webui-ollama-server ollama pull qwen2.5-coder:7b

# 查看模型
docker exec -it open-webui-ollama-server ollama list
```

### 本地版本操作

```bash
# 启动
./start-local.sh

# 查看日志
docker-compose -f docker-compose.local.yaml logs -f

# 停止
docker-compose -f docker-compose.local.yaml down

# 重启
docker-compose -f docker-compose.local.yaml restart

# 进入容器
docker exec -it open-webui-extensions-local bash

# 拉取模型 (本地)
ollama pull qwen2.5-coder:0.5b

# 查看模型 (本地)
ollama list
```

## 📊 资源需求

### 服务器版本

| 资源 | 最小需求 | 推荐配置 |
|------|----------|----------|
| **内存** | 8GB | 16GB+ |
| **磁盘** | 10GB | 20GB+ |
| **CPU** | 4 核 | 8 核+ |
| **GPU** | 可选 | NVIDIA GPU (可选) |

### 本地版本

| 资源 | 最小需求 | 推荐配置 |
|------|----------|----------|
| **内存** | 4GB | 8GB+ |
| **磁盘** | 5GB | 10GB+ |
| **CPU** | 2 核 | 4 核+ |
| **GPU** | 不需要 | 不需要 |

## 🧪 验证步骤

### 服务器版本验证

```bash
# 1. 运行验证脚本
./verify-server.sh

# 2. 手动验证 API
curl http://localhost:3000/api/v1/extensions/ | jq
curl http://localhost:11434/api/tags | jq

# 3. 查看日志
docker logs open-webui-extensions-server
docker logs open-webui-ollama-server

# 4. 上传测试文件
# 浏览器访问: http://localhost:3000
```

### 本地版本验证

```bash
# 1. 运行验证脚本
./verify-local.sh

# 2. 手动验证 API
curl http://localhost:3000/api/v1/extensions/ | jq
ollama list

# 3. 查看日志
docker logs open-webui-extensions-local

# 4. 上传测试文件
# 浏览器访问: http://localhost:3000
```

## 🔄 版本切换

### 从服务器版本切换到本地版本

```bash
# 1. 停止服务器版本
docker-compose -f docker-compose.server.yaml down

# 2. 安装本地 Ollama
# 下载: https://ollama.com/download

# 3. 启动本地 Ollama
ollama serve

# 4. 拉取 0.5B 模型
ollama pull qwen2.5-coder:0.5b

# 5. 启动本地版本
./start-local.sh
```

### 从本地版本切换到服务器版本

```bash
# 1. 停止本地版本
docker-compose -f docker-compose.local.yaml down

# 2. 启动服务器版本
./start-server.sh

# 3. 拉取 7B 模型
docker exec -it open-webui-ollama-server ollama pull qwen2.5-coder:7b
```

## 🐛 故障排除

### 服务器版本常见问题

**问题 1: Ollama 服务无法连接**

```bash
# 检查容器状态
docker-compose -f docker-compose.server.yaml ps

# 查看 Ollama 日志
docker logs open-webui-ollama-server

# 重启 Ollama 容器
docker-compose -f docker-compose.server.yaml restart ollama
```

**问题 2: 7B 模型加载失败**

```bash
# 检查内存使用
docker stats open-webui-ollama-server

# 确认模型已下载
docker exec -it open-webui-ollama-server ollama list

# 重新拉取模型
docker exec -it open-webui-ollama-server ollama rm qwen2.5-coder:7b
docker exec -it open-webui-ollama-server ollama pull qwen2.5-coder:7b
```

### 本地版本常见问题

**问题 1: 本地 Ollama 未运行**

```bash
# 启动 Ollama
ollama serve

# 检查状态
curl http://localhost:11434/api/tags

# 查看 Ollama 日志 (Windows)
# 在 Ollama 安装目录查看日志文件
```

**问题 2: Docker 无法连接本地 Ollama**

```bash
# 确认 Ollama 正在运行
curl http://localhost:11434/api/tags

# 检查 Docker 网络
docker network ls
docker network inspect bridge

# 重启 Open WebUI
docker-compose -f docker-compose.local.yaml restart
```

## 📈 性能对比

| 操作 | 7B 模型 | 0.5B 模型 |
|------|---------|-----------|
| **模型加载** | 30-60 秒 | 5-10 秒 |
| **代码分析** | 10-20 秒 | 3-5 秒 |
| **内存占用** | 4-6 GB | 1-2 GB |
| **响应速度** | 快 | 更快 |
| **分析质量** | 高 | 中等 |

## 💡 使用建议

### 开发测试阶段

推荐使用 **本地版本**:
- ✅ 快速启动
- ✅ 低资源消耗
- ✅ 快速迭代
- ✅ 适合功能验证

### 生产部署阶段

推荐使用 **服务器版本**:
- ✅ 高质量分析
- ✅ 更好的性能
- ✅ 独立部署
- ✅ 适合长期使用

## 🎯 选择指南

| 场景 | 推荐版本 |
|------|----------|
| 快速原型开发 | 本地版本 |
| 功能测试验证 | 本地版本 |
| 资源受限环境 | 本地版本 |
| 生产环境部署 | 服务器版本 |
| 高质量需求 | 服务器版本 |
| 高并发场景 | 服务器版本 |

## 📚 更多资源

- [QUICK_START.md](QUICK_START.md) - 快速开始指南
- [EXTENSIONS_VERIFICATION.md](EXTENSIONS_VERIFICATION.md) - 详细验证指南
- [DOCKER_README.md](DOCKER_README.md) - Docker 完整文档
- [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) - 实现总结

## 🎉 总结

根据您的需求选择合适的版本：

- **本地开发测试** → 使用 `start-local.sh`
- **服务器生产部署** → 使用 `start-server.sh`

两个版本功能完全相同，只是模型大小和部署方式不同。

**立即开始**: 选择对应版本的启动脚本！ 🚀

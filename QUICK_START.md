# 🚀 Open WebUI Extensions - 快速开始

## ⚡ 30 秒启动

```bash
# 1. 启动服务
./start-extensions.sh
# 选择选项 1 (启动带 Ollama) 或选项 2 (不带 Ollama)

# 2. 验证服务 (新终端)
./verify-extensions.sh

# 3. 访问 Open WebUI
# 浏览器打开: http://localhost:3000
```

## 📋 关键文件

| 文件 | 用途 |
|------|------|
| `start-extensions.sh` | 🎯 **交互式启动脚本** |
| `verify-extensions.sh` | ✅ **验证脚本** |
| `docker-compose.extensions.yaml` | 🐳 **Docker 配置** |
| `EXTENSIONS_VERIFICATION.md` | 📖 **详细验证指南** |
| `DOCKER_README.md` | 📚 **Docker 使用文档** |
| `IMPLEMENTATION_SUMMARY.md` | 📊 **完整实现总结** |

## 🎛️ 常用命令

```bash
# 启动
docker-compose -f docker-compose.extensions.yaml up -d

# 停止
docker-compose -f docker-compose.extensions.yaml down

# 查看日志
docker logs -f open-webui-extensions

# 重启
docker-compose -f docker-compose.extensions.yaml restart

# 进入容器
docker exec -it open-webui-extensions bash

# 检查扩展
curl http://localhost:3000/api/v1/extensions/ | jq
```

## 🔧 环境变量配置

复制并修改环境变量:
```bash
cp .env.extensions .env
vim .env
```

主要配置:
```bash
# Qwen2.5-Coder
EXTENSION_QWEN_CODER_ENABLED=true

# LLMLingua 压缩
EXTENSION_LLMLINGUA_ENABLED=true
EXTENSION_LLMLINGUA_COMPRESSION_RATIO=0.5

# 代码执行器
EXTENSION_CODE_EXECUTOR_ENABLED=true

# 原文回溯
EXTENSION_SOURCE_MAPPER_ENABLED=true
```

## 🧪 测试

### 1. 自动验证
```bash
./verify-extensions.sh
```

### 2. 手动测试
1. 打开 http://localhost:3000
2. 上传代码文件 (测试 Qwen2.5-Coder)
3. 上传文本文件 (测试 LLMLingua)
4. 查看 API 结果:
   ```bash
   curl http://localhost:3000/api/v1/files/ | jq
   ```

### 3. 拉取模型 (可选)
```bash
docker exec -it open-webui-ollama ollama pull qwen2.5-coder:7b
```

## 🐛 故障排除

### 服务无法启动
```bash
# 检查端口占用
netstat -tulpn | grep 3000

# 查看错误日志
docker-compose -f docker-compose.extensions.yaml logs
```

### 扩展不工作
```bash
# 检查扩展状态
curl http://localhost:3000/api/v1/extensions/ | jq

# 查看扩展日志
docker logs open-webui-extensions 2>&1 | grep -i extension

# 重启服务
docker-compose -f docker-compose.extensions.yaml restart
```

### 清理重置
```bash
# 完全清理
docker-compose -f docker-compose.extensions.yaml down -v
docker rmi open-webui:extensions

# 重新开始
./start-extensions.sh
```

## 📖 文档

- 📘 [详细验证指南](EXTENSIONS_VERIFICATION.md)
- 📙 [Docker 使用文档](DOCKER_README.md)
- 📗 [技术文档](backend/open_webui/extensions/README.md)
- 📕 [实现总结](IMPLEMENTATION_SUMMARY.md)

## ✨ 扩展功能

| 扩展 | 功能 | 状态 |
|------|------|------|
| Qwen2.5-Coder | 代码分析 | ✅ |
| LLMLingua | 智能压缩 | ✅ |
| Code Executor | 安全执行 | ✅ |
| Source Mapper | 原文回溯 | ✅ |

## 🎯 下一步

1. ✅ 启动服务
2. ✅ 验证功能
3. 📝 上传测试文件
4. 🔍 查看处理结果
5. 🎨 根据需要调整配置

---

**需要帮助？** 查看详细文档或提交 Issue。

🎉 **享受使用 Open WebUI 扩展系统！**

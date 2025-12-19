# Open WebUI Extensions System - 验证指南

本指南将帮助您验证 Open WebUI 扩展系统是否正常工作。

## 快速启动

### 1. 启动服务

```bash
# 使用启动脚本（推荐）
chmod +x start-extensions.sh
./start-extensions.sh

# 或手动启动
docker-compose -f docker-compose.extensions.yaml up -d
```

### 2. 等待服务启动

服务启动大约需要 1-2 分钟。请耐心等待。

### 3. 拉取 Qwen2.5-Coder 模型（如果使用 Ollama）

```bash
# 在新的终端窗口中执行
docker exec -it open-webui-ollama ollama pull qwen2.5-coder:7b
```

这个模型大约 4GB，下载可能需要几分钟。

## 验证步骤

### 步骤 1: 检查服务状态

访问以下 URL 确认服务正常运行：

- **Open WebUI**: http://localhost:3000
- **Ollama API**: http://localhost:11434 (如果使用内置 Ollama)

### 步骤 2: 验证扩展 API

```bash
# 检查扩展列表
curl http://localhost:3000/api/v1/extensions/ | jq
```

期望输出类似：
```json
{
  "extensions": {
    "qwen_coder": {
      "id": "qwen_coder",
      "name": "Qwen2.5-Coder 代码分析",
      "enabled": true,
      ...
    },
    "llmlingua": {
      "id": "llmlingua",
      "name": "LLMLingua 智能压缩",
      "enabled": true,
      ...
    },
    ...
  },
  "count": 4
}
```

### 步骤 3: 测试文件上传和扩展处理

1. **打开 Open WebUI**: http://localhost:3000
2. **注册/登录账户**
3. **创建新聊天**
4. **上传测试文件**:

#### 测试 1: 代码文件（测试 Qwen2.5-Coder）

创建测试文件 `test.py`:
```python
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)

def main():
    for i in range(10):
        print(f"fibonacci({i}) = {fibonacci(i)}")

if __name__ == "__main__":
    main()
```

上传此文件到聊天窗口。

**期望结果**:
- 文件被成功处理
- 扩展系统分析代码结构
- 可以看到代码分析结果在文件元数据中

#### 测试 2: 文本文件（测试 LLMLingua）

创建测试文件 `test.txt`:
```
这是一个测试文档，用于验证 LLMLingua 压缩功能。
这个文档包含多个段落和句子。
我们想要测试分层压缩是否正常工作。
第一段包含了基本的介绍信息。
第二段包含了更详细的内容。
第三段包含了总结性的信息。
第四段可以包含额外的细节。
第五段是最后一个段落。
```

上传此文件到聊天窗口。

**期望结果**:
- 文件被压缩处理
- 压缩比例约为 50%
- 可以通过 API 查看压缩结果

#### 测试 3: 原文回溯（测试 Source Mapper）

上传文本文件后，调用原文回溯 API：

```bash
# 假设文件ID为 file123，需要替换为实际ID
curl -X POST http://localhost:3000/api/v1/extensions/source_mapper/traceback \
  -H "Content-Type: application/json" \
  -d '{"file_id": "file123", "compressed_text": "测试文档", "context_window": 50}'
```

**期望结果**:
- 返回原始文本片段
- 包含上下文信息

### 步骤 4: 检查扩展处理日志

```bash
# 查看 Open WebUI 日志
docker logs open-webui-extensions

# 查看扩展相关的日志条目
docker logs open-webui-extensions 2>&1 | grep -i "extension"
```

期望看到类似：
```
INFO - Extension manager initialized with 4 extensions
INFO - Loaded extension: qwen_coder
INFO - Loaded extension: llmlingua
INFO - Loaded extension: code_executor
INFO - Loaded extension: source_mapper
```

### 步骤 5: 验证文件处理流程

1. **上传文件**
2. **检查文件状态**:
   ```bash
   curl http://localhost:3000/api/v1/files/ | jq
   ```
3. **查看处理状态**:
   ```bash
   curl http://localhost:3000/api/v1/files/{file_id}/process/status
   ```

## 故障排除

### 问题 1: 扩展未加载

**症状**: API 返回空扩展列表

**解决方案**:
1. 检查日志:
   ```bash
   docker logs open-webui-extensions 2>&1 | grep -i "extension"
   ```

2. 确认环境变量设置正确

3. 重新启动服务:
   ```bash
   docker-compose -f docker-compose.extensions.yaml restart
   ```

### 问题 2: Qwen2.5-Coder 不工作

**症状**: 代码文件上传但没有分析结果

**解决方案**:
1. 确认 Ollama 服务运行:
   ```bash
   curl http://localhost:11434/api/tags
   ```

2. 确认模型已下载:
   ```bash
   docker exec -it open-webui-ollama ollama list
   ```

3. 检查 Qwen 模型:
   ```bash
   docker exec -it open-webui-ollama ollama show qwen2.5-coder:7b
   ```

### 问题 3: LLMLingua 压缩失败

**症状**: 文本文件上传但没有压缩

**解决方案**:
1. 确认 llmlingua 已安装:
   ```bash
   docker exec -it open-webui-extensions python -c "import llmlingua; print('OK')"
   ```

2. 检查文件大小（只有大文件才会压缩）

3. 查看错误日志:
   ```bash
   docker logs open-webui-extensions 2>&1 | grep -i "llmlingua"
   ```

### 问题 4: 代码执行器安全问题

**症状**: 代码执行失败或安全错误

**解决方案**:
1. 检查安全策略配置

2. 确认代码文件标记为可执行:
   ```python
   # 在文件元数据中设置
   {
     "execute_code": True
   }
   ```

3. 查看安全检查日志

## 高级测试

### 测试扩展间的协作

1. 上传一个 Python 代码文件
2. 验证 Qwen2.5-Coder 分析了代码
3. 验证 LLMLingua 压缩了文档（如果有文档注释）
4. 验证 Source Mapper 创建了源映射

### 测试并发处理

```bash
# 同时上传多个文件
for i in {1..5}; do
  curl -X POST http://localhost:3000/api/v1/files/ \
    -H "Content-Type: multipart/form-data" \
    -F "file=@test$i.txt" &
done
wait
```

### 测试错误恢复

```bash
# 停止 Ollama 服务
docker stop open-webui-ollama

# 上传代码文件
# 应该仍然能工作，只是 Qwen 分析会失败

# 重启 Ollama
docker start open-webui-ollama
```

## 性能测试

### 文件大小限制

测试不同大小的文件:
- 小文件 (< 1KB)
- 中等文件 (10KB - 100KB)
- 大文件 (> 1MB)

```bash
# 生成测试文件
dd if=/dev/zero of=large_test.txt bs=1024 count=1024  # 1MB 文件
```

### 并发用户

使用工具如 `ab` (Apache Bench) 或 `wrk` 进行并发测试:

```bash
# 安装 wrk
# Ubuntu/Debian: sudo apt-get install wrk
# macOS: brew install wrk

# 测试 API 并发
wrk -t12 -c400 -d30s http://localhost:3000/api/v1/extensions/
```

## 清理

### 停止所有服务

```bash
./start-extensions.sh
# 选择选项 6
```

或

```bash
docker-compose -f docker-compose.extensions.yaml down
```

### 清理数据卷

```bash
# 删除所有数据（注意：这会删除所有聊天记录和上传的文件）
docker volume rm open-webui_open-webui
docker volume rm open-webui_ollama
```

### 完全重置

```bash
# 停止并删除所有容器和卷
docker-compose -f docker-compose.extensions.yaml down -v
docker rmi open-webui:extensions
```

## 支持

如果遇到问题:

1. 检查本文档的故障排除部分
2. 查看日志文件
3. 提交 Issue 到项目仓库

## 验证检查清单

使用此清单确保所有功能正常:

- [ ] Open WebUI 服务在 http://localhost:3000 正常运行
- [ ] Extensions API 返回 4 个扩展
- [ ] Qwen2.5-Coder 扩展已启用（如果使用 Ollama）
- [ ] LLMLingua 扩展已启用
- [ ] Code Executor 扩展已启用
- [ ] Source Mapper 扩展已启用
- [ ] 可以成功上传代码文件
- [ ] 可以成功上传文本文件
- [ ] 文件处理状态可以查询
- [ ] 扩展日志显示正常处理
- [ ] 压缩功能正常工作
- [ ] 原文回溯功能正常工作

完成所有检查项目后，扩展系统即可投入使用！ 🎉

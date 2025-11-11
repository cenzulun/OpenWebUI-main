# Docker开发环境快速指南

## 🚀 快速开始

### 1. 使用补丁模式（推荐）

```bash
# 启动开发环境
./scripts/dev-start.sh patch

# 测试功能
./scripts/test-dify.sh
```

### 2. 使用完整开发环境

```bash
# 启动完整开发环境
./scripts/dev-start.sh full
```

### 3. 停止环境

```bash
# 停止所有服务
./scripts/dev-start.sh stop
```

## 📁 可用方案

| 方案 | 命令 | 说明 | 适用场景 |
|------|------|------|----------|
| **补丁模式** | `./scripts/dev-start.sh patch` | 只挂载Dify相关文件，快速测试 | ✅ 功能验证，⚡ 快速启动 |
| **完整开发** | `./scripts/dev-start.sh full` | 挂载所有源码，完全热重载 | 🔧 深度开发，🎨 UI调试 |
| **前后端分离** | `./scripts/dev-start.sh frontend` | 独立的前后端服务 | 🚀 前端开发，⚙️ 后端调试 |

## 🔧 配置说明

### 环境变量配置

编辑 `.env.local` 文件：

```bash
# Dify平台配置
VITE_DIFY_BASE_URL=http://192.168.1.4:30002
VITE_DIFY_ENABLED=true
VITE_DIFY_DEBUG=true

# Open WebUI配置
WEBUI_SECRET_KEY=your-secret-key-here
```

### Docker Compose配置

三个主要的配置文件：

- `docker-compose.patch.yml` - 补丁模式（推荐）
- `docker-compose.dev.yml` - 完整开发环境
- `docker-compose.frontend.yml` - 前后端分离模式

## 🎯 测试流程

### 1. 启动服务

```bash
./scripts/dev-start.sh patch
```

### 2. 访问应用

- 地址：http://localhost:3000
- 登录后查看用户菜单中的"Dify AI Platform"按钮

### 3. 配置Dify

1. 进入设置 → "Dify Integration"
2. 配置Dify平台地址
3. 保存配置

### 4. 测试功能

```bash
./scripts/test-dify.sh
```

## 🔍 问题排查

### 查看日志

```bash
# 查看容器日志
./scripts/dev-start.sh logs

# 查看Docker日志
docker logs open-webui-patch
```

### 常见问题

#### 1. 按钮不显示

```bash
# 检查容器中的文件
docker exec open-webui-patch ls -la /app/src/lib/components/icons/Dify.svelte

# 检查环境变量
docker exec open-webui-patch env | grep DIFY
```

#### 2. 配置不生效

清除浏览器缓存并刷新页面，或在设置页面重新保存配置。

#### 3. 跳转失败

检查Dify平台是否可达：

```bash
curl http://192.168.1.4:30002
```

## 📂 文件结构

### 挂载的关键文件

```
src/lib/components/icons/Dify.svelte          # Dify图标
src/lib/config/dify.ts                        # 配置管理
src/lib/utils/dify-sso.ts                     # SSO工具
src/lib/components/chat/Settings/Dify.svelte   # 设置组件
src/lib/components/layout/Sidebar/UserMenu.svelte # 用户菜单
src/lib/components/chat/SettingsModal.svelte    # 设置模态框
```

### 开发脚本

```
scripts/
├── dev-start.sh     # 启动脚本
├── watch-sync.sh    # 文件监控（可选）
└── test-dify.sh     # 功能测试
```

## 🔄 热重载

### 自动重载

补丁模式和完整开发模式都支持自动重载，修改文件后会自动更新。

### 手动重启

如果自动重载不工作，可以手动重启：

```bash
docker restart open-webui-patch
```

### 文件监控

如果需要更精确的文件监控：

```bash
# 安装监控工具（macOS）
brew install fswatch

# 启动监控
./scripts/watch-sync.sh
```

## 🚀 部署到生产

开发测试完成后，可以构建生产镜像：

```bash
# 停止开发环境
./scripts/dev-start.sh stop

# 构建生产镜像
docker build -t open-webui-with-dify .

# 运行生产镜像
docker run -d -p 3000:8080 \
  -e VITE_DIFY_BASE_URL=http://your-dify-domain.com \
  -v open-webui-data:/app/backend/data \
  open-webui-with-dify
```

## 💡 开发技巧

1. **使用浏览器开发者工具**：启用调试模式查看详细日志
2. **分步测试**：先测试按钮显示，再测试跳转功能
3. **版本控制**：定期提交代码变更，便于回滚
4. **环境隔离**：开发和生产使用不同的环境变量

## 🆘 获取帮助

如果遇到问题：

1. 查看容器日志：`docker logs open-webui-patch`
2. 运行测试脚本：`./scripts/test-dify.sh`
3. 检查网络连接：确保能访问Dify平台
4. 查看浏览器控制台错误信息
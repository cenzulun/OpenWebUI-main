#!/bin/bash

# Open WebUI Dify集成开发启动脚本

set -e

echo "🚀 启动Open WebUI Dify集成开发环境..."

# 检查Docker是否运行
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker未运行，请先启动Docker"
    exit 1
fi

# 创建网络（如果不存在）
echo "📡 检查Docker网络..."
docker network create open-webui-network 2>/dev/null || true

# 选择启动模式
case "${1:-patch}" in
    "full")
        echo "🔧 启动完整开发环境..."
        docker-compose -f docker-compose.dev.yml up -d
        echo "✅ 完整开发环境已启动"
        echo "🌐 前端地址: http://localhost:3000"
        echo "🔧 修改代码会自动重载"
        ;;
    "frontend")
        echo "🎨 启动前端开发服务器..."
        docker-compose -f docker-compose.frontend.yml up -d
        echo "✅ 前端开发环境已启动"
        echo "🌐 前端地址: http://localhost:5173"
        echo "🌐 后端地址: http://localhost:8080"
        ;;
    "patch")
        echo "🩹 启动补丁模式（推荐）..."
        docker-compose -f docker-compose.patch.yml up -d
        echo "✅ 补丁模式已启动"
        echo "🌐 访问地址: http://localhost:3000"
        echo "🔧 只有Dify相关文件会热重载"
        ;;
    "stop")
        echo "🛑 停止所有开发环境..."
        docker-compose -f docker-compose.dev.yml down
        docker-compose -f docker-compose.frontend.yml down
        docker-compose -f docker-compose.patch.yml down
        echo "✅ 开发环境已停止"
        ;;
    "logs")
        echo "📋 查看日志..."
        docker-compose -f docker-compose.patch.yml logs -f
        ;;
    *)
        echo "用法: $0 {full|frontend|patch|stop|logs}"
        echo ""
        echo "模式说明:"
        echo "  full     - 完整开发环境，所有代码热重载"
        echo "  frontend - 前后端分离开发模式"
        echo "  patch    - 补丁模式，只挂载修改的文件（推荐）"
        echo "  stop     - 停止所有开发环境"
        echo "  logs     - 查看运行日志"
        exit 1
        ;;
esac

echo ""
echo "📚 开发指南:"
echo "  1. 修改src/下的文件会自动重载"
echo "  2. 浏览器开发者工具查看调试信息"
echo "  3. 在设置中找到'Dify Integration'进行配置"
echo "  4. 使用 './scripts/dev-start.sh logs' 查看日志"
echo ""
echo "🎯 测试Dify集成:"
echo "  1. 登录Open WebUI"
echo "  2. 在用户菜单中点击'Dify AI Platform'"
echo "  3. 检查是否成功跳转到Dify平台"
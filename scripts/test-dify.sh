#!/bin/bash

# Dify集成功能测试脚本

set -e

BASE_URL="http://localhost:3000"
DIFY_URL="http://192.168.1.4:30002"

echo "🧪 测试Open WebUI Dify集成功能..."

# 检查Open WebUI是否运行
echo "1. 检查Open WebUI状态..."
if curl -s "$BASE_URL/health" > /dev/null; then
    echo "✅ Open WebUI运行正常"
else
    echo "❌ Open WebUI未运行，请先启动服务"
    exit 1
fi

# 检查Dify平台是否可达
echo "2. 检查Dify平台连接..."
if curl -s "$DIFY_URL" > /dev/null || curl -s "$DIFY_URL/health" > /dev/null; then
    echo "✅ Dify平台可达"
else
    echo "⚠️  Dify平台不可达，请检查网络连接"
fi

# 检查环境变量
echo "3. 检查环境配置..."
echo "   - VITE_DIFY_BASE_URL: ${VITE_DIFY_BASE_URL:-未设置}"
echo "   - VITE_DIFY_ENABLED: ${VITE_DIFY_ENABLED:-未设置}"
echo "   - VITE_DIFY_DEBUG: ${VITE_DIFY_DEBUG:-未设置}"

# 检查容器中的文件
echo "4. 检查容器文件..."
CONTAINER_NAME="open-webui-patch"

if docker ps | grep -q "$CONTAINER_NAME"; then
    echo "✅ 容器运行中"

    # 检查关键文件是否存在
    echo "   检查Dify相关文件..."
    docker exec "$CONTAINER_NAME" ls -la /app/src/lib/components/icons/Dify.svelte > /dev/null 2>&1 && echo "   ✅ Dify.svelte" || echo "   ❌ Dify.svelte"
    docker exec "$CONTAINER_NAME" ls -la /app/src/lib/config/dify.ts > /dev/null 2>&1 && echo "   ✅ dify.ts" || echo "   ❌ dify.ts"
    docker exec "$CONTAINER_NAME" ls -la /app/src/lib/utils/dify-sso.ts > /dev/null 2>&1 && echo "   ✅ dify-sso.ts" || echo "   ❌ dify-sso.ts"
    docker exec "$CONTAINER_NAME" ls -la /app/src/lib/components/chat/Settings/Dify.svelte > /dev/null 2>&1 && echo "   ✅ Dify设置组件" || echo "   ❌ Dify设置组件"

else
    echo "❌ 容器未运行"
fi

# 生成测试用的SSO URL
echo "5. 生成测试用SSO URL..."
if [ -n "$WEBUI_SECRET_KEY" ]; then
    # 模拟用户数据
    USER_EMAIL="test@example.com"
    USER_NAME="Test User"
    TIMESTAMP=$(date +%s)
    TOKEN="mock-jwt-token"

    SSO_URL="${DIFY_URL}/auth/openwebui-sso?email=${USER_EMAIL}&name=${USER_NAME}&token=${TOKEN}&timestamp=${TIMESTAMP}&source=openwebui"

    echo "   测试SSO URL:"
    echo "   $SSO_URL"
    echo ""
    echo "   可以在浏览器中访问此URL测试SSO功能"
else
    echo "⚠️  未设置WEBUI_SECRET_KEY，跳过SSO URL生成"
fi

echo ""
echo "🎯 手动测试步骤:"
echo "1. 访问: $BASE_URL"
echo "2. 登录Open WebUI"
echo "3. 点击用户菜单"
echo "4. 查找'Dify AI Platform'按钮"
echo "5. 点击按钮测试跳转功能"
echo ""
echo "🐛 问题排查:"
echo "1. 按钮不显示 → 检查浏览器控制台错误"
echo "2. 配置不生效 → 检查设置中的'Dify Integration'页面"
echo "3. 跳转失败 → 检查网络和CORS设置"
echo "4. 查看容器日志: docker logs $CONTAINER_NAME"
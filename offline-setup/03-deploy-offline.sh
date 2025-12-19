#!/bin/bash
# 离线环境部署脚本

set -e

echo "=== Open WebUI 离线部署脚本 ==="

# 1. 加载镜像
echo "1. 加载Docker镜像..."
if [ -f "open-webui-main.tar.gz" ]; then
    gunzip -c open-webui-main.tar.gz | docker load
    docker tag ghcr.io/open-webui/open-webui:main open-webui:offline
    echo "✅ 镜像加载完成"
else
    echo "❌ 未找到镜像文件 open-webui-main.tar.gz"
    exit 1
fi

# 2. 创建网络
echo "2. 创建Docker网络..."
docker network create open-webui-network 2>/dev/null || echo "网络已存在"

# 3. 创建数据卷
echo "3. 创建数据卷..."
docker volume create open-webui-data 2>/dev/null || echo "数据卷已存在"

# 4. 启动服务
echo "4. 启动Open WebUI服务..."
docker-compose -f docker-compose.offline.yaml up -d

# 5. 等待服务启动
echo "5. 等待服务启动..."
sleep 15

# 6. 检查服务状态
echo "6. 检查服务状态..."
docker-compose -f docker-compose.offline.yaml ps

echo ""
echo "✅ 离线部署完成！"
echo "📍 访问地址: http://localhost:3000"
echo "📁 数据位置: Docker卷 open-webui-data"

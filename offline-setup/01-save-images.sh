#!/bin/bash
# 保存Open WebUI镜像到离线文件

echo "=== 保存Open WebUI镜像到离线文件 ==="

# 1. 拉取镜像
docker pull ghcr.io/open-webui/open-webui:main

# 2. 保存为tar文件
docker save ghcr.io/open-webui/open-webui:main | gzip > open-webui-main.tar.gz

echo "✅ 镜像已保存到 open-webui-main.tar.gz"

# 3. 显示镜像信息
docker images | grep open-webui

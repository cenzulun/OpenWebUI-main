#!/bin/bash

# 文件同步监控脚本（用于不支持热重载的情况）

set -e

SOURCE_DIR="/Users/mac/github-local/open-webui-main"
TARGET_CONTAINER="open-webui-patch"

echo "👀 监控文件变化..."

# 使用inotifywait监控文件变化（Linux）
if command -v inotifywait > /dev/null 2>&1; then
    echo "📁 使用inotifywait监控文件..."
    while inotifywait -r -e modify,create,delete --format '%w%f' \
        "$SOURCE_DIR/src/lib/components/icons/Dify.svelte" \
        "$SOURCE_DIR/src/lib/config/dify.ts" \
        "$SOURCE_DIR/src/lib/utils/dify-sso.ts" \
        "$SOURCE_DIR/src/lib/components/chat/Settings/Dify.svelte" \
        "$SOURCE_DIR/src/lib/components/layout/Sidebar/UserMenu.svelte" \
        "$SOURCE_DIR/src/lib/components/chat/SettingsModal.svelte"; do

        echo "🔄 检测到文件变化，重启容器..."
        docker restart "$TARGET_CONTAINER"
        echo "✅ 容器已重启"
    done

# 使用fswatch监控文件变化（macOS）
elif command -v fswatch > /dev/null 2>&1; then
    echo "📁 使用fswatch监控文件..."
    fswatch -o \
        "$SOURCE_DIR/src/lib/components/icons/Dify.svelte" \
        "$SOURCE_DIR/src/lib/config/dify.ts" \
        "$SOURCE_DIR/src/lib/utils/dify-sso.ts" \
        "$SOURCE_DIR/src/lib/components/chat/Settings/Dify.svelte" \
        "$SOURCE_DIR/src/lib/components/layout/Sidebar/UserMenu.svelte" \
        "$SOURCE_DIR/src/lib/components/chat/SettingsModal.svelte" | while read; do

        echo "🔄 检测到文件变化，重启容器..."
        docker restart "$TARGET_CONTAINER"
        echo "✅ 容器已重启"
    done

else
    echo "❌ 需要安装inotifywait(Linux)或fswatch(macOS)"
    echo ""
    echo "安装命令:"
    echo "  Ubuntu/Debian: sudo apt-get install inotify-tools"
    echo "  macOS: brew install fswatch"
    exit 1
fi
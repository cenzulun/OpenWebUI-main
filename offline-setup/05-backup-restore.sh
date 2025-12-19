#!/bin/bash
# 数据备份与恢复工具

set -e

BACKUP_DIR="./backups/$(date +%Y%m%d_%H%M%S)"
mkdir -p $BACKUP_DIR

echo "=== Open WebUI 数据备份与恢复工具 ==="
echo "备份目录: $BACKUP_DIR"

# 备份函数
backup_data() {
    echo "1. 备份数据库..."
    docker exec open-webui-offline sqlite3 /app/backend/data/webui.db ".dump" > $BACKUP_DIR/webui-db.sql

    echo "2. 备份上传文件..."
    docker run --rm -v open-webui-data:/data -v $(pwd):/backup alpine tar czf /backup/$BACKUP_DIR/webui-data.tar.gz -C /data .
    echo "✅ 数据备份完成: $BACKUP_DIR"

    echo "3. 生成备份信息..."
    cat > $BACKUP_DIR/backup-info.txt << EOF
Open WebUI 备份信息
===================
备份时间: $(date)
容器名: open-webui-offline
数据卷: open-webui-data
文件列表:
- webui-db.sql (数据库)
- webui-data.tar.gz (上传文件)
EOF

    echo "✅ 备份信息已保存"
}

# 恢复函数
restore_data() {
    echo "请输入备份目录路径:"
    read -r BACKUP_PATH

    if [ ! -d "$BACKUP_PATH" ]; then
        echo "❌ 备份目录不存在: $BACKUP_PATH"
        exit 1
    fi

    echo "⚠️  警告: 此操作将覆盖当前数据！"
    echo "继续吗？(y/N)"
    read -r CONFIRM

    if [ "$CONFIRM" != "y" ]; then
        echo "操作已取消"
        exit 0
    fi

    echo "1. 停止容器..."
    docker-compose -f docker-compose.offline.yaml down

    echo "2. 清理旧数据..."
    docker volume rm open-webui-data 2>/dev/null || true
    docker volume create open-webui-data

    echo "3. 恢复数据库..."
    docker run --rm -v open-webui-data:/data -v $BACKUP_PATH:/backup alpine tar xzf /backup/webui-data.tar.gz -C /data

    echo "4. 恢复数据库文件..."
    docker cp $BACKUP_PATH/webui-db.sql open-webui-offline:/tmp/
    docker exec open-webui-offline sqlite3 /app/backend/data/webui.db < /tmp/webui-db.sql

    echo "5. 启动容器..."
    docker-compose -f docker-compose.offline.yaml up -d

    echo "✅ 数据恢复完成"
}

# 主菜单
echo ""
echo "请选择操作:"
echo "1) 备份数据"
echo "2) 恢复数据"
echo "3) 退出"
read -r CHOICE

case $CHOICE in
    1)
        backup_data
        ;;
    2)
        restore_data
        ;;
    3)
        echo "退出"
        exit 0
        ;;
    *)
        echo "无效选择"
        exit 1
        ;;
esac

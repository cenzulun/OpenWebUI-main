#!/bin/bash
# 离线环境验证脚本

echo "=== Open WebUI 离线环境验证 ==="

# 1. 检查容器状态
echo "1. 检查容器状态..."
STATUS=$(docker inspect -f '{{.State.Status}}' open-webui-offline 2>/dev/null || echo "not_found")
if [ "$STATUS" = "running" ]; then
    echo "✅ 容器运行正常"
else
    echo "❌ 容器状态异常: $STATUS"
    exit 1
fi

# 2. 检查端口
echo "2. 检查端口3000..."
if netstat -tuln | grep -q ":3000 "; then
    echo "✅ 端口3000已监听"
else
    echo "❌ 端口3000未监听"
fi

# 3. 检查Web UI
echo "3. 检查Web UI响应..."
if curl -s http://localhost:3000 >/dev/null 2>&1; then
    echo "✅ Web UI响应正常"
else
    echo "❌ Web UI无响应"
fi

# 4. 检查文件解析功能
echo "4. 检查文件解析功能..."
docker exec open-webui-offline python3 -c "
import sys
sys.path.insert(0, '/app/backend')
from open_webui.utils.file_parser import parse_file

# 测试CSV解析
test_content = b'Name,Age\\n张三,28\\n李四,32'
result = parse_file(test_content, 'test.csv', 'text/csv')

if '张三' in result and '李四' in result:
    print('✅ CSV解析功能正常')
else:
    print('❌ CSV解析功能异常')
    print('解析结果:', result[:100])

# 测试TXT解析
test_content = b'Hello World'
result = parse_file(test_content, 'test.txt', 'text/plain')

if 'Hello World' in result:
    print('✅ TXT解析功能正常')
else:
    print('❌ TXT解析功能异常')
"

# 5. 检查数据库
echo "5. 检查数据库..."
docker exec open-webui-offline sqlite3 /app/backend/data/webui.db "SELECT COUNT(*) FROM file" 2>/dev/null | grep -q "[0-9]" && echo "✅ 数据库正常" || echo "❌ 数据库异常"

echo ""
echo "=== 验证完成 ==="

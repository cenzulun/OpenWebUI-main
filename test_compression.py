#!/usr/bin/env python3
"""
测试分层压缩功能
"""

import sys
sys.path.insert(0, '/app/backend')

import asyncio
import time
from layered_compression import LayeredCompression

async def test_layered_compression():
    """测试分层压缩功能"""

    print("=" * 60)
    print("🧪 测试分层压缩功能")
    print("=" * 60)

    # 初始化压缩器
    compressor = LayeredCompression(
        enabled=True,
        threshold=1000,  # 小阈值用于测试
        compression_ratio=0.5,
    )

    # 创建测试内容
    test_content = """
# 项目概述

本项目是一个大型的企业级软件系统开发项目。

## 技术架构

系统采用微服务架构设计，使用Spring Cloud框架。

### 核心组件

1. 用户服务
2. 订单服务
3. 支付服务

## 性能指标

- 并发用户：100,000
- 响应时间：<200ms
- 可用性：99.9%

## 结论

系统设计合理，性能达标。

---

# 详细技术文档

这里是大量的技术细节内容...
（此处省略1000字）

## 数据库设计

系统采用多数据库架构：
- 主库：MySQL 8.0
- 缓存：Redis 6.0
- 搜索引擎：Elasticsearch 7.0

## 部署架构

- 容器化：Docker + Kubernetes
- 服务网格：Istio
- 监控：Prometheus + Grafana
- 日志：ELK Stack

## 安全设计

- 认证：OAuth 2.0 + JWT
- 授权：RBAC模型
- 加密：AES-256 + TLS 1.3
- 审计：完整的操作日志记录

## 性能优化

- 数据库：读写分离 + 分库分表
- 缓存：多级缓存策略
- CDN：静态资源加速
- 负载均衡：多活部署

## 测试策略

- 单元测试：覆盖率>90%
- 集成测试：关键路径覆盖
- 性能测试：压力测试
- 安全测试：渗透测试

## 上线计划

第一阶段：核心功能上线
第二阶段：扩展功能上线
第三阶段：优化功能上线

## 风险评估

技术风险：中等
进度风险：低
成本风险：低

## 总结

本项目采用先进的技术架构，经过充分的测试验证，
具备良好的可扩展性和可维护性。
""".strip()

    print(f"📝 测试内容长度: {len(test_content)} 字符")

    # 估算token数
    estimated_tokens = len(test_content) // 2  # 2字符/token
    print(f"📊 估算Token数: {estimated_tokens}")
    print(f"🎯 压缩阈值: {compressor.threshold} tokens")

    # 执行压缩
    print("\n🚀 开始压缩...")
    start_time = time.time()

    try:
        compressed_content, compression_info = await compressor.process_content(
            content=test_content,
            user_question="系统的技术架构是什么？"
        )

        end_time = time.time()
        compression_time = end_time - start_time

        print(f"\n✅ 压缩完成！用时: {compression_time:.2f}秒")
        print(f"📊 压缩信息:")
        print(f"   - 原始Token数: {compression_info.get('original_tokens', 0)}")
        print(f"   - 压缩后Token数: {compression_info.get('final_tokens', 0)}")
        print(f"   - 压缩比: {compression_info.get('compression_ratio', 0):.2%}")
        print(f"   - 是否压缩: {compression_info.get('compressed', False)}")

        print(f"\n📄 压缩后内容长度: {len(compressed_content)} 字符")
        print(f"📄 压缩后内容预览:")
        print("-" * 60)
        print(compressed_content[:500] + "..." if len(compressed_content) > 500 else compressed_content)
        print("-" * 60)

        if compression_info.get('compressed', False):
            print("\n🎉 测试通过！分层压缩功能正常工作")
        else:
            print("\n⚠️ 内容未被压缩（可能未超过阈值）")

    except Exception as e:
        print(f"\n❌ 压缩失败: {e}")
        import traceback
        traceback.print_exc()

    print("\n" + "=" * 60)

if __name__ == "__main__":
    asyncio.run(test_layered_compression())

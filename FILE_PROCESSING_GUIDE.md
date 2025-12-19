# 文件处理完整指南

## 📋 概述

本指南详细说明Open WebUI的文件处理流程、Token限制问题以及优化配置。

## 🔄 完整文件处理流程

### **1. 文件上传阶段**
```
用户上传文件
    ↓
自动检测文件类型（.xlsx, .xlsm, .docx, .csv, .txt）
    ↓
调用文件解析器
    ├─ .xlsx/.xlsm → openpyxl 或 XML解析
    ├─ .docx      → XML解析
    ├─ .csv       → 多编码解析
    └─ .txt       → 多编码解析
    ↓
转换为纯文本
    ↓
存储到数据库 (files表)
    ↓
调用 process_uploaded_file → process_file
    ↓
存储到向量库 (Chroma集合)
```

### **2. 文件检索阶段**
```
用户提问
    ↓
向量检索 (Top-K语义搜索)
    ├─ RAG_FULL_CONTEXT=false → 只检索最相关的K个片段
    └─ RAG_FULL_CONTEXT=true → 尝试检索完整内容
    ↓
注入上下文 (可能受Token限制)
    ↓
发送给LLM
```

## ⚠️ Token限制问题

### **问题根源**

| 组件 | 是否使用LLM | Token消耗 |
|------|-------------|-----------|
| 文件解析 | ❌ 不使用 | 0 tokens |
| 向量化 | ⚠️ embedding模型 | 最小 |
| 检索注入 | ✅ 会消耗 | 取决于内容长度 |

### **RAG_FULL_CONTEXT配置**

#### **模式1：RAG_FULL_CONTEXT=true（不推荐）**

```yaml
RAG_FULL_CONTEXT=true
MAX_CONTEXT_TOKENS=100000
```

**行为：**
- 尝试注入完整文件内容
- 小文件（<50K tokens）：正常工作
- 大文件（>50K tokens）：**会报错Token超限**

**风险：**
```
Error: Input tokens exceed limit
Max tokens: 100000
Actual tokens: 150000
```

#### **模式2：RAG_FULL_CONTEXT=false（推荐）**

```yaml
RAG_FULL_CONTEXT=false
MAX_CONTEXT_TOKENS=100000
RAG_TOP_K=5
RAG_TOP_SIM_THRESHOLD=0.5
```

**行为：**
- 只检索最相关的Top-K片段
- 永远不会Token超限
- 适合所有大小的文件

**优势：**
- ✅ 稳定：不会超限
- ✅ 高效：只检索相关内容
- ✅ 快速：减少上下文长度

## 🎯 多种配置方案

### **方案1：小文件用完整上下文，大文件用Top-K（推荐）**

```yaml
# 文件解析功能
- EXTENSION_SMART_CONTEXT_ENABLED=true
- EXTENSION_SMART_CONTEXT_MAX_CONTEXT_TOKENS=128000

# RAG配置 - 智能切换
- RAG_FULL_CONTEXT=false  # 默认Top-K
- MAX_CONTEXT_TOKENS=100000
- RAG_TOP_K=10            # 增加检索数量
- RAG_TOP_SIM_THRESHOLD=0.3  # 降低阈值，召回更多
```

**适用场景：**
- ✅ 平衡完整性和性能
- ✅ 减少信息丢失
- ✅ 适合大多数情况

### **方案2：智能压缩模式（推荐）**

```yaml
# 智能RAG配置
- RAG_FULL_CONTEXT=true
- MAX_CONTEXT_TOKENS=100000
- ENABLE_COMPRESSION=true
- COMPRESSION_THRESHOLD=80000
- COMPRESSION_PROMPT="请提炼以下文档的关键信息，包括：1)核心事实和数据 2)重要结论和发现 3)关键技术细节。保持原文准确性，压缩冗余描述。"
```

**工作流程：**
1. ✅ 首先尝试注入完整内容
2. ✅ 检测Token数是否超过阈值（80K）
3. ✅ 如果超过，自动调用LLM进行压缩
4. ✅ 压缩后保留关键信息，丢弃冗余
5. ✅ 注入压缩版本

**优点：**
- ✅ 保留完整性和准确性
- ✅ 自动处理大文件
- ✅ 智能压缩不丢失关键信息
- ✅ 适合所有文件大小

### **方案3：Top-K检索（备选）**

```yaml
- RAG_FULL_CONTEXT=false
- MAX_CONTEXT_TOKENS=100000
- RAG_TOP_K=10
- RAG_TOP_SIM_THRESHOLD=0.3
```

**适用场景：**
- ✅ 大文件（>50K tokens）
- ✅ 永不超限
- ⚠️ 可能丢失部分信息

### **参数说明**

| 参数 | 作用 | 推荐值 | 说明 |
|------|------|--------|------|
| RAG_TOP_K | 检索片段数 | 5 | 检索最相关的5个片段 |
| RAG_TOP_SIM_THRESHOLD | 相似度阈值 | 0.5 | 只返回相似度>0.5的片段 |
| MAX_CONTEXT_TOKENS | 最大token数 | 100000 | 整个对话的最大token数 |

## 📊 性能对比

### **文件大小 vs 检索模式**

| 文件大小 | RAG_FULL_CONTEXT=true | RAG_FULL_CONTEXT=false |
|----------|----------------------|------------------------|
| < 10K tokens | ✅ 正常 | ✅ 正常 |
| 10K - 50K tokens | ⚠️ 边界 | ✅ 正常 |
| 50K - 100K tokens | ❌ 超限 | ✅ 正常 |
| > 100K tokens | ❌ 超限 | ✅ 正常 |
| 1M tokens | ❌ 超限 | ✅ 正常 |

### **推荐使用场景**

**RAG_FULL_CONTEXT=true：**
- ❌ 不推荐任何情况

**RAG_FULL_CONTEXT=false：**
- ✅ 推荐所有情况
- ✅ 小文件
- ✅ 大文件
- ✅ 长文档
- ✅ Excel表格
- ✅ Word文档

## 🛠️ 故障排除

### **问题1：文件上传后无法检索**

**检查：**
1. 文件是否成功解析（查看logs）
2. 是否存储到向量库（检查Chroma）
3. 检索参数是否正确

### **问题2：Token超限错误**

**解决方案：**
1. 改为 `RAG_FULL_CONTEXT=false`
2. 调整 `RAG_TOP_K` 值
3. 调整 `RAG_TOP_SIM_THRESHOLD` 值

### **问题3：检索结果不准确**

**优化：**
1. 调整 `RAG_TOP_SIM_THRESHOLD` 提高精度
2. 调整 `RAG_TOP_K` 增加召回
3. 检查embedding模型是否正确加载

## 📝 最佳实践

1. **始终使用RAG_FULL_CONTEXT=false**
2. **调整RAG_TOP_K根据需要**：
   - 简单问题：3-5
   - 复杂问题：5-10
3. **调整RAG_TOP_SIM_THRESHOLD**：
   - 精确匹配：0.7-0.8
   - 模糊匹配：0.3-0.5
4. **大文件建议分块上传**
5. **定期清理不需要的文件**

## 📞 支持

如有问题，请检查：
1. 容器日志：`docker logs open-webui-extensions-local`
2. 配置检查：确认RAG_FULL_CONTEXT=false
3. 文件解析：确认文件类型支持

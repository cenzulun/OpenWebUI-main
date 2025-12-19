#!/bin/bash
# 缓存embedding模型到本地

echo "=== 缓存embedding模型 ==="

# 模型缓存目录
MODEL_CACHE_DIR="./model-cache"
mkdir -p $MODEL_CACHE_DIR

# 下载embedding模型（用于文件向量化）
echo "下载embedding模型..."
# 使用sentence-transformers缓存
python3 -c "
import os
import sentence_transformers
from sentence_transformers import SentenceTransformer

# 强制下载并缓存模型
model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
model.save('$MODEL_CACHE_DIR/all-MiniLM-L6-v2')
print('✅ Embedding模型已缓存到', '$MODEL_CACHE_DIR/all-MiniLM-L6-v2')
"

# 如果使用Ollama模型，需要单独下载
# ollama pull qwen2.5-coder:0.5b

echo "✅ 模型缓存完成"

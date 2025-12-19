#!/usr/bin/env python3
"""
语义感知智能压缩策略
比用户的想法更智能：按语义分段 + 重要性分层 + 上下文感知压缩
"""

import logging
from typing import Tuple, List, Dict, Optional
import re

log = logging.getLogger(__name__)


class SemanticCompression:
    """语义感知智能压缩处理器"""

    def __init__(
        self,
        enabled: bool = True,
        base_threshold: int = 50000,  # 基础阈值
        importance_weights: Dict[str, float] = None,
        llm_client=None,
    ):
        """
        初始化语义压缩器

        Args:
            enabled: 是否启用压缩
            base_threshold: 基础阈值
            importance_weights: 重要性权重配置
            llm_client: LLM客户端
        """
        self.enabled = enabled
        self.base_threshold = base_threshold
        self.importance_weights = importance_weights or self._default_importance_weights()
        self.llm_client = llm_client

    def _default_importance_weights(self) -> Dict[str, float]:
        """默认重要性权重"""
        return {
            "摘要": 1.0,  # 最高优先级
            "结论": 1.0,
            "关键数据": 0.9,
            "技术参数": 0.9,
            "核心概念": 0.8,
            "详细说明": 0.6,
            "示例": 0.5,
            "附录": 0.3,  # 最低优先级
            "参考资料": 0.2,
        }

    async def process_content(
        self,
        content: str,
        user_question: Optional[str] = None,
    ) -> Tuple[str, dict]:
        """
        语义感知处理内容

        Args:
            content: 原始内容
            user_question: 用户问题（可选）

        Returns:
            tuple: (处理后的内容, 处理信息)
        """
        if not self.enabled:
            return content, {"method": "direct", "compressed": False}

        # 1. 语义分段
        segments = self._semantic_segmentation(content)

        # 2. 计算重要性得分
        scored_segments = self._calculate_importance(segments, user_question)

        # 3. 分层处理
        processed_segments, info = await self._layered_processing(
            scored_segments, user_question
        )

        # 4. 合并结果
        final_content = "\n\n".join(processed_segments)

        # 5. 生成处理信息
        info.update({
            "method": "semantic_compression",
            "compressed": True,
            "segment_count": len(segments),
            "processed_segments": len(processed_segments)
        })

        return final_content, info

    def _semantic_segmentation(self, content: str) -> List[Dict]:
        """
        语义分段

        Args:
            content: 原始内容

        Returns:
            分段列表，每个分段包含类型和内容
        """
        segments = []

        # 按段落分割
        paragraphs = content.split('\n\n')

        current_segment = {
            "type": "正文",
            "content": "",
            "lines": []
        }

        for para in paragraphs:
            para = para.strip()
            if not para:
                continue

            # 检测段落类型
            segment_type = self._detect_segment_type(para)

            # 如果类型改变，保存当前段并开始新段
            if segment_type != current_segment["type"] and current_segment["content"]:
                segments.append(current_segment)
                current_segment = {
                    "type": segment_type,
                    "content": "",
                    "lines": []
                }

            current_segment["content"] += para + "\n\n"
            current_segment["lines"].append(para)

        # 添加最后一段
        if current_segment["content"]:
            segments.append(current_segment)

        return segments

    def _detect_segment_type(self, text: str) -> str:
        """
        检测段落类型

        Args:
            text: 段落文本

        Returns:
            段落类型
        """
        text = text.strip()

        # 检查是否为标题
        if re.match(r'^#{1,6}\s+', text) or re.match(r'^\d+\.', text):
            return "标题"

        # 检查是否为摘要/概述
        if any(keyword in text for keyword in ["摘要", "概述", "总结", "abstract", "summary"]):
            return "摘要"

        # 检查是否为结论
        if any(keyword in text for keyword in ["结论", "总结", "结论如下", "综上所述"]):
            return "结论"

        # 检查是否为关键数据
        if any(keyword in text for keyword in ["数据", "统计", "结果", "实验数据", "性能指标"]):
            return "关键数据"

        # 检查是否为技术参数
        if any(keyword in text for keyword in ["参数", "配置", "规格", "技术指标"]):
            return "技术参数"

        # 检查是否为代码/示例
        if '```' in text or 'def ' in text or 'class ' in text or 'function' in text.lower():
            return "代码示例"

        # 检查是否为附录
        if any(keyword in text for keyword in ["附录", "参考", "附录A", "附录B"]):
            return "附录"

        # 检查是否为参考资料
        if any(keyword in text for keyword in ["参考文献", "引用", "来源", "reference"]):
            return "参考资料"

        return "正文"

    def _calculate_importance(
        self,
        segments: List[Dict],
        user_question: Optional[str] = None,
    ) -> List[Dict]:
        """
        计算段落重要性得分

        Args:
            segments: 段落列表
            user_question: 用户问题

        Returns:
            带重要性得分的段落列表
        """
        for segment in segments:
            # 基础重要性得分
            base_score = self.importance_weights.get(segment["type"], 0.5)

            # 文本长度调整
            length_factor = min(len(segment["content"]) / 1000, 2.0)

            # 用户问题相关性调整
            relevance_factor = 1.0
            if user_question:
                relevance_factor = self._calculate_relevance(
                    segment["content"], user_question
                )

            # 综合得分
            final_score = base_score * length_factor * relevance_factor

            segment["importance_score"] = final_score
            segment["token_count"] = self._estimate_tokens(segment["content"])

        return segments

    def _calculate_relevance(self, content: str, question: str) -> float:
        """
        计算内容与问题的相关性

        Args:
            content: 文本内容
            question: 用户问题

        Returns:
            相关性得分 (0-2)
        """
        # 简单关键词匹配（实际可以使用更复杂的语义匹配）
        content_lower = content.lower()
        question_lower = question.lower()

        # 提取问题关键词
        question_words = set(re.findall(r'\w+', question_lower))

        # 计算匹配关键词数
        matched_words = sum(1 for word in question_words if word in content_lower)

        # 计算相关性得分
        if not question_words:
            return 1.0

        relevance = matched_words / len(question_words)

        # boost if exact match found
        if any(word in content_lower for word in question_words):
            relevance += 0.5

        return min(relevance, 2.0)  # 最多2倍

    async def _layered_processing(
        self,
        segments: List[Dict],
        user_question: Optional[str] = None,
    ) -> Tuple[List[str], dict]:
        """
        分层处理段落

        Args:
            segments: 带重要性得分的段落列表
            user_question: 用户问题

        Returns:
            tuple: (处理后的段落列表, 处理信息)
        """
        total_tokens = sum(seg["token_count"] for seg in segments)
        processed_segments = []
        token_count = 0
        compressed_segments = 0

        # 按重要性排序（高优先级在前）
        sorted_segments = sorted(
            segments, key=lambda x: x["importance_score"], reverse=True
        )

        for segment in sorted_segments:
            segment_tokens = segment["token_count"]

            # 检查是否超过基础阈值
            if token_count + segment_tokens <= self.base_threshold:
                # 直接保留
                processed_segments.append(segment["content"])
                token_count += segment_tokens

            else:
                # 超过阈值，需要压缩
                remaining_budget = self.base_threshold - token_count

                if remaining_budget > 1000:  # 至少1000 tokens
                    # 部分保留 + 压缩剩余
                    compressed_content = await self._compress_segment(
                        segment, remaining_budget, user_question
                    )
                    processed_segments.append(compressed_content)
                    compressed_segments += 1
                else:
                    # 预算不足，全部压缩
                    compressed_content = await self._compress_segment(
                        segment, 0, user_question
                    )
                    processed_segments.append(compressed_content)
                    compressed_segments += 1

                # 不再增加token_count，因为已压缩

        # 重新排序（保持原始顺序）
        processed_segments.sort(key=len, reverse=True)

        info = {
            "original_tokens": total_tokens,
            "threshold_tokens": self.base_threshold,
            "compressed_segments": compressed_segments,
            "retention_ratio": token_count / total_tokens if total_tokens > 0 else 0
        }

        return processed_segments, info

    async def _compress_segment(
        self,
        segment: Dict,
        remaining_budget: int,
        user_question: Optional[str] = None,
    ) -> str:
        """
        压缩单个段落

        Args:
            segment: 段落信息
            remaining_budget: 剩余预算
            user_question: 用户问题

        Returns:
            压缩后的段落
        """
        if not self.llm_client or remaining_budget < 100:
            return segment["content"]

        # 根据段落类型构建压缩提示
        prompt = self._build_segment_prompt(segment, user_question)

        # 调用LLM
        max_tokens = min(remaining_budget // 2, segment["token_count"] // 3)
        response = await self.llm_client.chat.completions.create(
            model="qwen2.5-coder:0.5b",
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=max_tokens,
        )

        compressed_content = response.choices[0].message.content

        # 添加压缩标记
        compression_header = f"--- {segment['type']} (压缩版) ---\n"
        compression_footer = "\n--- 压缩版结束 ---\n"

        return compression_header + compressed_content + compression_footer

    def _build_segment_prompt(
        self,
        segment: Dict,
        user_question: Optional[str] = None,
    ) -> str:
        """
        构建段落压缩提示

        Args:
            segment: 段落信息
            user_question: 用户问题

        Returns:
            压缩提示
        """
        segment_type = segment["type"]
        content = segment["content"]

        prompt_templates = {
            "摘要": "请提炼以下摘要的关键信息，保持完整性：",
            "结论": "请提炼以下结论的核心要点：",
            "关键数据": "请提炼以下数据的关键信息，保留所有数字：",
            "技术参数": "请提炼以下技术参数的核心内容：",
            "代码示例": "请简化以下代码示例，保留核心逻辑：",
            "正文": "请提炼以下内容的核心要点：",
            "附录": "请提取附录中最重要的信息：",
            "参考资料": "请提炼参考资料的核心信息：",
        }

        prompt = prompt_templates.get(segment_type, "请提炼以下内容的核心要点：")

        if user_question:
            prompt += f"\n特别关注与以下问题相关的信息：{user_question}"

        prompt += f"\n\n原始内容：\n{content}"

        return prompt

    def _estimate_tokens(self, content: str) -> int:
        """估算Token数量"""
        return len(content) // 4


# 使用示例
async def example_usage():
    """使用示例"""

    compressor = SemanticCompression(
        enabled=True,
        base_threshold=50000,
    )

    large_content = "..."  # 大文档内容

    processed_content, info = await compressor.process_content(
        content=large_content,
        user_question="核心技术参数是什么？"
    )

    print(f"原始段落数: {info['segment_count']}")
    print(f"保留比例: {info['retention_ratio']:.2%}")
    print(f"压缩段落数: {info['compressed_segments']}")


if __name__ == "__main__":
    import asyncio

    # 测试
    compressor = SemanticCompression(enabled=True, base_threshold=1000)

    test_content = """
# 项目概述

本项目是一个大型的企业级软件系统。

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
"""

    async def test():
        processed, info = await compressor.process_content(test_content)
        print("处理后内容:")
        print(processed)
        print("\n处理信息:")
        print(info)

    asyncio.run(test())

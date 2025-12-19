#!/usr/bin/env python3
"""
分层智能压缩策略
结合用户的想法：阈值内完整保留 + 超过部分智能压缩
"""

import logging
from typing import Tuple, List, Optional

log = logging.getLogger(__name__)


class LayeredCompression:
    """分层智能压缩处理器"""

    def __init__(
        self,
        enabled: bool = True,
        threshold: int = 60000,  # 阈值：60K tokens
        compression_ratio: float = 0.4,  # 压缩比：压缩到40%
        llm_client=None,
    ):
        """
        初始化分层压缩器

        Args:
            enabled: 是否启用压缩
            threshold: 完整保留的阈值（Token数）
            compression_ratio: 超出部分的压缩比
            llm_client: LLM客户端
        """
        self.enabled = enabled
        self.threshold = threshold
        self.compression_ratio = compression_ratio
        self.llm_client = llm_client

    async def process_content(
        self,
        content: str,
        user_question: Optional[str] = None,
    ) -> Tuple[str, dict]:
        """
        分层处理内容

        Args:
            content: 原始内容
            user_question: 用户问题（可选）

        Returns:
            tuple: (处理后的内容, 处理信息)
        """
        if not self.enabled:
            return content, {"method": "direct", "compressed": False}

        # 估算Token数
        token_count = self._estimate_tokens(content)
        log.info(f"Content token count: {token_count}, threshold: {self.threshold}")

        # 如果没有超过阈值，直接返回
        if token_count <= self.threshold:
            return content, {
                "method": "direct",
                "compressed": False,
                "token_count": token_count,
                "threshold": self.threshold
            }

        # 超过阈值，需要分层处理
        log.info(f"Content exceeds threshold ({token_count} > {self.threshold}), applying layered compression...")

        try:
            # 1. 分割内容
            threshold_content, overflow_content = self._split_content(content)

            # 2. 压缩超出部分
            compressed_overflow = await self._compress_overflow(
                overflow_content, user_question
            )

            # 3. 合并结果
            final_content = threshold_content + "\n\n" + compressed_overflow

            # 4. 生成处理信息
            final_tokens = self._estimate_tokens(final_content)
            compression_info = {
                "method": "layered_compression",
                "compressed": True,
                "original_tokens": token_count,
                "final_tokens": final_tokens,
                "threshold_tokens": self._estimate_tokens(threshold_content),
                "overflow_tokens": self._estimate_tokens(overflow_content),
                "compressed_overflow_tokens": self._estimate_tokens(compressed_overflow),
                "compression_ratio": final_tokens / token_count,
                "threshold": self.threshold
            }

            log.info(f"Layered compression complete: {token_count} -> {final_tokens} tokens")
            log.info(f"Compression ratio: {compression_info['compression_ratio']:.2%}")

            return final_content, compression_info

        except Exception as e:
            log.error(f"Layered compression failed: {e}")
            # 压缩失败，返回原内容
            return content, {
                "method": "direct",
                "compressed": False,
                "error": str(e)
            }

    def _split_content(self, content: str) -> Tuple[str, str]:
        """
        按Token数分割内容

        Args:
            content: 原始内容

        Returns:
            tuple: (阈值内内容, 超出内容)
        """
        # 简单按字符分割（实际应按token分割）
        threshold_chars = self.threshold * 4  # 估算：1 token ≈ 4字符

        if len(content) <= threshold_chars:
            return content, ""

        # 寻找合适的分割点（句号或段落）
        split_point = content.rfind('\n\n', 0, threshold_chars)
        if split_point == -1:
            split_point = content.rfind('\n', 0, threshold_chars)
        if split_point == -1:
            split_point = content.rfind('。', 0, threshold_chars)
        if split_point == -1:
            split_point = threshold_chars

        threshold_content = content[:split_point]
        overflow_content = content[split_point:]

        return threshold_content, overflow_content

    async def _compress_overflow(
        self,
        overflow_content: str,
        user_question: Optional[str] = None,
    ) -> str:
        """
        压缩超出部分

        Args:
            overflow_content: 超出阈值的内容
            user_question: 用户问题

        Returns:
            压缩后的内容
        """
        if not self.llm_client or not overflow_content.strip():
            return overflow_content

        # 构建压缩提示
        prompt = self._build_compression_prompt(overflow_content, user_question)

        # 调用LLM
        response = await self.llm_client.chat.completions.create(
            model="qwen2.5-coder:0.5b",
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=int(len(overflow_content) * self.compression_ratio / 4),
        )

        compressed_content = response.choices[0].message.content

        # 添加压缩标记
        compression_header = "--- 超出阈值内容的智能压缩版本 ---\n"
        compression_footer = "\n--- 压缩版本结束 ---\n"

        return compression_header + compressed_content + compression_footer

    def _build_compression_prompt(
        self,
        content: str,
        user_question: Optional[str] = None,
    ) -> str:
        """
        构建压缩提示

        Args:
            content: 要压缩的内容
            user_question: 用户问题

        Returns:
            压缩提示
        """
        prompt = f"""请对以下文档的超出部分进行智能压缩，要求：

1. **保留核心信息**：
   - 重要事实和数据
   - 关键技术细节
   - 关键结论和发现

2. **压缩策略**：
   - 删除冗余描述和重复内容
   - 简化过长的解释
   - 保留逻辑结构

3. **格式要求**：
   - 使用简洁的要点形式
   - 保持层次结构
   - 确保信息准确

"""

        if user_question:
            prompt += f"4. **针对问题**：请特别关注与以下问题相关的信息：\n{user_question}\n"

        prompt += f"\n需要压缩的内容：\n{content}"

        return prompt

    def _estimate_tokens(self, content: str) -> int:
        """
        估算Token数量

        Args:
            content: 文本内容

        Returns:
            估算的Token数
        """
        # 简单估算：1 token ≈ 4 字符
        return len(content) // 4


# 使用示例
async def example_usage():
    """使用示例"""

    # 初始化分层压缩器
    compressor = LayeredCompression(
        enabled=True,
        threshold=60000,  # 60K tokens阈值
        compression_ratio=0.4,  # 压缩到40%
        llm_client=llm_client,  # 需要配置LLM客户端
    )

    # 模拟大文档内容
    large_content = "..."  # 超过60K tokens的文档内容

    # 分层处理
    processed_content, info = await compressor.process_content(
        content=large_content,
        user_question="文档中的核心技术参数是什么？"
    )

    print(f"原始Token数: {info['original_tokens']}")
    print(f"处理后Token数: {info['final_tokens']}")
    print(f"压缩比: {info['compression_ratio']:.2%}")
    print(f"处理方法: {info['method']}")


if __name__ == "__main__":
    import asyncio

    # 测试
    compressor = LayeredCompression(
        enabled=True,
        threshold=1000,  # 测试用小阈值
        compression_ratio=0.5,
    )

    test_content = "这是一个测试文档。" * 500

    async def test():
        processed, info = await compressor.process_content(test_content)
        print(f"原始长度: {len(test_content)}")
        print(f"处理后长度: {len(processed)}")
        print(f"处理信息: {info}")

    asyncio.run(test())

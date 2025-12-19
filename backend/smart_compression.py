#!/usr/bin/env python3
"""
智能RAG压缩机制
当检测到Token超限时，自动调用LLM进行内容压缩和提炼
"""

import logging
from typing import Optional

log = logging.getLogger(__name__)


class SmartCompression:
    """智能压缩处理器"""

    def __init__(
        self,
        enabled: bool = True,
        threshold: int = 80000,
        compression_prompt: str = None,
        llm_client=None,
    ):
        """
        初始化压缩处理器

        Args:
            enabled: 是否启用压缩
            threshold: 压缩触发阈值（Token数）
            compression_prompt: 压缩提示词
            llm_client: LLM客户端
        """
        self.enabled = enabled
        self.threshold = threshold
        self.compression_prompt = compression_prompt or self._default_prompt()
        self.llm_client = llm_client

    def _default_prompt(self) -> str:
        """默认压缩提示词"""
        return """
请提炼以下文档的关键信息，要求：
1. 保留所有核心事实、数据和数字
2. 提取重要结论和发现
3. 保留关键技术细节和参数
4. 删除冗余描述和重复内容
5. 保持原文的准确性和完整性
6. 按逻辑顺序组织内容

请输出压缩后的内容：
"""

    async def compress_if_needed(
        self,
        content: str,
        user_question: str = None,
    ) -> tuple[str, bool]:
        """
        检查是否需要压缩，如果需要则进行压缩

        Args:
            content: 原始内容
            user_question: 用户问题（可选）

        Returns:
            tuple: (压缩后的内容, 是否进行了压缩)
        """
        if not self.enabled:
            return content, False

        # 估算Token数
        token_count = self._estimate_tokens(content)

        log.info(f"Content token count: {token_count}, threshold: {self.threshold}")

        # 如果没有超过阈值，直接返回
        if token_count <= self.threshold:
            return content, False

        # 超过阈值，需要压缩
        log.info(f"Content exceeds threshold ({token_count} > {self.threshold}), compressing...")

        try:
            compressed_content = await self._compress_content(content, user_question)
            compressed_tokens = self._estimate_tokens(compressed_content)

            log.info(f"Compression complete: {token_count} -> {compressed_tokens} tokens")
            log.info(f"Compression ratio: {compressed_tokens/token_count:.2%}")

            return compressed_content, True

        except Exception as e:
            log.error(f"Compression failed: {e}")
            # 压缩失败，返回原内容
            return content, False

    async def _compress_content(
        self,
        content: str,
        user_question: str = None,
    ) -> str:
        """
        调用LLM进行内容压缩

        Args:
            content: 原始内容
            user_question: 用户问题

        Returns:
            压缩后的内容
        """
        if not self.llm_client:
            raise ValueError("LLM client not configured")

        # 构建压缩提示
        prompt = f"{self.compression_prompt}\n\n"
        prompt += f"原始文档内容：\n{content}\n\n"

        if user_question:
            prompt += f"用户问题：{user_question}\n"
            prompt += "请特别关注与用户问题相关的信息。\n"

        # 调用LLM
        response = await self.llm_client.chat.completions.create(
            model="qwen2.5-coder:0.5b",
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=50000,
        )

        compressed_content = response.choices[0].message.content

        # 添加压缩标记
        compression_info = f"\n\n--- 压缩信息 ---\n"
        compression_info += f"原始长度: {len(content)} 字符\n"
        compression_info += f"压缩后长度: {len(compressed_content)} 字符\n"
        compression_info += f"压缩比: {len(compressed_content)/len(content):.2%}\n"
        compression_info += f"压缩原因: 内容超过Token阈值（{self.threshold}）\n"
        compression_info += "压缩策略: 保留关键信息，删除冗余描述\n"
        compression_info += "--- 压缩信息 ---\n"

        return compressed_content + compression_info

    def _estimate_tokens(self, content: str) -> int:
        """
        估算Token数量（简单估算）

        Args:
            content: 文本内容

        Returns:
            估算的Token数
        """
        # 简单估算：1 token ≈ 4 字符
        # 实际应该使用tokenizer计算
        return len(content) // 4

    def should_use_compression(self, content: str) -> bool:
        """
        检查是否应该使用压缩

        Args:
            content: 文本内容

        Returns:
            是否应该压缩
        """
        if not self.enabled:
            return False

        token_count = self._estimate_tokens(content)
        return token_count > self.threshold


# 使用示例
async def example_usage():
    """使用示例"""

    # 初始化压缩器
    compressor = SmartCompression(
        enabled=True,
        threshold=80000,
        llm_client=llm_client,  # 需要配置LLM客户端
    )

    # 模拟大文档内容
    large_content = "..."  # 超过阈值的文档内容

    # 检查是否需要压缩
    if compressor.should_use_compression(large_content):
        print("文档过大，将进行压缩...")

    # 进行压缩
    compressed_content, was_compressed = await compressor.compress_if_needed(
        content=large_content,
        user_question="文档中的关键技术参数是什么？"
    )

    if was_compressed:
        print(f"✅ 压缩完成！")
        print(f"原始内容长度: {len(large_content)}")
        print(f"压缩后长度: {len(compressed_content)}")
    else:
        print("✅ 内容未压缩，直接使用")


# 配置示例
COMPRESSION_CONFIG = {
    "enabled": True,
    "threshold": 80000,
    "prompt": """
请提炼以下文档的关键信息，包括：
1. 核心事实和数据
2. 重要结论和发现
3. 关键技术细节
4. 重要参数和指标

保持原文准确性，压缩冗余描述。
""",
}

if __name__ == "__main__":
    import asyncio

    # 测试
    compressor = SmartCompression(
        enabled=True,
        threshold=1000,  # 测试用小阈值
    )

    test_content = "这是一个测试文档。" * 500

    async def test():
        compressed, was_compressed = await compressor.compress_if_needed(test_content)
        print(f"原始长度: {len(test_content)}")
        print(f"压缩后长度: {len(compressed)}")
        print(f"是否压缩: {was_compressed}")

    asyncio.run(test())

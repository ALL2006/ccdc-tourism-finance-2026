"""
LLM配置模块

配置智谱AI GLM-4模型，提供统一的LLM客户端接口。
支持Function Calling进行工具调用。
"""

import os
from typing import Optional, List, Any
from zhipuai import ZhipuAI
from dotenv import load_dotenv

load_dotenv()


class LLMConfig:
    """LLM配置类"""

    # 模型配置
    MODEL_NAME = "glm-4-flash"  # 或 "glm-4-plus"
    API_KEY = os.getenv("ZHIPUAI_API_KEY")
    TEMPERATURE = 0.7
    MAX_TOKENS = 2000

    @classmethod
    def get_client(cls) -> ZhipuAI:
        """
        获取LLM客户端

        Returns:
            ZhipuAI: 智谱AI客户端实例

        Raises:
            ValueError: 当API密钥未配置时
        """
        if not cls.API_KEY:
            raise ValueError("ZHIPUAI_API_KEY not found in environment")
        return ZhipuAI(api_key=cls.API_KEY)

    @classmethod
    def chat(
        cls,
        messages: List[dict],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        发送聊天请求

        Args:
            messages: 消息列表 [{"role": "user", "content": "..."}]
            temperature: 温度参数（可选）
            max_tokens: 最大token数（可选）

        Returns:
            str: AI回复内容
        """
        client = cls.get_client()
        response = client.chat.completions.create(
            model=cls.MODEL_NAME,
            messages=messages,
            temperature=temperature or cls.TEMPERATURE,
            max_tokens=max_tokens or cls.MAX_TOKENS,
        )
        return response.choices[0].message.content

    @classmethod
    def chat_simple(cls, user_input: str, system_prompt: Optional[str] = None) -> str:
        """
        简化的聊天方法

        Args:
            user_input: 用户输入
            system_prompt: 系统提示词（可选）

        Returns:
            str: AI回复内容
        """
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": user_input})

        return cls.chat(messages)

    @classmethod
    def chat_with_tools(
        cls,
        messages: List[dict],
        tools: Optional[List[dict]] = None,
        temperature: Optional[float] = None,
        tool_choice: Optional[str] = None
    ) -> Any:
        """
        支持Function Calling的聊天方法

        Args:
            messages: 消息列表 [{"role": "user", "content": "..."}]
            tools: 工具定义列表（Function Calling格式）
            temperature: 温度参数（可选）
            tool_choice: 工具选择模式 ("auto", "none", 或具体工具名)

        Returns:
            Any: LLM响应消息对象（包含content和tool_calls）
        """
        client = cls.get_client()

        kwargs = {
            "model": cls.MODEL_NAME,
            "messages": messages,
            "temperature": temperature or cls.TEMPERATURE,
        }

        # 只有在提供了tools时才添加tools参数
        if tools:
            kwargs["tools"] = tools

        # 只有在指定了tool_choice时才添加
        if tool_choice:
            kwargs["tool_choice"] = tool_choice

        response = client.chat.completions.create(**kwargs)
        return response.choices[0].message

    @classmethod
    def format_messages_with_history(
        cls,
        user_input: str,
        history: List[dict],
        system_prompt: Optional[str] = None
    ) -> List[dict]:
        """
        格式化消息（包含历史记录）

        Args:
            user_input: 当前用户输入
            history: 对话历史 [{"role": ..., "content": ...}, ...]
            system_prompt: 系统提示词（可选）

        Returns:
            list: 格式化后的消息列表
        """
        messages = []

        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        # 添加历史消息
        for msg in history:
            messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })

        # 添加当前用户消息
        messages.append({"role": "user", "content": user_input})

        return messages

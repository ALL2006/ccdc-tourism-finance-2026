"""
智能体测试
"""

import pytest
import sys
from pathlib import Path

# 添加backend到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from core.agent.llm_agent import LLMTourismAgent
from core.agent.tools import AgentTools


class TestAgentTools:
    """测试Agent工具集"""

    @pytest.fixture
    def tools(self):
        return AgentTools()

    def test_get_all_companies(self, tools):
        """测试获取所有公司"""
        result = tools.get_all_companies()
        assert "8家" in result
        assert "黄山旅游" in result

    def test_get_company_info(self, tools):
        """测试获取公司信息"""
        result = tools.get_company_info("sh600054")
        assert "黄山旅游" in result
        assert "景点旅游" in result

    def test_get_company_info_not_found(self, tools):
        """测试获取不存在的公司信息"""
        result = tools.get_company_info("sh999999")
        assert "未找到" in result

    def test_analyze_financial(self, tools):
        """测试财务分析"""
        result = tools.analyze_financial("sh600054")
        assert "健康度评分" in result
        assert "ROE" in result

    def test_detect_risk(self, tools):
        """测试风险检测"""
        result = tools.detect_risk("sh600054")
        assert "风险等级" in result

    def test_analyze_tourism(self, tools):
        """测试文旅特色分析"""
        result = tools.analyze_tourism("sh600054")
        assert "文旅" in result or "恢复" in result or "波动" in result

    def test_compare_companies(self, tools):
        """测试公司对比"""
        result = tools.compare_companies("sh600054,sz000888")
        assert "对比" in result or "健康度" in result

    def test_compare_companies_single(self, tools):
        """测试单个公司对比（应该返回错误提示）"""
        result = tools.compare_companies("sh600054")
        assert "至少两个" in result or "请提供" in result

    def test_analyze_full(self, tools):
        """测试全面分析"""
        result = tools.analyze_full("sh600054")
        assert "分析报告" in result or "黄山旅游" in result


class TestLLMTourismAgent:
    """测试LLM智能体"""

    @pytest.fixture
    def agent(self):
        return LLMTourismAgent()

    def test_agent_initialization(self, agent):
        """测试智能体初始化"""
        assert agent.llm_config is not None
        assert agent.memory is not None
        assert agent.analysis_service is not None
        assert agent.repo is not None
        # 包含ESG分析工具，共8个
        assert len(agent._tool_definitions) >= 7
        assert len(agent._tool_executors) >= 7

    def test_tool_executors_mapping(self, agent):
        """测试工具执行器映射"""
        expected_tools = [
            "get_company_info",
            "analyze_financial",
            "detect_risk",
            "analyze_tourism",
            "analyze_full",
            "compare_companies",
            "get_all_companies",
        ]
        for tool in expected_tools:
            assert tool in agent._tool_executors, f"Missing tool: {tool}"

    def test_get_company_info_tool(self, agent):
        """测试获取公司信息工具"""
        result = agent._execute_tool("get_company_info", {"stock_code": "sh600054"})
        assert "黄山旅游" in result
        assert "sh600054" in result

    def test_get_all_companies_tool(self, agent):
        """测试获取所有公司工具"""
        result = agent._execute_tool("get_all_companies", {})
        assert "8" in result or "公司" in result

    def test_execute_invalid_tool(self, agent):
        """测试执行不存在的工具"""
        result = agent._execute_tool("invalid_tool", {})
        assert "不存在" in result or "not found" in result

    def test_chat_method(self, agent):
        """测试chat方法"""
        response = agent.chat("有哪些公司")
        assert isinstance(response, str)
        assert len(response) > 0

    def test_chat_with_memory(self, agent):
        """测试带记忆的对话"""
        result = agent.chat_with_memory("黄山旅游怎么样")
        assert "reply" in result
        assert "session_id" in result
        assert isinstance(result["reply"], str)
        assert len(result["reply"]) > 0

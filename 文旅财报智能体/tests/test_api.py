"""
API集成测试

测试FastAPI端点的功能。
"""

import pytest
from fastapi.testclient import TestClient
import sys
from pathlib import Path

# 添加backend到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from api.main import app

client = TestClient(app)


class TestRootEndpoints:
    """测试根路径和健康检查端点"""

    def test_root(self):
        """测试根路径"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
        assert data["message"] == "文旅企业运营数据智能体 API"

    def test_health_check(self):
        """测试健康检查"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "services" in data


class TestAnalysisEndpoints:
    """测试分析端点"""

    def test_financial_analysis_valid_code(self):
        """测试有效股票代码的财务分析"""
        response = client.post(
            "/api/analysis/financial",
            json={"stock_code": "sh600054"}
        )
        # 可能返回200（成功）或404（无数据）
        assert response.status_code in [200, 404]
        data = response.json()
        if response.status_code == 200:
            assert data["success"] is True
            assert "data" in data

    def test_financial_analysis_invalid_code_format(self):
        """测试无效格式的股票代码"""
        response = client.post(
            "/api/analysis/financial",
            json={"stock_code": "invalid123"}
        )
        assert response.status_code == 422
        # Pydantic验证错误返回detail字段
        data = response.json()
        assert "detail" in data or "error" in data

    def test_financial_analysis_invalid_code_value(self):
        """测试有效格式但不在支持列表的股票代码"""
        response = client.post(
            "/api/analysis/financial",
            json={"stock_code": "sh999999"}
        )
        assert response.status_code == 422
        # Pydantic验证错误返回detail字段
        data = response.json()
        assert "detail" in data or "error" in data

    def test_risk_analysis(self):
        """测试风险评估"""
        response = client.post(
            "/api/analysis/risk",
            json={"stock_code": "sh600054"}
        )
        assert response.status_code in [200, 404]

    def test_tourism_analysis(self):
        """测试文旅特色分析"""
        response = client.post(
            "/api/analysis/tourism",
            json={"stock_code": "sh600054"}
        )
        assert response.status_code in [200, 404]

    def test_full_analysis(self):
        """测试全面分析"""
        response = client.post(
            "/api/analysis/full",
            json={"stock_code": "sh600054"}
        )
        assert response.status_code in [200, 404]
        data = response.json()
        if response.status_code == 200:
            assert "company" in data
            assert "financial" in data
            assert "risk" in data
            assert "tourism" in data
            assert "summary" in data

    def test_compare_companies(self):
        """测试多公司对比"""
        response = client.post(
            "/api/analysis/compare",
            json={"stock_codes": ["sh600054", "sz000888", "sh600138"]}
        )
        assert response.status_code in [200, 404]

    def test_compare_companies_too_few(self):
        """测试对比公司数量不足"""
        response = client.post(
            "/api/analysis/compare",
            json={"stock_codes": ["sh600054"]}
        )
        assert response.status_code == 422


class TestChatEndpoints:
    """测试聊天端点"""

    def test_chat_simple_query(self):
        """测试简单查询"""
        response = client.post(
            "/api/chat",
            json={"message": "黄山旅游怎么样"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "reply" in data
        assert data["success"] is True

    def test_chat_with_session(self):
        """测试带会话ID的对话"""
        response = client.post(
            "/api/chat",
            json={
                "message": "中青旅的营收如何",
                "session_id": "test-session-123"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "reply" in data

    def test_chat_empty_message(self):
        """测试空消息"""
        response = client.post(
            "/api/chat",
            json={"message": ""}
        )
        assert response.status_code == 422

    def test_chat_list_companies(self):
        """测试查询公司列表"""
        response = client.post(
            "/api/chat",
            json={"message": "支持哪些公司"}
        )
        assert response.status_code == 200


class TestReportEndpoints:
    """测试报告端点"""

    def test_generate_report(self):
        """测试生成报告"""
        response = client.post(
            "/api/report/generate",
            json={"stock_code": "sh600054"}
        )
        assert response.status_code in [200, 404]
        data = response.json()
        if response.status_code == 200:
            assert "report" in data
            assert "company_name" in data

    def test_generate_report_invalid_code(self):
        """测试无效代码生成报告"""
        response = client.post(
            "/api/report/generate",
            json={"stock_code": "sh999999"}
        )
        assert response.status_code == 422


class TestDocs:
    """测试API文档"""

    def test_swagger_docs(self):
        """测试Swagger文档可访问"""
        response = client.get("/docs")
        assert response.status_code == 200

    def test_redoc_docs(self):
        """测试ReDoc文档可访问"""
        response = client.get("/redoc")
        assert response.status_code == 200

    def test_openapi_schema(self):
        """测试OpenAPI schema"""
        response = client.get("/openapi.json")
        assert response.status_code == 200
        schema = response.json()
        assert "openapi" in schema
        assert "info" in schema
        assert schema["info"]["title"] == "文旅企业运营数据智能体 API"

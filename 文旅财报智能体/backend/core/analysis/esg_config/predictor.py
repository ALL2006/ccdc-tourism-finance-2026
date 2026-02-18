"""
ESG趋势预测模块

基于历史ESG数据预测未来趋势：
- 线性回归预测
- 移动平均预测
- 趋势置信区间

使用方法：
    predictor = ESGPredictor()
    prediction = predictor.predict_trend("sh600054", years_ahead=2)
"""

import sqlite3
import numpy as np
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))


class ESGPredictor:
    """
    ESG趋势预测器

    基于历史数据预测未来ESG趋势。
    """

    def __init__(self, db_path: str = "data/database/tourism_finance.db"):
        """
        初始化预测器

        Args:
            db_path: 数据库文件路径
        """
        self.db_path = db_path

    def predict_trend(self, stock_code: str, years_ahead: int = 1) -> Dict[str, Any]:
        """
        预测ESG趋势

        Args:
            stock_code: 股票代码
            years_ahead: 预测年数

        Returns:
            Dict: 预测结果
        """
        current_year = datetime.now().year

        # 获取历史数据
        historical = self._get_historical_scores(stock_code, years=5)
        if len(historical) < 2:
            return {
                "success": False,
                "error": "历史数据不足，无法预测",
                "stock_code": stock_code,
                "years_ahead": years_ahead
            }

        # 准备训练数据
        X = np.array(range(len(historical))).reshape(-1, 1)
        y = np.array(historical)

        # 训练线性回归模型
        from sklearn.linear_model import LinearRegression

        model = LinearRegression()
        model.fit(X, y)

        # 预测未来值
        future_X = np.array([[len(historical) + i] for i in range(1, years_ahead + 1)])
        predictions = model.predict(future_X)

        # 计算趋势方向和变化率
        last_score = historical[-1]
        predicted_score = predictions[-1]
        change = predicted_score - last_score
        change_rate = (change / last_score) * 100 if last_score > 0 else 0

        # 计算置信区间
        # 使用预测的残差估计置信区间
        residuals = y - model.predict(X)
        mse = np.mean(residuals ** 2) if len(residuals) > 1 else 0
        confidence = 1.96 * np.sqrt(mse) if mse > 0 else 5  # 95%置信区间

        return {
            "success": True,
            "stock_code": stock_code,
            "historical_years": [current_year - i for i in range(len(historical))],
            "historical_scores": historical,
            "predicted_years": [current_year + i + 1 for i in range(len(predictions))],
            "predicted_scores": predictions.tolist(),
            "trend": "improving" if change > 0 else "declining" if change < 0 else "stable",
            "change": round(change, 1),
            "change_rate": round(change_rate, 1),
            "confidence": round(confidence, 1)
        }

    def predict_moving_average(self, stock_code: str, years_ahead: int = 1) -> Dict[str, Any]:
        """
        使用移动平均预测趋势

        Args:
            stock_code: 股票代码
            years_ahead: 预测年数

        Returns:
            Dict: 预测结果
        """
        historical = self._get_historical_scores(stock_code, years=5)
        if len(historical) < 2:
            return {"success": False, "error": "历史数据不足"}

        # 计算移动平均
        window = min(3, len(historical))
        moving_avg = []
        for i in range(len(historical) - window + 1):
            avg = np.mean(historical[i:i + window])
            moving_avg.append(avg)

        # 预测下一年
        last_avg = moving_avg[-1]
        historical.append(last_avg)
        predictions = [last_avg]  # 简单预测：下一年等于最后一年

        return {
            "success": True,
            "method": "moving_average",
            "historical_scores": historical,
            "predicted_score": round(last_avg, 1)
        }

    def _get_historical_scores(self, stock_code: str, years: int) -> List[float]:
        """
        获取历史ESG分数

        Args:
            stock_code: 股票代码
            years: 获取年数

        Returns:
            List[float]: 历史分数列表（从旧到新）
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            current_year = datetime.now().year
            start_year = current_year - years + 1

            cursor.execute("""
                SELECT year,
                       (e_score * 0.35 + s_score * 0.35 + g_score * 0.30) as esg_total
                FROM esg_data
                WHERE stock_code = ?
                  AND year >= ?
                  AND year <= ?
                  AND e_score IS NOT NULL
                  AND s_score IS NOT NULL
                  AND g_score IS NOT NULL
                ORDER BY year ASC
            """, (stock_code, start_year, current_year))

            rows = cursor.fetchall()
            conn.close()

            scores = [float(row[1]) for row in rows]
            return scores

        except Exception as e:
            print(f"Error getting historical scores: {e}")
            return []

    def calculate_trend_statistics(self, historical: List[float]) -> Dict[str, Any]:
        """
        计算趋势统计信息

        Args:
            historical: 历史分数列表

        Returns:
            Dict: 趋势统计
        """
        if len(historical) < 2:
            return {}

        # 计算变化趋势
        changes = []
        for i in range(1, len(historical)):
            changes.append(historical[i] - historical[i-1])

        return {
            "count": len(historical),
            "mean": round(np.mean(historical), 2),
            "std": round(np.std(historical), 2) if len(historical) > 1 else 0,
            "min": round(min(historical), 2),
            "max": round(max(historical), 2),
            "trend": "improving" if changes[-1] > 0 else "declining",
            "avg_change": round(np.mean(changes), 2),
            "cumulative_change": round(historical[-1] - historical[0], 2)
        }

    def get_improvement_suggestions(self, prediction: Dict[str, Any]) -> List[str]:
        """
        获取改进建议

        Args:
            prediction: 预测结果

        Returns:
            List[str]: 建议列表
        """
        suggestions = []

        if prediction.get("trend") == "declining":
            suggestions.append("ESG表现呈下降趋势，建议深入分析原因并采取改进措施")

        if prediction.get("trend") == "improving":
            suggestions.append("ESG表现呈上升趋势，继续保持当前策略")

        if prediction.get("confidence", 15) > 10:
            suggestions.append(f"预测置信区间为±{prediction.get('confidence')}分，存在一定不确定性")

        if prediction.get("change_rate", 0) > 20:
            suggestions.append("预测变化幅度较大，建议关注关键指标变化")

        return suggestions


def main():
    """主函数"""
    import sys

    db_path = "data/database/tourism_finance.db"

    predictor = ESGPredictor(db_path)

    # 检查命令行参数
    if len(sys.argv) > 1:
        stock_code = sys.argv[1]
        try:
            years_ahead = int(sys.argv[2]) if len(sys.argv) > 2 else 1

            prediction = predictor.predict_trend(stock_code, years_ahead)

            if prediction.get("success"):
                print(f"\n趋势预测成功！")
                print(f"股票代码：{prediction.get('stock_code')}")
                print(f"历史年份：{prediction.get('historical_years')}")
                print(f"历史分数：{prediction.get('historical_scores')}")
                print(f"预测年份：{prediction.get('predicted_years')}")
                print(f"预测分数：{prediction.get('predicted_scores')}")
                print(f"趋势方向：{prediction.get('trend')}")
                print(f"变化率：{prediction.get('change_rate')}%")
                print(f"置信区间：±{prediction.get('confidence')}分")

                # 统计信息
                stats = predictor.calculate_trend_statistics(prediction.get("historical_scores"))
                print(f"\n统计信息：")
                print(f"- 平均分：{stats.get('mean')}")
                print(f"- 标准差：{stats.get('std')}")
                print(f"- 最高：{stats.get('max')}")
                print(f"- 最低：{stats.get('min')}")

                # 改进建议
                suggestions = predictor.get_improvement_suggestions(prediction)
                if suggestions:
                    print(f"\n改进建议：")
                    for suggestion in suggestions:
                        print(f"- {suggestion}")
            else:
                print(f"\n趋势预测失败：{prediction.get('error', 'Unknown error')}")
        except ValueError as e:
            print(f"年数格式错误：{sys.argv[2]}")
    else:
        # 默认行为：测试黄山旅游趋势预测
        prediction = predictor.predict_trend("sh600054", 2)
        if prediction.get("success"):
            print(f"\n趋势预测完成：")
        else:
            print(f"趋势预测失败：{prediction.get('error')}")


if __name__ == "__main__":
    main()

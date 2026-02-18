"""
ESG分析配置包

提供ESG评分标准的配置管理功能。
"""

import yaml
from pathlib import Path
from typing import Dict, Any


class ScoringConfigLoader:
    """
    ESG评分配置加载器

    从YAML配置文件加载评分标准。
    """

    def __init__(self, config_path: str = None):
        """
        初始化配置加载器

        Args:
            config_path: 配置文件路径
        """
        if config_path is None:
            config_path = str(Path(__file__).parent / "scoring_config.yaml")

        self.config_path = config_path
        self._config = None

    def load_config(self) -> Dict[str, Any]:
        """
        加载配置文件

        Returns:
            Dict: 配置字典
        """
        if self._config is None:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                self._config = yaml.safe_load(f)

        return self._config

    def get_scoring_model(self, model_name: str = "tourism_standard") -> Dict[str, Any]:
        """
        获取指定评分模型

        Args:
            model_name: 模型名称

        Returns:
            Dict: 模型配置
        """
        config = self.load_config()
        return config.get("scoring_models", {}).get(model_name, {})

    def get_weights(self, model_name: str = "tourism_standard") -> Dict[str, float]:
        """
        获取评分权重

        Args:
            model_name: 模型名称

        Returns:
            Dict: 权重字典
        """
        model = self.get_scoring_model(model_name)
        return model.get("weights", {})

    def get_rating_thresholds(self, model_name: str = "tourism_standard") -> Dict[str, int]:
        """
        获取评级阈值

        Args:
            model_name: 模型名称

        Returns:
            Dict: 阈值字典
        """
        model = self.get_scoring_model(model_name)
        return model.get("rating_thresholds", {})


# 全局配置加载器实例
_config_loader = None


def get_config_loader() -> ScoringConfigLoader:
    """获取配置加载器实例"""
    global _config_loader
    if _config_loader is None:
        _config_loader = ScoringConfigLoader()
    return _config_loader

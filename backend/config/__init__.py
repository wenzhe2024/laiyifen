"""
配置文件加载器
"""
import yaml
import os
from pathlib import Path

class Config:
    _instance = None
    _config = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._config is None:
            self.load_config()
    
    def load_config(self):
        """加载配置文件"""
        config_path = Path(__file__).parent / "config.yaml"
        with open(config_path, 'r', encoding='utf-8') as f:
            self._config = yaml.safe_load(f)
    
    def get(self, key, default=None):
        """获取配置项"""
        keys = key.split('.')
        value = self._config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
        return value if value is not None else default
    
    def get_ai_config(self, service_name):
        """获取AI服务配置"""
        return self.get(f'ai_services.{service_name}', {})
    
    def get_all(self):
        """获取所有配置"""
        return self._config

# 全局配置实例
config = Config()

# 便捷函数
def get_config():
    """获取配置实例"""
    return config.get_all()


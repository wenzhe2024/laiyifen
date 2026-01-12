"""
AI服务管理器
"""
from typing import Dict
from config import config
from .gpt_service import GPTService
from .doubao_service import DoubaoService
from .nano_banana_service import NanoBananaService

class AIServiceManager:
    """AI服务管理器"""
    
    def __init__(self):
        self._services: Dict = {}
        self._init_services()
    
    def _init_services(self):
        """初始化所有AI服务"""
        # 初始化GPT服务
        gpt_config = config.get_ai_config('gpt')
        if gpt_config and gpt_config.get('api_key'):
            self._services['gpt'] = GPTService(gpt_config)
        
        # 初始化豆包服务
        doubao_config = config.get_ai_config('doubao')
        if doubao_config and doubao_config.get('api_key'):
            self._services['doubao'] = DoubaoService(doubao_config)
        
        # 初始化Nano Banana服务
        nano_config = config.get_ai_config('nano_banana')
        if nano_config and nano_config.get('api_key'):
            self._services['nano_banana'] = NanoBananaService(nano_config)
    
    def get_service(self, service_name: str):
        """获取指定的AI服务"""
        service = self._services.get(service_name)
        if not service:
            # 如果指定服务不可用，返回第一个可用的服务
            if self._services:
                return list(self._services.values())[0]
            raise Exception("No AI service available")
        return service
    
    def get_available_services(self) -> list:
        """获取所有可用的服务名称"""
        return list(self._services.keys())

# 全局AI服务管理器实例
ai_manager = AIServiceManager()


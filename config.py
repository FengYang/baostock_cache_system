"""
BaoStock数据缓存系统 - 配置管理模块
包含配置文件读取和管理功能
"""

import yaml
from pathlib import Path


class ConfigManager:
    """
    配置管理类
    """
    
    def __init__(self, config_path=None):
        """
        初始化配置管理器
        """
        if config_path is None:
            config_path = Path(__file__).parent / 'config.yaml'
        else:
            config_path = Path(config_path)
        
        self.config_path = config_path
        self.config = self._load_config()
    
    def _load_config(self):
        """
        加载配置文件
        """
        default_config = {
            'data_root': 'e:/code/baostock_data',
            'cache_size': 1000,
            'max_workers': 4,
            'enable_compression': True,
            'api_timeout': 30,
            'retry_times': 3,
            'cache_expiry': {
                'daily': 1,
                'weekly': 7,
                'monthly': 30,
                'minutely': 0.04,
                'basic': 30
            },
            'logging': {
                'level': 'INFO',
                'file': 'logs/baostock_cache.log'
            }
        }
        
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    user_config = yaml.safe_load(f)
                
                if user_config and 'baostock_cache' in user_config:
                    # 合并配置
                    self._merge_config(default_config, user_config['baostock_cache'])
            except Exception as e:
                print(f"加载配置文件失败: {e}")
        
        return default_config
    
    def _merge_config(self, default, user):
        """
        合并配置
        """
        for key, value in user.items():
            if key in default and isinstance(default[key], dict) and isinstance(value, dict):
                self._merge_config(default[key], value)
            else:
                default[key] = value
    
    def get(self, key, default=None):
        """
        获取配置值
        """
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key, value):
        """
        设置配置值
        """
        keys = key.split('.')
        config = self.config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
    
    def save(self):
        """
        保存配置到文件
        """
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                yaml.dump({'baostock_cache': self.config}, f, default_flow_style=False, allow_unicode=True)
            return True
        except Exception as e:
            print(f"保存配置文件失败: {e}")
            return False


# 全局配置实例
config_manager = ConfigManager()

def get_config(key, default=None):
    """
    获取配置
    """
    return config_manager.get(key, default)

def set_config(key, value):
    """
    设置配置
    """
    config_manager.set(key, value)

def save_config():
    """
    保存配置
    """
    config_manager.save()
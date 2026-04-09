"""
配置管理模块
支持 YAML 配置文件和环境变量
"""
import os
import yaml

# 默认配置
DEFAULT_CONFIG = {
    'routeros': {
        'host': '192.168.88.1',
        'port': 80,
        'use_https': False,
        'username': 'admin',
        'password': '',
        'interface': 'pppoe-out1'
    },
    'database': {
        'path': 'network_data.db',
        'retention_hours': 1
    },
    'web': {
        'host': '0.0.0.0',
        'port': 5000
    },
    'collector': {
        'interval': 1,
        'retry_interval': 5
    }
}


def load_config(config_file='config.yaml'):
    """
    加载配置，优先级：环境变量 > 配置文件 > 默认配置
    """
    config = DEFAULT_CONFIG.copy()
    
    # 1. 从 YAML 文件加载
    if os.path.exists(config_file):
        with open(config_file, 'r', encoding='utf-8') as f:
            file_config = yaml.safe_load(f)
            if file_config:
                _deep_update(config, file_config)
    
    # 2. 从环境变量加载 (优先级最高)
    _load_from_env(config)
    
    return config


def _deep_update(base, update):
    """深度更新字典"""
    for key, value in update.items():
        if key in base and isinstance(base[key], dict) and isinstance(value, dict):
            _deep_update(base[key], value)
        else:
            base[key] = value


def _load_from_env(config):
    """从环境变量加载配置（Docker/容器部署时使用）"""
    # 支持的环境变量映射
    env_mappings = {
        'ROUTEROS_HOST': ('routeros', 'host'),
        'ROUTEROS_PORT': ('routeros', 'port', int),
        'ROUTEROS_USE_HTTPS': ('routeros', 'use_https', lambda x: x.lower() == 'true'),
        'ROUTEROS_USERNAME': ('routeros', 'username'),
        'ROUTEROS_PASSWORD': ('routeros', 'password'),
        'ROUTEROS_INTERFACE': ('routeros', 'interface'),
        'DB_PATH': ('database', 'path'),
        'DB_RETENTION_HOURS': ('database', 'retention_hours', int),
        'WEB_HOST': ('web', 'host'),
        'WEB_PORT': ('web', 'port', int),
        'COLLECTOR_INTERVAL': ('collector', 'interval', int),
        'COLLECTOR_RETRY_INTERVAL': ('collector', 'retry_interval', int),
    }
    
    for env_var, mapping in env_mappings.items():
        value = os.getenv(env_var)
        if value is not None:
            section, key = mapping[0], mapping[1]
            # 如果有转换函数，进行转换
            if len(mapping) > 2:
                value = mapping[2](value)
            config[section][key] = value


# 全局配置实例
CONFIG = load_config()

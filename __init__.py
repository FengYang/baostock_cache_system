"""
BaoStock数据缓存系统
本地多级缓存机制，提高数据获取效率
"""

from .core import BaoStockDataCache
from .stock_data import BaoStockCacheSystem
from .market_data import BaoStockMarketCache
from .financial_data import BaoStockFinancialCache
from .utils import (
    format_date,
    get_date_range,
    validate_stock_code,
    convert_to_numeric,
    calculate_returns,
    calculate_indicators,
    filter_trading_days,
    resample_data,
    split_data,
    get_symbol_from_code,
    get_exchange_from_code
)
from .config import get_config, set_config, save_config

__version__ = "1.0.0"
__author__ = "Yang Feng"
__email__ = "yangfeng0537@163.com"

# 便捷函数
def patch_baostock(data_root=None):
    """
    自动替换BaoStock函数
    """
    import baostock as bs
    from types import MethodType
    
    # 创建缓存系统实例
    cache_system = BaoStockCacheSystem(data_root=data_root)
    
    # 替换BaoStock函数
    bs.query_history_k_data_plus = MethodType(
        cache_system.query_history_k_data_plus, cache_system
    )
    bs.query_stock_basic = MethodType(
        cache_system.query_stock_basic, cache_system
    )
    bs.query_trade_dates = MethodType(
        cache_system.query_trade_dates, cache_system
    )
    bs.query_hs300_stocks = MethodType(
        cache_system.query_hs300_stocks, cache_system
    )
    bs.query_zz500_stocks = MethodType(
        cache_system.query_zz500_stocks, cache_system
    )
    bs.query_sz50_stocks = MethodType(
        cache_system.query_sz50_stocks, cache_system
    )
    bs.query_all_stocks = MethodType(
        cache_system.query_all_stocks, cache_system
    )
    bs.query_profit_data = MethodType(
        cache_system.query_profit_data, cache_system
    )
    bs.query_operation_data = MethodType(
        cache_system.query_operation_data, cache_system
    )
    bs.query_growth_data = MethodType(
        cache_system.query_growth_data, cache_system
    )
    bs.query_balance_data = MethodType(
        cache_system.query_balance_data, cache_system
    )
    bs.query_cash_flow_data = MethodType(
        cache_system.query_cash_flow_data, cache_system
    )
    bs.query_dividend_data = MethodType(
        cache_system.query_dividend_data, cache_system
    )
    bs.query_dupont_data = MethodType(
        cache_system.query_dupont_data, cache_system
    )
    bs.query_adjust_factor = MethodType(
        cache_system.query_adjust_factor, cache_system
    )
    
    return cache_system

# 导出主要类和函数
__all__ = [
    "BaoStockDataCache",
    "BaoStockCacheSystem",
    "BaoStockMarketCache",
    "BaoStockFinancialCache",
    "patch_baostock",
    "format_date",
    "get_date_range",
    "validate_stock_code",
    "convert_to_numeric",
    "calculate_returns",
    "calculate_indicators",
    "filter_trading_days",
    "resample_data",
    "split_data",
    "get_symbol_from_code",
    "get_exchange_from_code",
    "get_config",
    "set_config",
    "save_config"
]
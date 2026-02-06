"""
BaoStock数据缓存系统 - 股票数据模块
包含股票相关的数据获取和处理方法
"""

import time
import logging
from datetime import datetime, timedelta
import pandas as pd
import baostock as bs

from .core import BaoStockDataCache
from .market_data import MarketDataMixin

logger = logging.getLogger(__name__)


class StockDataMixin:
    """
    股票数据获取和处理混入类
    """
    
    def query_history_k_data_plus(self, code, fields, start_date, end_date, 
                                 frequency="d", adjustflag="3", use_cache=True):
        """
        获取历史K线数据（带缓存）
        与BaoStock API完全兼容
        """
        # 生成缓存键
        cache_key = self._get_cache_key(
            self._get_data_type(frequency),
            code,
            start_date,
            end_date,
            frequency=frequency,
            adjustflag=adjustflag
        )
        
        # 检查缓存
        if use_cache:
            cached_data = self._get_from_cache(cache_key)
            if cached_data is not None:
                logger.info(f"从缓存获取K线数据: {code}, {frequency}")
                # 转换为BaoStock结果格式
                return self._convert_to_baostock_result(cached_data)
        
        # 从BaoStock获取数据
        logger.info(f"从BaoStock获取K线数据: {code}, {frequency}")
        
        try:
            # 调用BaoStock API
            start_time = time.time()
            rs = bs.query_history_k_data_plus(
                code,
                fields,
                start_date=start_date,
                end_date=end_date,
                frequency=frequency,
                adjustflag=adjustflag
            )
            
            # 记录API调用
            with self.performance_metrics_lock:
                self.performance_metrics['api_calls'] += 1
            
            # 处理结果
            data_list = []
            while (rs.error_code == '0') & rs.next():
                data_list.append(rs.get_row_data())
            
            if data_list:
                df = pd.DataFrame(data_list, columns=rs.fields)
                
                # 写入缓存
                if use_cache:
                    self._set_to_memory_cache(cache_key, df)
                    self._set_to_database(cache_key, df)
                    self._set_to_file(cache_key, df)
                
                # 转换为BaoStock结果格式
                return self._convert_to_baostock_result(df)
            
        except Exception as e:
            logger.error(f"从BaoStock获取数据失败: {e}")
        
        # 返回空结果
        return self._create_empty_result()
    
    def query_stock_basic(self, code=None, code_name=None, use_cache=True):
        """
        获取股票基本信息（带缓存）
        """
        # 生成缓存键
        cache_key = self._get_cache_key(
            'basic',
            code or 'all',
            '',
            '',
            code_name=code_name
        )
        
        # 检查缓存
        if use_cache:
            cached_data = self._get_from_cache(cache_key)
            if cached_data is not None:
                logger.info(f"从缓存获取基本信息: {code or 'all'}")
                return self._convert_to_baostock_result(cached_data)
        
        # 从BaoStock获取数据
        logger.info(f"从BaoStock获取基本信息: {code or 'all'}")
        
        try:
            # 调用BaoStock API
            start_time = time.time()
            rs = bs.query_stock_basic(code=code, code_name=code_name)
            
            # 记录API调用
            with self.performance_metrics_lock:
                self.performance_metrics['api_calls'] += 1
            
            # 处理结果
            data_list = []
            while (rs.error_code == '0') & rs.next():
                data_list.append(rs.get_row_data())
            
            if data_list:
                df = pd.DataFrame(data_list, columns=rs.fields)
                
                # 写入缓存
                if use_cache:
                    self._set_to_memory_cache(cache_key, df)
                    self._set_to_database(cache_key, df)
                    self._set_to_file(cache_key, df)
                
                # 转换为BaoStock结果格式
                return self._convert_to_baostock_result(df)
            
        except Exception as e:
            logger.error(f"从BaoStock获取基本信息失败: {e}")
        
        # 返回空结果
        return self._create_empty_result()
    
    def _get_data_type(self, frequency):
        """
        根据频率获取数据类型
        """
        if frequency == 'd':
            return 'daily'
        elif frequency == 'w':
            return 'weekly'
        elif frequency == 'm':
            return 'monthly'
        elif frequency in ['5', '15', '30', '60']:
            return 'minutely'
        return 'daily'
    
    def _convert_to_baostock_result(self, df):
        """
        将DataFrame转换为BaoStock结果格式
        """
        # 创建模拟的BaoStock结果对象
        class MockBaoStockResult:
            def __init__(self, df):
                self.error_code = '0'
                self.error_msg = 'success'
                self.fields = df.columns.tolist()
                self.data = df.values.tolist()
                self.index = 0
            
            def next(self):
                if self.index < len(self.data):
                    self.index += 1
                    return True
                return False
            
            def get_row_data(self):
                if self.index > 0 and self.index <= len(self.data):
                    return self.data[self.index - 1]
                return []
        
        return MockBaoStockResult(df)
    
    def _create_empty_result(self):
        """
        创建空的BaoStock结果
        """
        class EmptyBaoStockResult:
            def __init__(self):
                self.error_code = '0'
                self.error_msg = 'success'
                self.fields = []
                self.data = []
                self.index = 0
            
            def next(self):
                return False
            
            def get_row_data(self):
                return []
        
        return EmptyBaoStockResult()


# 合并核心类和混入类
class BaoStockCacheSystem(BaoStockDataCache, StockDataMixin, MarketDataMixin):
    """
BaoStock数据缓存系统主类
    """
    pass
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
from .financial_data import FinancialDataMixin

logger = logging.getLogger(__name__)


class StockDataMixin:
    """
    股票数据获取和处理混入类
    """
    
    def query_history_k_data_plus(self, code, fields, start_date, end_date, 
                                 frequency="d", adjustflag="3", use_cache=True):
        """
        获取历史K线数据（带智能缓存和增量更新）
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
        
        # 1. 检查内存缓存
        result_data = pd.DataFrame()
        if use_cache:
            cached_data = self._get_from_cache(cache_key)
            if cached_data is not None:
                # 检查缓存数据是否完全覆盖请求范围
                fully_covered, missing_dates = self._check_data_coverage(
                    cached_data, start_date, end_date, date_column='date'
                )
                
                if fully_covered:
                    logger.info(f"从缓存获取K线数据（完全覆盖）: {code}, {frequency}")
                    # 转换为BaoStock结果格式
                    return self._convert_to_baostock_result(cached_data)
                elif not missing_dates:
                    # 缓存数据为空或无法检查覆盖范围
                    logger.info(f"从缓存获取K线数据（部分）: {code}, {frequency}")
                    result_data = cached_data
                else:
                    # 缓存部分命中，继续获取缺失数据
                    logger.info(f"缓存部分命中 {code}: {len(cached_data)} 条数据，缺失 {len(missing_dates)} 个交易日")
                    result_data = cached_data
        
        # 2. 检查数据库缓存
        if not result_data.empty:
            db_data = self._get_from_database(cache_key)
            if db_data is not None:
                # 合并数据库缓存数据
                result_data = self._merge_dataframes(result_data, db_data, date_column='date')
        
        # 3. 检查数据覆盖范围
        if not result_data.empty:
            fully_covered, missing_dates = self._check_data_coverage(
                result_data, start_date, end_date, date_column='date'
            )
            
            if fully_covered:
                logger.info(f"缓存数据完全覆盖请求范围，跳过API调用")
                # 更新缓存
                if use_cache:
                    self._set_to_memory_cache(cache_key, result_data)
                # 转换为BaoStock结果格式
                return self._convert_to_baostock_result(result_data)
            
            if missing_dates:
                # 只获取缺失的日期范围
                missing_start = missing_dates[0]
                missing_end = missing_dates[-1]
                logger.info(f"增量获取缺失日期范围: {missing_start} - {missing_end}")
                
                # 从BaoStock获取缺失数据
                try:
                    start_time = time.time()
                    rs = bs.query_history_k_data_plus(
                        code,
                        fields,
                        start_date=missing_start,
                        end_date=missing_end,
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
                        new_df = pd.DataFrame(data_list, columns=rs.fields)
                        
                        # 合并数据
                        result_data = self._merge_dataframes(result_data, new_df, date_column='date')
                        
                        # 写入缓存
                        if use_cache:
                            self._set_to_memory_cache(cache_key, result_data)
                            self._set_to_database(cache_key, result_data)
                            self._set_to_file(cache_key, result_data)
                        
                        logger.info(f"增量更新成功，合并后共 {len(result_data)} 条数据")
                        
                        # 转换为BaoStock结果格式
                        return self._convert_to_baostock_result(result_data)
                    
                except Exception as e:
                    logger.error(f"增量获取数据失败: {e}")
                    # 如果增量获取失败，尝试获取完整范围
                    logger.info(f"增量获取失败，尝试获取完整日期范围: {start_date} - {end_date}")
        
        # 4. 从BaoStock获取完整数据（缓存为空或增量获取失败时）
        logger.info(f"从BaoStock获取K线数据（完整范围）: {code}, {frequency}")
        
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
                
                # 如果有缓存数据，合并
                if not result_data.empty:
                    df = self._merge_dataframes(result_data, df, date_column='date')
                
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
class BaoStockCacheSystem(BaoStockDataCache, StockDataMixin, MarketDataMixin, FinancialDataMixin):
    """
BaoStock数据缓存系统主类
    """
    pass
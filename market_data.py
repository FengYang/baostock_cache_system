"""
BaoStock数据缓存系统 - 市场数据模块
包含市场相关的数据获取和处理方法
"""

import logging
import baostock as bs

from .core import BaoStockDataCache

logger = logging.getLogger(__name__)


class MarketDataMixin:
    """
    市场数据获取和处理混入类
    """
    
    def query_index_k_data_plus(self, code, fields, start_date, end_date, 
                               frequency="d", adjustflag="3", use_cache=True):
        """
        获取指数K线数据（带缓存）
        """
        # 指数数据使用与股票相同的缓存机制
        return self.query_history_k_data_plus(
            code,
            fields,
            start_date,
            end_date,
            frequency=frequency,
            adjustflag=adjustflag,
            use_cache=use_cache
        )
    
    def query_industry_k_data_plus(self, code, fields, start_date, end_date, 
                                  frequency="d", adjustflag="3", use_cache=True):
        """
        获取行业K线数据（带缓存）
        """
        # 行业数据使用与股票相同的缓存机制
        return self.query_history_k_data_plus(
            code,
            fields,
            start_date,
            end_date,
            frequency=frequency,
            adjustflag=adjustflag,
            use_cache=use_cache
        )
    
    def query_trade_dates(self, start_date, end_date, use_cache=True):
        """
        获取交易日历（带缓存）
        """
        # 生成缓存键
        cache_key = self._get_cache_key(
            'trade_dates',
            'SSE',
            start_date,
            end_date
        )
        
        # 检查缓存
        if use_cache:
            cached_data = self._get_from_cache(cache_key)
            if cached_data is not None:
                logger.info(f"从缓存获取交易日历")
                return self._convert_to_baostock_result(cached_data)
        
        # 从BaoStock获取数据
        logger.info(f"从BaoStock获取交易日历")
        
        try:
            # 调用BaoStock API
            rs = bs.query_trade_dates(
                start_date=start_date,
                end_date=end_date
            )
            
            # 记录API调用
            with self.performance_metrics_lock:
                self.performance_metrics['api_calls'] += 1
            
            # 处理结果
            data_list = []
            while (rs.error_code == '0') & rs.next():
                data_list.append(rs.get_row_data())
            
            if data_list:
                import pandas as pd
                df = pd.DataFrame(data_list, columns=rs.fields)
                
                # 写入缓存
                if use_cache:
                    self._set_to_memory_cache(cache_key, df)
                    self._set_to_file(cache_key, df)
                
                # 转换为BaoStock结果格式
                return self._convert_to_baostock_result(df)

        except Exception as e:
            logger.error(f"从BaoStock获取交易日历失败: {e}")

        # 返回空结果
        return self._create_empty_result()

    def query_hs300_stocks(self, use_cache=True):
        """
        获取沪深300成分股
        与BaoStock API完全兼容
        """
        return self._query_index_stocks('hs300', use_cache=use_cache)

    def query_zz500_stocks(self, use_cache=True):
        """
        获取中证500成分股
        与BaoStock API完全兼容
        """
        return self._query_index_stocks('zz500', use_cache=use_cache)

    def query_sz50_stocks(self, use_cache=True):
        """
        获取上证50成分股
        与BaoStock API完全兼容
        """
        return self._query_index_stocks('sz50', use_cache=use_cache)

    def query_all_stocks(self, use_cache=True):
        """
        获取所有A股列表
        与BaoStock API完全兼容
        """
        return self._query_index_stocks('all', use_cache=use_cache)

    def _query_index_stocks(self, index_code, use_cache=True):
        """
        获取指数成分股的内部方法

        Args:
            index_code: 指数代码 (hs300, zz500, zz1000, sh50)
            use_cache: 是否使用缓存
        """
        cache_key = f"index_stocks_{index_code}"

        # 检查缓存
        if use_cache:
            cached_data = self._get_from_cache(cache_key)
            if cached_data is not None:
                logger.info(f"从缓存获取{index_code}成分股")
                return self._convert_to_baostock_result(cached_data)

        # 从BaoStock获取数据
        logger.info(f"从BaoStock获取{index_code}成分股")

        try:
            api_name = f"query_{index_code}_stocks"
            rs = getattr(bs, api_name)()

            # 记录API调用
            with self.performance_metrics_lock:
                self.performance_metrics['api_calls'] += 1

            # 处理结果
            data_list = []
            while (rs.error_code == '0') & rs.next():
                data_list.append(rs.get_row_data())

            if data_list:
                import pandas as pd
                df = pd.DataFrame(data_list, columns=rs.fields)

                # 写入缓存
                if use_cache:
                    self._set_to_memory_cache(cache_key, df)

                # 转换为BaoStock结果格式
                return self._convert_to_baostock_result(df)

        except Exception as e:
            logger.error(f"从BaoStock获取{index_code}成分股失败: {e}")

        # 返回空结果
        return self._create_empty_result()


# 合并核心类和混入类
class BaoStockMarketCache(BaoStockDataCache, MarketDataMixin):
    """
BaoStock市场数据缓存系统
    """
    pass
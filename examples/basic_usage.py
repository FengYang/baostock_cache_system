"""
基本使用示例
"""

from baostock_cache_system import BaoStockCacheSystem
import pandas as pd

# 初始化缓存系统
bs = BaoStockCacheSystem(
    data_root="e:/code/baostock_data",
    cache_size=1000,
    max_workers=4
)

# 登录BaoStock（可选，缓存系统会自动处理）
lg = bs.login()
print(lg.error_code, lg.error_msg)

# 获取股票日线数据（带缓存）
print("\n获取股票日线数据...")
rs = bs.query_history_k_data_plus(
    "sh.600000",
    "date,code,open,high,low,close,volume",
    start_date="2025-01-01",
    end_date="2025-01-31",
    frequency="d",
    adjustflag="3"
)

# 处理数据
data_list = []
while (rs.error_code == '0') & rs.next():
    data_list.append(rs.get_row_data())
df = pd.DataFrame(data_list, columns=rs.fields)
print(f"获取到 {len(df)} 条数据")
print(df.head())

# 再次获取相同数据（从缓存）
print("\n再次获取相同数据（从缓存）...")
rs2 = bs.query_history_k_data_plus(
    "sh.600000",
    "date,code,open,high,low,close,volume",
    start_date="2025-01-01",
    end_date="2025-01-31",
    frequency="d",
    adjustflag="3"
)

data_list2 = []
while (rs2.error_code == '0') & rs2.next():
    data_list2.append(rs2.get_row_data())
df2 = pd.DataFrame(data_list2, columns=rs2.fields)
print(f"从缓存获取到 {len(df2)} 条数据")
print(df2.head())

# 获取股票基本信息
print("\n获取股票基本信息...")
rs_basic = bs.query_stock_basic(code="sh.600000")

data_list_basic = []
while (rs_basic.error_code == '0') & rs_basic.next():
    data_list_basic.append(rs_basic.get_row_data())
df_basic = pd.DataFrame(data_list_basic, columns=rs_basic.fields)
print(df_basic)

# 获取交易日历
print("\n获取交易日历...")
rs_trade = bs.query_trade_dates(
    start_date="2025-01-01",
    end_date="2025-01-31"
)

data_list_trade = []
while (rs_trade.error_code == '0') & rs_trade.next():
    data_list_trade.append(rs_trade.get_row_data())
df_trade = pd.DataFrame(data_list_trade, columns=rs_trade.fields)
print(f"获取到 {len(df_trade)} 个交易日")
print(df_trade.head())

# 获取性能指标
print("\n性能指标:")
metrics = bs.get_performance_metrics()
for key, value in metrics.items():
    print(f"{key}: {value}")

# 登出
bs.logout()
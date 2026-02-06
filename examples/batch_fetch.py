"""
批量获取数据示例
"""

from baostock_cache_system import BaoStockCacheSystem
import pandas as pd
import concurrent.futures

bs = BaoStockCacheSystem(
    data_root="e:/code/baostock_data",
    cache_size=1000,
    max_workers=4
)

# 登录
lg = bs.login()
print(lg.error_code, lg.error_msg)

# 批量获取多只股票数据
symbols = ["sh.600000", "sh.600519", "sz.000001", "sz.000858"]
start_date = "2025-01-01"
end_date = "2025-01-31"

print(f"\n批量获取 {len(symbols)} 只股票数据...")

# 存储结果
results = {}

# 使用线程池并行获取
def fetch_stock_data(symbol):
    print(f"获取 {symbol} 数据...")
    rs = bs.query_history_k_data_plus(
        symbol,
        "date,code,open,high,low,close,volume",
        start_date=start_date,
        end_date=end_date,
        frequency="d",
        adjustflag="3"
    )
    
    data_list = []
    while (rs.error_code == '0') & rs.next():
        data_list.append(rs.get_row_data())
    
    if data_list:
        return symbol, pd.DataFrame(data_list, columns=rs.fields)
    return symbol, None

# 并行获取
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
    future_to_symbol = {
        executor.submit(fetch_stock_data, symbol): symbol 
        for symbol in symbols
    }
    
    for future in concurrent.futures.as_completed(future_to_symbol):
        symbol, df = future.result()
        if df is not None:
            results[symbol] = df
            print(f"成功获取 {symbol} 数据，共 {len(df)} 条")
        else:
            print(f"获取 {symbol} 数据失败")

# 分析数据
print("\n数据分析:")
for symbol, df in results.items():
    if not df.empty:
        print(f"\n{symbol}:")
        print(f"日期范围: {df['date'].min()} 到 {df['date'].max()}")
        print(f"收盘价均值: {pd.to_numeric(df['close'], errors='coerce').mean():.2f}")
        print(f"成交量总和: {pd.to_numeric(df['volume'], errors='coerce').sum():.0f}")

# 批量获取多周期数据
print("\n批量获取多周期数据...")
symbol = "sh.600000"
frequencies = ["d", "w", "m", "60"]
period_results = {}

for freq in frequencies:
    print(f"获取 {freq} 数据...")
    rs = bs.query_history_k_data_plus(
        symbol,
        "date,code,open,high,low,close,volume",
        start_date=start_date,
        end_date=end_date,
        frequency=freq,
        adjustflag="3"
    )
    
    data_list = []
    while (rs.error_code == '0') & rs.next():
        data_list.append(rs.get_row_data())
    
    if data_list:
        period_results[freq] = pd.DataFrame(data_list, columns=rs.fields)
        print(f"成功获取 {freq} 数据，共 {len(period_results[freq])} 条")

# 分析多周期数据
print("\n多周期数据分析:")
for freq, df in period_results.items():
    if not df.empty:
        print(f"\n{freq}:")
        print(f"数据量: {len(df)} 条")
        print(f"日期范围: {df['date'].min()} 到 {df['date'].max()}")

# 获取性能指标
print("\n性能指标:")
metrics = bs.get_performance_metrics()
for key, value in metrics.items():
    print(f"{key}: {value}")

# 登出
bs.logout()
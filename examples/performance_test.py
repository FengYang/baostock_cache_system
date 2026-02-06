"""
性能测试示例
"""

from baostock_cache_system import BaoStockCacheSystem
import time
import pandas as pd

bs = BaoStockCacheSystem(
    data_root="e:/code/baostock_data",
    cache_size=1000,
    max_workers=4
)

# 登录
lg = bs.login()
print(lg.error_code, lg.error_msg)

# 测试参数
symbol = "sh.600000"
start_date = "2025-01-01"
end_date = "2025-01-31"

print("\n性能测试开始...")

# 测试1: 首次获取数据（无缓存）
print("\n测试1: 首次获取数据（无缓存）")
start_time = time.time()
rs1 = bs.query_history_k_data_plus(
    symbol,
    "date,code,open,high,low,close,volume",
    start_date=start_date,
    end_date=end_date,
    frequency="d",
    adjustflag="3"
)
data_list1 = []
while (rs1.error_code == '0') & rs1.next():
    data_list1.append(rs1.get_row_data())
time1 = time.time() - start_time
print(f"耗时: {time1:.2f} 秒")
print(f"数据量: {len(data_list1)} 条")

# 测试2: 重复获取数据（从缓存）
print("\n测试2: 重复获取数据（从缓存）")
start_time = time.time()
rs2 = bs.query_history_k_data_plus(
    symbol,
    "date,code,open,high,low,close,volume",
    start_date=start_date,
    end_date=end_date,
    frequency="d",
    adjustflag="3"
)
data_list2 = []
while (rs2.error_code == '0') & rs2.next():
    data_list2.append(rs2.get_row_data())
time2 = time.time() - start_time
print(f"耗时: {time2:.2f} 秒")
print(f"数据量: {len(data_list2)} 条")
print(f"性能提升: {time1/time2:.2f} 倍")

# 测试3: 批量获取多周期数据
print("\n测试3: 批量获取多周期数据")
frequencies = ["d", "w", "m", "60"]
times = []

for freq in frequencies:
    start_time = time.time()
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
    
    elapsed = time.time() - start_time
    times.append(elapsed)
    print(f"{freq}: {elapsed:.2f} 秒, {len(data_list)} 条")

# 测试4: 批量获取多只股票
print("\n测试4: 批量获取多只股票")
symbols = ["sh.600000", "sh.600519", "sz.000001"]
batch_start = time.time()

for s in symbols:
    rs = bs.query_history_k_data_plus(
        s,
        "date,code,open,high,low,close,volume",
        start_date=start_date,
        end_date=end_date,
        frequency="d",
        adjustflag="3"
    )
    data_list = []
    while (rs.error_code == '0') & rs.next():
        data_list.append(rs.get_row_data())
    print(f"{s}: {len(data_list)} 条")

batch_time = time.time() - batch_start
print(f"批量获取耗时: {batch_time:.2f} 秒")
print(f"平均每只股票: {batch_time/len(symbols):.2f} 秒")

# 测试5: 基本信息获取
print("\n测试5: 基本信息获取")
basic_start = time.time()
rs_basic = bs.query_stock_basic(code="sh.600000")
data_list_basic = []
while (rs_basic.error_code == '0') & rs_basic.next():
    data_list_basic.append(rs_basic.get_row_data())
basic_time = time.time() - basic_start
print(f"基本信息获取耗时: {basic_time:.2f} 秒")
print(f"数据量: {len(data_list_basic)} 条")

# 获取性能指标
print("\n性能指标:")
metrics = bs.get_performance_metrics()
for key, value in metrics.items():
    print(f"{key}: {value}")

print("\n性能测试完成！")
print(f"\n总结:")
print(f"首次获取: {time1:.2f} 秒")
print(f"缓存获取: {time2:.2f} 秒")
print(f"性能提升: {time1/time2:.2f} 倍")
print(f"缓存命中率: {metrics.get('cache_hits', 0)}/{metrics.get('cache_hits', 0) + metrics.get('cache_misses', 0)} = {metrics.get('cache_hits', 0)/(metrics.get('cache_hits', 0) + metrics.get('cache_misses', 0))*100:.1f}%")

# 登出
bs.logout()
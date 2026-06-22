import pandas as pd
import matplotlib.pyplot as plt

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial']
plt.rcParams['axes.unicode_minus'] = False

# === 1. 小时订单量柱状图 ===
hourly = pd.read_csv('results/hourly_trips.csv', names=['hour', 'count'], header=0)
# 如果第一行还是列名，可以试试 skiprows=1
hourly = hourly.sort_values('hour')
plt.figure(figsize=(10, 5))
plt.bar(hourly['hour'], hourly['count'], color='steelblue')
plt.xlabel('Hour of Day')
plt.ylabel('Order Count')
plt.title('Taxi Orders by Hour')
plt.xticks(range(0, 24))
plt.tight_layout()
plt.savefig('fig_hourly.png', dpi=150)
print('柱状图已保存为 fig_hourly.png')

# === 2. 热门上下车区域 ===
pickup = pd.read_csv('results/pickup_top10.csv', names=['lat', 'lon', 'count'], header=0)
dropoff = pd.read_csv('results/dropoff_top10.csv', names=['lat', 'lon', 'count'], header=0)
print("\nTop 10 Pickup Zones:")
print(pickup.to_string(index=False))
print("\nTop 10 Dropoff Zones:")
print(dropoff.to_string(index=False))

# === 3. 平均时长 vs 距离折线图 ===
# 读取时跳过可能的重复 header 行（保留第一个，剩下的过滤掉）
# 我们先读取所有行，然后过滤掉非数字的 dist_km 行
raw = pd.read_csv('results/avg_time_by_dist.csv', header=None, names=['dist_km', 'avg_duration_min'])
# 过滤掉行中 dist_km 包含 'dist_km' 的行（即多余的 header）
clean = raw[~raw['dist_km'].astype(str).str.contains('dist_km', na=False)]
# 转换为数值类型
clean['dist_km'] = pd.to_numeric(clean['dist_km'], errors='coerce')
clean['avg_duration_min'] = pd.to_numeric(clean['avg_duration_min'], errors='coerce')
clean = clean.dropna()

# 过滤 0-30 km
avg_time = clean[(clean['dist_km'] >= 0) & (clean['dist_km'] <= 30)]
avg_time = avg_time.sort_values('dist_km')

plt.figure(figsize=(10, 5))
plt.plot(avg_time['dist_km'], avg_time['avg_duration_min'],
         marker='o', color='darkorange', linewidth=2, markersize=4)
plt.xlabel('Distance (km)')
plt.ylabel('Average Duration (minutes)')
plt.title('Avg Trip Duration vs Distance')
plt.grid(True, linestyle='--', alpha=0.7)
plt.tight_layout()
plt.savefig('fig_distance_time.png', dpi=150)
print('折线图已保存为 fig_distance_time.png')

print('\n所有图表已生成！')
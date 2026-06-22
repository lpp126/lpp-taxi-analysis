from pyspark.sql import SparkSession
from pyspark.sql.functions import col, hour, avg, count, desc, udf
from pyspark.sql.types import DoubleType
import math

# 创建 SparkSession
spark = SparkSession.builder \
    .appName("NYC Taxi Analysis") \
    .master("spark://spark-master:7077") \
    .config("spark.hadoop.fs.defaultFS", "hdfs://namenode:9000") \
    .getOrCreate()

# 定义距离计算 UDF (Haversine 公式)
def haversine(lon1, lat1, lon2, lat2):
    # 转换为弧度
    lon1, lat1, lon2, lat2 = map(math.radians, [lon1, lat1, lon2, lat2])
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    r = 6371  # 地球半径，千米
    return c * r

distance_udf = udf(haversine, DoubleType())

# 读取数据
df = spark.read.csv("hdfs://namenode:9000/user/root/train.csv", header=True, inferSchema=True)

# 注册临时视图
df.createOrReplaceTempView("taxi")

# ---- 分析 1：每日订单量高峰时段 ----
hourly = df.withColumn("hour", hour(col("pickup_datetime"))) \
           .groupBy("hour").count().orderBy("hour")
hourly.show(24)
hourly.write.csv("hdfs://namenode:9000/user/root/hourly_trips.csv", header=True, mode="overwrite")

# ---- 分析 2：最受欢迎的上车区域 Top10 ----
pickup_zone = df.withColumn("zone_lat", (col("pickup_latitude") * 100).cast("int") / 100) \
                .withColumn("zone_lon", (col("pickup_longitude") * 100).cast("int") / 100) \
                .groupBy("zone_lat", "zone_lon") \
                .count().orderBy(desc("count")).limit(10)
pickup_zone.show()
pickup_zone.write.csv("hdfs://namenode:9000/user/root/pickup_top10.csv", header=True, mode="overwrite")

# ---- 分析 3：最受欢迎的下车区域 Top10 ----
dropoff_zone = df.withColumn("zone_lat", (col("dropoff_latitude") * 100).cast("int") / 100) \
                 .withColumn("zone_lon", (col("dropoff_longitude") * 100).cast("int") / 100) \
                 .groupBy("zone_lat", "zone_lon") \
                 .count().orderBy(desc("count")).limit(10)
dropoff_zone.show()
dropoff_zone.write.csv("hdfs://namenode:9000/user/root/dropoff_top10.csv", header=True, mode="overwrite")

# ---- 分析 4：平均出行时间与距离的关系 ----
# 先计算距离 (km) 和时长 (分钟)
df_with_dist = df.withColumn("distance_km", distance_udf(
                        col("pickup_longitude"), col("pickup_latitude"),
                        col("dropoff_longitude"), col("dropoff_latitude"))) \
                 .withColumn("duration_min", col("trip_duration") / 60)

# 按距离取整分组，求平均时长
avg_time_by_dist = df_with_dist.groupBy(col("distance_km").cast("int").alias("dist_km")) \
                               .agg(avg("duration_min").alias("avg_duration_min")) \
                               .orderBy("dist_km")
avg_time_by_dist.show(30)
avg_time_by_dist.write.csv("hdfs://namenode:9000/user/root/avg_time_by_dist.csv", header=True, mode="overwrite")

spark.stop()
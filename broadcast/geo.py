from geopy.distance import distance

# 第一个坐标点
# point1 = (31.2304, 121.4737)
point1 = (0.1, 0.1)

# 第二个坐标点
point2 = (39.9042, 116.4074)

# 计算两点间的距离（单位为千米）
dist = distance(point1, point2).km
print("两点间的距离为：{:.2f}千米".format(dist))

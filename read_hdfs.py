import pandas as pd

print("📂 正在读取 HDFS 日志文件...")

# 1. 读取 CSV
# LogHub 的 CSV 格式很标准，第一行是表头
df = pd.read_csv("HDFS_2k.csv")

# 2. 查看数据概况
print(f"✅ 读取成功！总共 {len(df)} 行。")
print("="*30)

# 3. 看看前 5 行长什么样 (Head)
print("📊 前 5 行数据预览：")
print(df[['Level', 'Content']].head(5)) 
print("="*30)

# 4. 统计一下有多少个 ERROR (Value Counts)
# 这是 Pandas 最强大的功能，一行代码做统计
print("📈 日志等级分布：")
print(df['Level'].value_counts())
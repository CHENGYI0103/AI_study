import pandas as pd

# 1. 先不带任何参数读进来
df = pd.read_csv("HDFS_2k.csv")

print("🔍 现在的列名长这样：")
print(df.columns.tolist())
print("-" * 30)

print("👀 第一行数据长这样：")
print(df.iloc[0])
print("-" * 30)

# ==========================================
# 🚑 自动修复方案
# ==========================================

# 如果列名很乱（比如把第一行数据当成了列名），或者是数字
# 我们强制给它重命名！
print("🛠️ 正在执行修复...")

# 假设文件是标准的 HDFS 结构，我们直接给它赋予标准列名
# 注意：如果你的文件只有 3 列，这里给 6 个名字会报错，所以我们用更稳妥的方法
if "Level" not in df.columns:
    # 方案 A：假设文件没有表头，我们需要重新读，并告诉 pandas "没有header"
    # 我们只取前几列试试
    try:
        # header=None 表示第一行不是标题，是数据
        df_fixed = pd.read_csv("HDFS_2k.csv", header=None)
        
        # 打印一下形状，看看有几列
        print(f"检测到 {df_fixed.shape[1]} 列数据。")
        
        # 针对 HDFS 常见格式的暴力修复：
        # 通常第 3 列是 INFO/WARN (索引是 2)
        # 通常第 5 列是 内容 (索引是 4)
        if df_fixed.shape[1] >= 5:
            df_fixed.rename(columns={2: 'Level', 4: 'Content'}, inplace=True)
            print("✅ 修复成功！已强制命名第3列为 Level，第5列为 Content。")
            print(df_fixed[['Level', 'Content']].head(3))
        else:
            print("❌ 数据列数太少，无法自动修复，请手动查看 CSV 内容。")
            
    except Exception as e:
        print(f"修复失败: {e}")

else:
    print("✅ 列名看起来是正确的，不需要修复。")
import pandas as pd
import random

# 定义一些常见的工业日志模板
log_templates = [
    ("INFO", "System health check passed."),
    ("INFO", "Data packet received from node A."),
    ("INFO", "User session created."),
    ("WARN", "High latency detected (300ms)."),
    ("WARN", "CPU temperature slightly elevated."),
    ("ERROR", "Database connection failed."),
    ("ERROR", "NullPointerException in module X."),
    ("CRITICAL", "System Core Dumped.")
]

print("🏭 正在生成 1000 条模拟日志...")

data = []
for i in range(1000):
    # 模拟真实分布：90% 是 INFO，故障是少数
    if random.random() > 0.9:
        # 10% 概率出现警告或错误
        level, content = random.choice(log_templates[3:])
    else:
        # 90% 概率是正常信息
        level, content = random.choice(log_templates[:3])
        
    data.append({
        "LineId": i + 1,
        "Timestamp": f"10:00:{i%60:02d}", # 简化的时间戳
        "Level": level,
        "Content": content
    })

# 保存为 CSV 文件
df = pd.DataFrame(data)
df.to_csv("industrial_logs.csv", index=False)

print("✅ 文件已生成: industrial_logs.csv")
print("   - 包含 1000 行数据")
print("   - 你可以用 Excel 打开查看它")
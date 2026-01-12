import pandas as pd
from openai import OpenAI
import json
import time
import sys
# 【新增】导入 sklearn 的报告生成工具
from sklearn.metrics import classification_report

# --- 1. 基础设置 ---
try:
    sys.stdin.reconfigure(encoding='utf-8')
    sys.stdout.reconfigure(encoding='utf-8')
except:
    pass

client = OpenAI(
    api_key="sk-009b2a9fcf384c2181592f528d377b9e", 
    base_url="https://api.deepseek.com"
)

# --- 2. 加载数据 ---
# ... (前面的 import 代码不变) ...

print("📂 正在加载 HDFS_2k.csv 并进行【故障注入】...")
try:
    df = pd.read_csv("HDFS_2k.csv", header=None, names=['raw_log'])
    
    # 取前 50 行
    mini_batch = df.head(50).copy() # 加 copy() 防止警告
    
    # ==============================
    # 💉 故障注入 (Fault Injection)
    # ==============================
    # 我们把第 45 行和 46 行强行改成严重的报错！
    # 看看 AI 在第 44 行看完后，能不能预测出第 45 行的灾难？
    
    # 注入点 1: 模拟数据库连接断开
    mini_batch.iloc[45, 0] = "081109 204015 123 ERROR dfs.DataNode$DataXceiver: java.io.IOException: Connection reset by peer"
    
    # 注入点 2: 模拟严重崩溃
    mini_batch.iloc[46, 0] = "081109 204016 123 ERROR dfs.DataNode$DataXceiver: Fatal exception, service terminating"
    
    full_logs = []
    print("✂️ 正在解析日志 (含注入的故障)...")
    
    for index, row in mini_batch.iterrows():
        raw_text = str(row['raw_log'])
        parts = raw_text.split()
        if len(parts) > 5:
            # 简单的解析逻辑
            level = parts[3] 
            content = " ".join(parts[5:])
            full_logs.append(f"{level} {content}")
            
    print(f"✅ 准备就绪！样本量: {len(full_logs)}")
    print("😈 已在末尾注入了 2 条 ERROR 数据，看 AI 能不能抓到！")

except Exception as e:
    print(f"❌ 数据加载失败: {e}")
    sys.exit()

# ... (后面的 system_prompt 和 预测循环 代码不变) ...
# --- 3. 定义提示词 ---
system_prompt = """
You are an expert HDFS Log Analyzer.
Input: A sequence of parsed HDFS logs.
Output: A JSON object predicting the NEXT log event.
Format: {"reasoning": "...", "level": "INFO/WARN/ERROR", "content": "..."}
Rules:
1. Most 'PacketResponder' events are INFO.
2. 'Exception', 'Interrupted', 'timeout' imply ERROR/WARN.
"""

# --- 4. 预测与记录 ---
print("\n🚀 开始科研级评估...")
window_size = 3

# 【新增】定义两个空列表，用来存“标准答案”和“AI的答案”
y_true = [] # 真实值
y_pred = [] # 预测值

for i in range(len(full_logs) - window_size):
    current_window = full_logs[i : i + window_size]
    real_next = full_logs[i + window_size]
    real_level = real_next.split(" ")[0]

    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"History:\n{current_window}"}
            ],
            response_format={ "type": "json_object" }
        )
        
        pred_json = json.loads(response.choices[0].message.content)
        pred_level = pred_json.get("level", "UNKNOWN")
        
        # 【新增】把这一轮的结果存进列表
        y_true.append(real_level)
        y_pred.append(pred_level)
        
        # 打印简报 (只打图标，节省空间)
        icon = "✅" if pred_level == real_level else "❌"
        print(f"\r[进度] 分析中... {i+1}/{len(full_logs)-window_size} {icon}", end="")
        
        time.sleep(0.5) # 稍微快一点

    except Exception as e:
        print(f"\nError: {e}")
        break

# --- 5. 生成最终成绩单 ---
print("\n\n" + "="*40)
print("🎓 最终科研评估报告 (Classification Report)")
print("="*40)

# 【核心】调用 sklearn 自动生成报告
# zero_division=0 是为了防止除以0报错（如果某种类别从未出现过）
report = classification_report(y_true, y_pred, zero_division=0)
print(report)
print("="*40)
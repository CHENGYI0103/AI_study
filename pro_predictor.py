import pandas as pd
from openai import OpenAI
import json
import time
import sys

# 防止乱码
try:
    sys.stdin.reconfigure(encoding='utf-8')
    sys.stdout.reconfigure(encoding='utf-8')
except:
    pass

client = OpenAI(
    api_key="sk-009b2a9fcf384c2181592f528d377b9e", 
    base_url="https://api.deepseek.com"
)

# ==========================================
# 1. 读取 CSV 数据 (模拟真实工业场景)
# ==========================================
print("📂 正在读取 industrial_logs.csv ...")
df = pd.read_csv("industrial_logs.csv")

# 关键技巧：我们只取最后 10 行来演示预测，否则 1000 行跑完要花很久钱
# 在实际研究中，你可以循环整个文件
test_slice = df.iloc[500:520].reset_index(drop=True)

# 把 DataFrame 转换成我们熟悉的字符串列表格式
# 格式示例: "INFO System health check passed."
full_logs = []
for index, row in test_slice.iterrows():
    log_str = f"{row['Level']} {row['Content']}"
    full_logs.append(log_str)

print(f"✅ 加载完成！准备分析最后 {len(full_logs)} 行数据。\n")

# ==========================================
# 2. 定义提示词 (保持不变)
# ==========================================
system_prompt = """
You are an AIOps Log Predictor.
Input: A sequence of historical logs.
Output: A JSON object predicting the NEXT log.

Format: 
{
    "reasoning": "Step-by-step analysis...",
    "level": "INFO/WARN/ERROR",
    "content": "Summary of prediction"
}

IMPORTANT:
- If history is mostly INFO, predict INFO.
- Only predict ERROR if you see multiple WARNs or specific patterns.
"""

# ==========================================
# 3. 滑动窗口预测
# ==========================================
window_size = 3

for i in range(len(full_logs) - window_size):
    current_window = full_logs[i : i + window_size]
    real_next_log = full_logs[i + window_size]
    
    # 提取真实标签 (Level) 用于对比
    real_level = real_next_log.split(" ")[0]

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
        
        # 结果可视化
        is_correct = (pred_level == real_level)
        icon = "✅" if is_correct else "❌"
        
        print(f"[窗口 {i+1}]")
        print(f"历史: {current_window}")
        print(f"预测: {pred_level} | 真实: {real_level}")
        print(f"分析: {pred_json.get('reasoning')}")
        print(f"结果: {icon}\n")
        
        time.sleep(1) # 休息一下，防止 API 刷太快
        
    except Exception as e:
        print(f"Error: {e}")
        break
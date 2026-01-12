from openai import OpenAI
import sys

# 1. 环境配置 (老规矩，防乱码)
try:
    sys.stdin.reconfigure(encoding='utf-8')
    sys.stdout.reconfigure(encoding='utf-8')
except:
    pass

client = OpenAI(
    api_key="sk-009b2a9fcf384c2181592f528d377b9e", 
    base_url="https://api.deepseek.com"
)

# 2. 模拟一段服务器日志数据
# 这是一个典型的从“正常”逐渐恶化到“崩溃”的过程
server_logs = """
[10:00:01] INFO: Web service started successfully. Port: 8080.
[10:15:20] INFO: User login request processed. Latency: 45ms.
[10:30:05] WARN: Response latency increased to 500ms. Database connection pool at 60%.
[10:45:00] WARN: Response latency 1200ms. Slow query detected in table 'users'.
[11:00:10] ERROR: Connection timeout. Database pool exhausted (100%).
[11:05:00] CRITICAL: Service Unresponsive. Health check failed.
"""

# 3. 编写提示词：要求 AI 做“故障预测”和“根因分析”
# 这就是研究的核心：如何设计 Prompt 让模型展现推理能力
system_prompt = """
You are an AIOps expert specializing in Log Analysis and Fault Prediction.
I will provide you with a sequence of server logs.

Your task is to:
1. **Analyze the Trend**: Describe how the system state changed over time.
2. **Root Cause Analysis (RCA)**: Based on the sequence, what is the fundamental reason for the crash?
3. **Prediction logic**: If you only saw the logs up to [10:45:00], could you predict the crash at [11:05:00]? Explain which signals were the predictors.

Answer in Chinese.
"""

print("--- 🤖 正在分析服务器日志... ---")

try:
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Logs:\n{server_logs}"}
        ]
    )
    
    analysis = response.choices[0].message.content
    
    print("\n" + "="*40)
    print("📊 故障预测分析报告")
    print("="*40)
    print(analysis)
    print("="*40 + "\n")
    
except Exception as e:
    print(f"Error: {e}")
from openai import OpenAI
import time
import json

client = OpenAI(
    api_key="sk-009b2a9fcf384c2181592f528d377b9e", 
    base_url="https://api.deepseek.com"
)

full_logs = [
    "10:00:00 INFO System started",
    "10:01:00 INFO User login success",
    "10:02:00 INFO Data synced",
    "10:03:00 WARN CPU usage at 70%",
    "10:04:00 WARN CPU usage at 85%",
    "10:05:00 WARN Memory leak detected",
    "10:06:00 ERROR Database timeout",
    "10:07:00 CRITICAL System Crash"
]

# 【核心修改】Json Mode
# 现在的 Prompt 强制要求输出 JSON，方便代码解析
# 【核心修改】Few-Shot Prompting
# 我们在提示词里直接嵌入两个“示例（Examples）”
# 教会 AI：
# 1. 连续 INFO 时，通常还是 INFO
# 2. 只有看到 CPU 升高，才去猜 WARN

# 【核心修改】Chain of Thought (CoT)
# 我们修改了 JSON 结构，增加了 "reasoning" 字段。
# 关键点：要求 AI "Think step by step" (一步步思考)。

# 【核心修改】Knowledge-Enhanced Prompting (RAG 模拟)
# 我们模拟检索到了相关的维修知识，并喂给 AI。
# 这告诉 AI：不要瞎猜，要根据知识库里的“已知病症”来诊断。

knowledge_base = """
[Knowledge Base / Known Issues]
1. Known Bug #404: If CPU load > 80%, it often triggers a 'Memory leak' warning due to the garbage collector failing.
2. Normal Behavior: 'Data synced' is a routine background task, usually followed by 'CPU usage' spikes.
3. Critical Rule: Only 'Database timeout' leads to an immediate CRITICAL crash.
"""

system_prompt = f"""
You are a log predictor equipped with a domain knowledge base.
Input: Recent logs.
Output: A JSON object predicting the NEXT log.

Format: 
{{
    "reasoning": "Consulting the Knowledge Base... [Analysis]", 
    "level": "INFO/WARN/ERROR/CRITICAL", 
    "content": "summary"
}}

{knowledge_base}

IMPORTANT:
Use the [Knowledge Base] to guide your prediction. 
For example, if you see high CPU, check if there is a known bug related to it.

Now, analyze the user input.
"""

print("--- 📊 自动化评估开始 ---")

window_size = 3
correct_count = 0
total_count = 0

for i in range(len(full_logs) - window_size):
    current_window = full_logs[i : i + window_size]
    real_next_log = full_logs[i + window_size]
    
    # 简单的文本处理，提取真实日志的 Level (INFO, WARN...)
    real_level = real_next_log.split(" ")[1] 

    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Logs:\n{current_window}"}
            ],
            # 这里可以开启 json_object 模式（如果模型支持），或者靠 Prompt 约束
            response_format={ "type": "json_object" } 
        )
        
        # 1. 解析 AI 的 JSON 回答
        prediction_json = json.loads(response.choices[0].message.content)
        pred_level = prediction_json.get("level", "UNKNOWN")
        
        # 2. 自动判分
        is_correct = (pred_level == real_level)
        if is_correct:
            correct_count += 1
            result_icon = "✅"
        else:
            result_icon = "❌"
            
        print(f"\n[测试样本 {i+1}]")
        print(f"输入窗口: ...{current_window[-1]}")
        print(f"AI 预测: [{pred_level}] {prediction_json.get('content')}")
        print(f"真实结果: [{real_level}] {real_next_log}")
        print(f"判定: {result_icon}")
        
        total_count += 1
        
    except Exception as e:
        print(f"Error: {e}")
        break
    
    time.sleep(1)

# 最后输出总分
accuracy = (correct_count / total_count) * 100
print("\n" + "="*30)
print(f"📈 最终成绩单: 准确率 {accuracy:.1f}%")
print("="*30)
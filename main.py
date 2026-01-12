from openai import OpenAI
import fitz  # PyMuPDF
import sys

# 1. 必不可少的防乱码补丁
try:
    sys.stdin.reconfigure(encoding='utf-8')
    sys.stdout.reconfigure(encoding='utf-8')
except:
    pass

client = OpenAI(
    api_key="sk-009b2a9fcf384c2181592f528d377b9e", 
    base_url="https://api.deepseek.com"
)

# 2. 读取 PDF (不做特殊清洗，直接生读)
def extract_text_from_pdf(file_path):
    try:
        doc = fitz.open(file_path)
        full_text = ""
        # 为了节省 Token 和时间，我们先只读前 5 页 (通常包含摘要、引言和方法)
        # 如果你的论文很长，可以去掉 [:5]
        for page in doc[:5]:
            full_text += page.get_text()
        doc.close()
        return full_text
    except Exception as e:
        return f"Error: {e}"

print("--- 🏭 正在读取 CFD 论文 (paper.pdf)... ---")
paper_content = extract_text_from_pdf("paper.pdf")

# 检查一下是否读到了东西
if len(paper_content) < 100:
    print("⚠️ 警告：似乎没读到什么内容，请检查 PDF 是否是纯图片的扫描件。")
else:
    print(f"✅ 成功读取 {len(paper_content)} 个字符。")

# ==========================================
# 3. 【核心】设定“CFD 审稿人”人设
# ==========================================
# 这是一个高级提示词技巧：
# 我们明确告诉 AI 可能会遇到“乱码”和“断行”，并指定它提取特定的专业字段。
# ==========================================
system_prompt = f"""
You are an expert Research Assistant in Computational Fluid Dynamics (CFD).
The user will provide text extracted from a PDF. 
Note: The text may have layout issues (mixed columns, broken sentences) and garbled formulas.

Your Task:
Ignore the noise and layout errors. Analyze the content and extract the following information into a structured summary in Chinese:

1. 【研究目标】(Objective): What is this paper trying to solve?
2. 【模拟方法】(Methodology): 
   - Turbulence Model (e.g., k-epsilon, LES, DNS)?
   - Software used (e.g., ANSYS Fluent, OpenFOAM)?
   - Grid/Mesh type?
3. 【关键参数】(Key Parameters): Reynolds number, Boundary conditions, etc.
4. 【主要结论】(Conclusion): What did they find?

If specific details (like software name) are not mentioned, state "Not mentioned".
Answer in Chinese.

Document Content:
{paper_content}
"""

print("--- 🧠 正在进行专业分析 (DeepSeek 思考中)... ---")

try:
    # 这里我们不需要多轮对话，直接让它做一次深度的“阅读理解”
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": "请生成这份流体力学论文的分析报告。"}
        ]
    )

    report = response.choices[0].message.content
    
    print("\n" + "="*40)
    print("📊 CFD 论文分析报告")
    print("="*40)
    print(report)
    print("="*40 + "\n")
    
    # 顺手保存一下
    with open("paper_analysis.txt", "w", encoding="utf-8") as f:
        f.write(report)
    print("✅ 报告已保存至 paper_analysis.txt")

except Exception as e:
    print(f"分析失败: {e}")
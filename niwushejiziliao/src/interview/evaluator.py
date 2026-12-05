# src/interview/evaluator.py
import json
import re
from pathlib import Path
from typing import Dict, List
from src.utils.file_io import read_json, write_json
from src.llm import get_llm
from src.wrong_book import add_wrong_question, get_threshold

# ==========================================
# 尝试加载你刚刚下载的本地语义模型
# ==========================================
# 自动获取项目根目录（放在 try 外，保证语义模型加载失败时也已定义）
PROJECT_ROOT = Path(__file__).resolve().parents[2]

try:
    from sentence_transformers import SentenceTransformer, util
    
    LOCAL_MODEL_PATH = PROJECT_ROOT / "model"
    
    print(f"[系统] 正在加载本地语义模型: {LOCAL_MODEL_PATH}")
    # 加载本地模型（不联网）
    sim_model = SentenceTransformer(str(LOCAL_MODEL_PATH))
    print("[系统] 语义模型加载成功！")
except Exception as e:
    print(f"[警告] 语义模型加载失败，退回轻量级字面匹配算法。原因: {e}")
    sim_model = None

SESSIONS_FILE = PROJECT_ROOT / "files" / "sessions.json"
REPORT_FILE = PROJECT_ROOT / "files" / "evaluation_report.json"

def calculate_similarity(text1: str, text2: str) -> float:
    """
    计算语义相似度。
    优先使用你本地下载的 text2vec 模型。
    """
    if not text1 or not text2:
        return 0.0
    
    if sim_model:
        try:
            # 将文本转为向量
            embeddings = sim_model.encode([text1, text2], convert_to_tensor=True)
            # 计算余弦相似度 (0 到 1)
            score = util.cos_sim(embeddings[0], embeddings[1]).item()
            return max(0.0, score) # 防止出现极小概率的负分
        except Exception as e:
            print(f"[错误] 向量计算失败，使用保底算法: {e}")
            pass

    # 兜底：如果模型加载失败，使用字面重合度算法
    def clean_text(text):
        return set(re.sub(r'[^\w\s]', '', text))
    set1, set2 = clean_text(text1), clean_text(text2)
    if not set1 or not set2:
        return 0.0
    return len(set1.intersection(set2)) / len(set1.union(set2))


def run_evaluation():
    print("\n[系统] 正在读取面试记录，准备评估...")
    session_data = read_json(SESSIONS_FILE)
    if not session_data or not session_data.get("history"):
        print("[错误] 找不到面试记录或记录为空！")
        return

    position = session_data.get("position", "未知岗位")
    history = session_data["history"]
    
    threshold = get_threshold()
    print(f"[系统] 当前错题阈值设定为：低于 {threshold} 分")

    grouped_qas: Dict[str, List[dict]] = {}
    for record in history:
        q_index = record["round"].split("_")[0]
        if q_index not in grouped_qas: grouped_qas[q_index] = []
        grouped_qas[q_index].append(record)

    print(f"[系统] 共发现 {len(grouped_qas)} 个主问题，开始逐题深度剖析...")
    question_evaluations = []
    total_score = 0

    for q_index, rounds in grouped_qas.items():
        qa_text = ""
        main_question = rounds[0]["question"]
        category = rounds[0]["category"]
        ref_answer = rounds[0].get("reference_answer", "") 
        
        for r in rounds:
            qa_text += f"候选人回答: {r['answer']}\n"
            if r['action'] not in ["next_question", "forced_next"]:
                qa_text += f"(面试官追问: {r['ai_reply']})\n"

        # 核心逻辑：先做客观语义相似度计算
        sim_score = calculate_similarity(qa_text, ref_answer) if ref_answer else 0.0
        sim_percentage = round(sim_score * 100, 1)
        print(f" -> 第 {q_index} 题客观语义相似度拟合：{sim_percentage}%")

        # 将相似度结果作为客观依据，传给大模型
        prompt = f"""
你是一个极度严苛、专业的资深面试官，正在评估候选人的表现。
【面试岗位】：{position}
【当前考题】：{main_question}
【题型分类】：{category}

【官方标准答案与评分要点】：
{ref_answer if ref_answer else "无固定标准答案，请根据该岗位的专业要求评判。"}

【候选人的对话表现】：
{qa_text}

【系统客观辅助指标】：
系统计算得出，候选人的回答与标准答案的客观语义相似度为：**{sim_percentage}%**。

请参考这个客观指标，但也要发挥你的主观判断（如果候选人用自己的话表达了同样的意思，即使相似度低也可以给高分；如果候选人只是死记硬背，即使相似度高也要扣分）。请你综合剖析候选人的回答。

并严格返回 JSON 格式，包含以下字段：
{{
  "score": 85,
  "comment": "整体回答逻辑清晰，技术点基本答到。",
  "flaws": "缺乏底层原理的深挖，没有给出具体的数据支撑。", 
  "suggestions": "建议在回答时采用 STAR 法则，先讲背景，再讲你采取的具体技术手段，最后强调业务结果。"
}}
"""
        print(f" - 正在综合剖析第 {q_index} 题: {main_question[:15]}...")
        res = get_llm(prompt)
        
        score, comment, flaws, suggestions = 60, "无点评", "未指出", "无建议"
        if res and isinstance(res, dict):
            score = res.get("score", 60)
            comment = res.get("comment", "无点评")
            flaws = res.get("flaws", "未指出")
            suggestions = res.get("suggestions", "无建议")
        try: score = max(0, min(100, int(score)))
        except: score = 60
            
        total_score += score
        question_evaluations.append({
            "q_index": q_index, "category": category, "question": main_question,
            "score": score, "comment": comment, "flaws": flaws, "suggestions": suggestions,
            "raw_dialogue": qa_text.strip(),
            "similarity": sim_percentage  # 将客观相似度存入报告数据
        })

        # 错题收集
        if score < threshold:
            wrong_data = {
                "question": main_question,
                "category": category,
                "score": score,
                "answer": qa_text, 
                "flaws": flaws,
                "suggestions": suggestions,
                "reference_answer": ref_answer
            }
            add_wrong_question(wrong_data)

    avg_score = round(total_score / len(question_evaluations), 1) if question_evaluations else 0
    print(f"[系统] 单题剖析完毕，平均分: {avg_score}。正在生成总体评估报告...")

    summary_prompt = f"""
你是一个 HR 总监。请根据候选人的各题目表现，写一份全面的总体评估。
【岗位】：{position}
【单题记录】：
{json.dumps([{"题型": q["category"], "得分": q["score"], "不足": q["flaws"]} for q in question_evaluations], ensure_ascii=False)}

要求严格返回 JSON 格式：
{{
  "overall_score": 85,  
  "overall_summary": "候选人在基础技术上表现扎实，表达流畅。但在面对压力追问时略显紧张，且项目经验缺乏深度。",
  "main_flaws": ["缺乏高并发项目经验", "STAR法则运用不够熟练", "对底层原理的掌握停留在表面"], 
  "main_suggestions": ["建议多参与核心系统重构", "针对性练习行为面试题的答题结构", "深入阅读框架源码"] 
}}
"""
    summary_res = get_llm(summary_prompt)
    if not summary_res or "overall_summary" not in summary_res:
        summary_res = {"overall_score": avg_score, "overall_summary": "解析失败。", "main_flaws": ["失败"], "main_suggestions": ["失败"]}

    final_report = {
        "session_id": session_data.get("session_id"), "candidate": session_data.get("candidate"),
        "position": position, "evaluation_date": session_data.get("end_time"),
        "average_score": avg_score, "overall_evaluation": summary_res, "details": question_evaluations
    }
    write_json(REPORT_FILE, final_report)
    print(f"\n[成功] 评估完成！报告已保存至: {REPORT_FILE}")
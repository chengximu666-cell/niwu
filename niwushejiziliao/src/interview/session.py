# src/interview/session.py
import uuid
import random
from datetime import datetime
from pathlib import Path
from typing import Dict

from src.interview.selection import JobSelection
from src.interview.question import pick_questions, ai_ask_question, ai_evaluate_turn
from src.utils.file_io import read_json, write_json

# 路径配置
PROJECT_ROOT = Path(__file__).resolve().parents[2]
SESSIONS_FILE = PROJECT_ROOT / "files" / "sessions.json"

# 每个问题允许的最大有效交互轮数
MAX_FOLLOW_UPS = 5


def run_mock_interview(sel: JobSelection, candidate_name: str = "候选人"):
    """运行控制台模拟面试：启动重置，运行中实时读改写。"""
    
    # 1. 初始化当前场次的全新骨架
    session_id = uuid.uuid4().hex[:8] 
    start_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    current_session = {
        "session_id": session_id,
        "candidate": candidate_name,
        "position": sel.position,
        "start_time": start_time,
        "end_time": "",
        "is_finished": False,
        "history": []
    }
    
    # 2. 【启动时】覆写：如果存在就覆盖，不存在就创建
    write_json(SESSIONS_FILE, current_session)

    print(f"\n=============================================")
    print(f" 模拟面试开始 | 岗位: {sel.position} | 候选人: {candidate_name}")
    print(f" 场次ID: {session_id} (已创建/覆盖历史文件)")
    print(f"=============================================\n")

    questions = pick_questions(sel)
    if not questions:
        print("没有抽到题目，面试取消。")
        return

    history_text = ""

    # 3. 开始按顺序问答
    for i, q in enumerate(questions):
        print(f"\n--- [第 {i+1} 题 / 共 {len(questions)} 题 | 环节: {q.category}] ---")
        
        if i == 0:
            ai_prompt = ai_ask_question(q)
        else:
            ai_prompt = f"好的，我们来看下一个问题：{q.content}"
        
        print(f"AI 面试官: {ai_prompt}")
        
        turn_count = 0
        while True:
            user_answer = input("你的回答: ").strip()
            if not user_answer: 
                continue

            history_text += f"\n面试官: {ai_prompt}\n候选人: {user_answer}"

            # ==========================================
            # 生成记录的逻辑封装，方便复用
            # ==========================================
            def save_round(action_name, reply_text):
                round_record = {
                    "round": f"{i+1}_{turn_count}", "category": q.category,
                    "question": q.content, "answer": user_answer,
                    "ai_reply": reply_text, "action": action_name
                }
                # 【后续时】先读
                saved_data = read_json(SESSIONS_FILE)
                # 兜底：如果读取失败或ID对不上，就用内存里的
                if not saved_data or saved_data.get("session_id") != session_id:
                    saved_data = current_session
                
                # 追加本轮并写入
                saved_data["history"].append(round_record)
                write_json(SESSIONS_FILE, saved_data)
                print(" [已实时保存本轮记录]")

            # ==========================================
            # 【强制拦截】：达到上限，强制收尾
            # ==========================================
            if turn_count >= MAX_FOLLOW_UPS:
                endings = [
                    "好的，你对这个问题的理解我已经比较清楚了。由于时间关系，我们先聊到这里，来看下一个问题。",
                    "嗯，你的思路挺有意思的。这个环节我们先过，接下来换个方向聊聊。",
                    "好的，感谢你的分享。关于这个话题我们先探讨到这，看下一个问题。",
                    "好的，这部分我们了解得差不多了，我们继续推进下一题。"
                ]
                ai_reply = random.choice(endings)
                print(f"\nAI 面试官: {ai_reply}")
                save_round("forced_next", ai_reply)
                break 

            # 正常让 AI 判断
            print("\n(AI 正在思考...)")
            eval_result = ai_evaluate_turn(q.content, user_answer, history_text)
            
            action = eval_result.get("action", "next_question")
            ai_reply = eval_result.get("reply", "好的。")
            
            print(f"AI 面试官: {ai_reply}")
            
            # 保存本轮
            save_round(action, ai_reply)

            # 【澄清机制】
            if action == "clarify":
                ai_prompt = ai_reply
                continue

            # 正式算作一轮有效对话
            turn_count += 1

            if action == "next_question":
                break
            
            ai_prompt = ai_reply

    # 5. 面试结束，先读，更新状态，再写
    final_data = read_json(SESSIONS_FILE)
    if final_data and final_data.get("session_id") == session_id:
        final_data["is_finished"] = True
        final_data["end_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        write_json(SESSIONS_FILE, final_data)
    
    print("\n=============================================")
    print(" 面试结束！最新记录已保存。")
    print("=============================================\n")


# ==========================================
# 自测运行
# ==========================================
if __name__ == "__main__":
    sel = JobSelection("技术研发类", "软件开发", "后端开发工程师")
    run_mock_interview(sel, "张三")
import random
from pathlib import Path
from typing import Dict, List
from dataclasses import dataclass
from src.interview.selection import JobSelection
from src.utils.file_io import read_json
from src.llm import generate_llm_text, get_llm


@dataclass
class Question:
    id: str
    content: str       # 纯题目（给候选人看）
    category: str
    skills: List[str]
    reference_answer: str = ""  # 标准答案+评分标准（给大模型看）


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_FILE = PROJECT_ROOT / "files" / "questions" / "questions.json"
RAW_BANK: Dict = read_json(DATA_FILE)

INTERVIEW_STAGES = [
    "自我介绍", "自我认知问题", "STAR经历深挖题", "岗位行业认知题",
    "专业实操题", "职业规划&稳定性题", "压力思辨题", "候选人反问环节"
]

STAGE_LIMITS = {
    "自我介绍": (1, 1), "自我认知问题": (1, 2), "STAR经历深挖题": (1, 2),
    "岗位行业认知题": (1, 1), "专业实操题": (2, 3), "职业规划&稳定性题": (1, 1),
    "压力思辨题": (1, 2), "候选人反问环节": (1, 1)
}


def split_question_and_answer(text: str) -> tuple[str, str]:
    """根据你的新数据格式，将题目和答案切开"""
    # 寻找 "答案" 作为分割点
    if "\n答案" in text:
        parts = text.split("\n答案", 1)
        q_text = parts[0]
        # 补上 "答案" 两个字，方便大模型评估
        a_text = "答案" + parts[1]
    elif "答案：" in text:
        parts = text.split("答案：", 1)
        q_text = parts[0]
        a_text = "答案：" + parts[1]
    else:
        q_text = text
        a_text = ""

    # 清理题目中的“问题：”前缀
    q_text = q_text.replace("问题：", "").replace("问题:", "").strip()
    return q_text, a_text.strip()


def get_pools(sel: JobSelection) -> Dict:
    """获取该岗位的专属题库，如果存在通用题库，则合并进去"""
    pools = {}

    # 1. 获取当前岗位的题库
    pos_bank = RAW_BANK.get(sel.direction, {}).get(sel.track, {}).get(sel.position, {})
    if isinstance(pos_bank, dict):
        for k, v in pos_bank.items():
            if isinstance(v, list):
                pools.setdefault(k, []).extend(v)

    # 2. 获取通用题库【修复key：二级节点是 通用，不是通用素质】
    generic_bank = RAW_BANK.get("通用（全岗位）", {}).get("通用", {}).get("通用行为面试", {})
    if isinstance(generic_bank, dict):
        for k, v in generic_bank.items():
            if isinstance(v, list):
                pools.setdefault(k, []).extend(v)

    return pools


def pick_questions(sel: JobSelection) -> List[Question]:
    all_pools = get_pools(sel)
    if not all_pools:
        print(f"[警告全真抽题] 岗位 {sel.position} 没有任何题库数据！")
        return []
    selected_questions = []
    q_id_counter = 1
    for stage in INTERVIEW_STAGES:
        pool = all_pools.get(stage, [])
        if not pool:
            print(f"[警告全真抽题] 环节[{stage}]无题目，跳过")
            continue

        min_k, max_k = STAGE_LIMITS.get(stage, (1, 2))
        # 防止抽取数量超过题库总量
        k = random.randint(min_k, min(max_k, len(pool)))
        chosen_texts = random.sample(pool, k)
        for text in chosen_texts:
            pure_q, ref_ans = split_question_and_answer(text)
            selected_questions.append(
                Question(id=f"q_{q_id_counter}", content=pure_q, category=stage, skills=[], reference_answer=ref_ans)
            )
            q_id_counter += 1
    return selected_questions


def pick_specialized_questions(sel: JobSelection, stage: str, count: int) -> List[Question]:
    """专项训练抽题：只抽指定的阶段，并限制数量；已合并岗位+通用池"""
    all_pools = get_pools(sel)
    pool = all_pools.get(stage, [])
    if not pool:
        print(f"[警告专项训练] 岗位:{sel.position} 阶段:{stage} 题库池为空！")
        return []
    k = min(count, len(pool))
    chosen_texts = random.sample(pool, k)
    selected_questions = []
    for i, text in enumerate(chosen_texts):
        pure_q, ref_ans = split_question_and_answer(text)
        selected_questions.append(
            Question(id=f"sp_{i+1}", content=pure_q, category=stage, skills=[], reference_answer=ref_ans)
        )
    return selected_questions


def ai_ask_question(question: Question) -> str:
    prompt = f"""
你是一个专业且友善的面试官。
当前面试环节：【{question.category}】
你需要向候选人提出的问题：{question.content}
请你用自然、口语化的方式，向候选人提出这个问题。
直接输出你要对候选人说的话，不要任何解释。
"""
    return generate_llm_text(prompt).content.strip()


def ai_evaluate_turn(current_question: str, user_answer: str, history_text: str) -> dict:
    prompt = f"""
你是一个真实、专业、干练的资深面试官，正在进行面试。
【当前题目】：{current_question}
【之前的对话历史】：{history_text if history_text else "无"}
【候选人的最新回答】：{user_answer}
请根据候选人的回答，做出最符合人类面试官的反应，并决定下一步。
【严格纪律要求】：
1. 如果候选人要求重复、没听清，请简短重述你的问题。action 必须是 "clarify"。
2. 如果候选人答非所问、敷衍、不礼貌，请礼貌指出并结束本题（next_question）。
3. 如果候选人回答偏题，拉回正轨并追问（follow_up）。
4. 决定进入下一题（next_question）时，**你只需要给出简短的过渡语（如“回答得很清晰，我们来看下一个问题”），千万不要在 reply 里自己念出下一道题的具体内容！系统会自动拼接。**
请严格输出纯 JSON，格式如下：
{{
  "action": "follow_up",  // 只能是 "clarify" 或 "follow_up" 或 "next_question"
  "reply": "面试官直接对候选人说的话（换题时只写过渡语）"
}}
"""
    res = get_llm(prompt)
    if not res or "action" not in res:
        return {"action": "next_question", "reply": "好的，我们来看下一个问题。"}
    return res

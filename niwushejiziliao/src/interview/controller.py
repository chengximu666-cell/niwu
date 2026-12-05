import uuid
from datetime import datetime
from pathlib import Path
from src.interview.question import pick_questions, pick_specialized_questions, ai_evaluate_turn
from src.utils.file_io import write_json

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SESSIONS_FILE = PROJECT_ROOT / "files" / "sessions.json"
MAX_FOLLOW_UPS = 5


class InterviewController:
    def __init__(self, job_selection, candidate_name="候选人", mode="full", target_stage=None, train_count=3):
        self.sel = job_selection
        self.candidate = candidate_name
        self.mode = mode

        # 核心分流：根据模式抽题
        if self.mode == "specialized":
            self.questions = pick_specialized_questions(self.sel, target_stage, train_count)
            # 专项训练判空，直接抛出异常，上层GUI捕获提示用户
            if len(self.questions) == 0:
                raise RuntimeError(f"专项训练[{target_stage}]没有可用题目，请更换训练题型")
            position_title = f"{self.sel.position} (专项: {target_stage})"
        else:
            self.questions = pick_questions(self.sel)
            position_title = self.sel.position

        self.q_index = 0
        self.turn_count = 0
        self.history_text = ""

        self.session_id = uuid.uuid4().hex[:8]
        self.current_session = {
            "session_id": self.session_id, "candidate": self.candidate,
            "position": position_title,
            "start_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "end_time": "", "is_finished": False, "history": []
        }
        self.save()

    def save(self):
        write_json(SESSIONS_FILE, self.current_session)

    def get_current_question(self):
        return self.questions[self.q_index] if self.q_index < len(self.questions) else None

    def submit_answer(self, user_answer: str) -> tuple[str, bool]:
        q = self.get_current_question()
        if not q:
            return "面试已结束。", True
        self.history_text += f"\n面试官: {q.content}\n候选人: {user_answer}"
        if self.turn_count >= MAX_FOLLOW_UPS:
            ai_reply = "好的，你的想法我基本了解了。因为时间有限，我们看下一个问题。"
            self._record_and_save(q, user_answer, ai_reply, "forced_next")
            return self._finish_turn(ai_reply)
        eval_result = ai_evaluate_turn(q.content, user_answer, self.history_text)
        action = eval_result.get("action", "next_question")
        ai_reply = eval_result.get("reply", "好的。")

        self._record_and_save(q, user_answer, ai_reply, action)
        if action == "clarify":
            return ai_reply, False
        elif action == "next_question":
            return self._finish_turn(ai_reply)
        else:
            self.turn_count += 1
            return ai_reply, False

    def _finish_turn(self, ai_reply):
        self.q_index += 1
        self.turn_count = 0
        is_finished = self.q_index >= len(self.questions)
        if not is_finished:
            next_q = self.get_current_question()
            # 根据模式调整提示语，修复专项题号错位
            if self.mode == "specialized":
                ai_reply += f"\n\n【专项训练 - 第{self.q_index + 1}题】\n{next_q.content}"
            else:
                ai_reply += f"\n\n【下一题：{next_q.category}】\n{next_q.content}"
        return ai_reply, is_finished

    def _record_and_save(self, q, user_answer, ai_reply, action):
        self.current_session["history"].append({
            "round": f"{self.q_index+1}_{self.turn_count}", "category": q.category,
            "question": q.content,
            "reference_answer": q.reference_answer,
            "answer": user_answer,
            "ai_reply": ai_reply, "action": action
        })
        self.save()

    def finish(self):
        self.current_session["is_finished"] = True
        self.current_session["end_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.save()

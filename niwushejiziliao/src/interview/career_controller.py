# src/interview/career_controller.py
import json
from src.llm import generate_llm_text, get_llm
from src.interview.selection import CATEGORIES

class CareerExplorerController:
    def __init__(self, candidate_name="同学"):
        self.candidate = candidate_name
        # 两种模式：聊天模式 / 简历直接导入模式
        self.history_text = "导师: 你好！我是你的 AI 职业规划导师。很多同学不知道自己适合什么岗位，没关系。先说说你目前在学什么专业，或者平时最喜欢捣鼓些什么事情吧？"
        self.resume_text: str | None = None  # 存储导入的简历全文

        self.all_positions = []
        for direction, tracks in CATEGORIES.items():
            for track, positions in tracks.items():
                self.all_positions.extend(positions)
        self.positions_str = "、".join(self.all_positions)

    def get_opening_question(self) -> str:
        return "你好！我是你的 AI 职业规划导师。很多同学不知道自己适合什么岗位，没关系。先说说你目前在学什么专业，或者平时最喜欢捣鼓些什么事情吧？"

    # ==========新增：加载简历文本，跳过对话直接使用简历内容分析==========
    def load_resume(self, text):
        print("[调试] load_resume收到文本：", text[:200])
        # 修复：统一变量名 resume_text，之前写成 resume_content 导致不匹配
        self.resume_text = text

    def submit_answer(self, user_answer: str) -> tuple[str, bool]:
        # 如果已经加载简历，就不再走聊天逻辑
        if self.resume_text is not None:
            return "已识别简历，正在解析...", True

        self.history_text += f"\n学生: {user_answer}"
        prompt = f"""
你是一个经验极其丰富、懂行业懂业务的资深 HR / 业务主管，正在和一位迷茫的学生聊天。
当前的对话历史如下：
{self.history_text}
【评估标准】：
你需要判断是否已经收集到了以下三个维度的足够信息：
1. 他的核心专业背景或硬技能（如：学什么专业、会什么软件、掌握什么语言）。
2. 他具体的实操/项目经验（如：做过什么项目、解决过什么难题）。
3. 他的职业偏好倾向（如：偏技术还是偏业务，喜欢独立还是喜欢沟通）。
【你的任务】：
- 如果这三个维度都已经聊出来了，或者学生明确表示“不想聊了/直接出报告吧”，请将 `is_finished` 设为 `true`，并输出一句专业的总结语。
- 如果学生提问或表示疑惑，请立刻用通俗的例子耐心解释，`is_finished` 设为 `false`。
- 如果信息还不全，请针对缺失的部分继续追问，`is_finished` 设为 false。
请严格输出纯 JSON 格式：
{{
  "is_finished": false,
  "reply": "你直接对候选人说的话"
}}
"""
        res = get_llm(prompt)

        if res and isinstance(res, dict):
            reply = res.get("reply", "好的，请继续说说。")
            is_finished = res.get("is_finished", False)
            self.history_text += f"\n导师: {reply}"
            return reply, is_finished
        else:
            return "抱歉，我刚才走神了。你能再多说说你的项目经历吗？", False

    def generate_match_report(self) -> dict:
        """
        如果有简历，则优先用简历；没有简历使用聊天对话历史
        """
        if self.resume_text is not None:
            source_content = f"【简历全文】\n{self.resume_text}"
        else:
            source_content = f"【对话历史】\n{self.history_text}"

        prompt = f"""
你是专业的求职分析师，不要简单摘抄简历原文，重点做深度分析、推理、评判与规划。
【可用岗位列表】：{self.positions_str}
{source_content}

硬性规则：
1. 禁止单纯复述简历内容，所有文字都要带有分析判断。
2. ability_tags：4~6个，是提炼后的能力标签，不是直接抄简历句子。
3. profile_summary：分析型长文本，结构：
① 综合基础判断；② 优势分析（为什么是优势）；③ 短板/缺口分析（风险点）；④ 适合的工作模式、团队风格；⑤ 整体定位判断。
不要流水账，全部带上你的分析结论。并且对每个条目①，②，③等分行输出
4. matches 岗位分析（最多3个）：
每一条reason必须是分析，分为三块，并且每个条目：匹配分析，差距分析，落地建议分行输出：
- 匹配分析：简历里哪些信息→推导出适配该岗位的原因
- 差距分析：当前缺少什么、短板在哪
- 落地建议：接下来具体学什么、做什么项目、补什么经历
5. score 0~100，基于匹配程度理性打分。
6. 只输出JSON，不要注释、不要markdown、不要额外文字。

输出模板：
{{
  "ability_tags": ["标签1", "标签2", "标签3","标签4","标签5"],
  "profile_summary": "分析内容，包含优势研判、短板研判、适配风格、整体定位，不能复述简历。",
  "matches": [
    {{"position": "岗位名", "score": 88, "reason": "匹配分析+差距分析+落地建议，三段式分析，禁止摘抄原文"}},
    {{"position": "岗位名", "score": 75, "reason": "匹配分析+差距分析+落地建议"}}
  ]
}}
"""
        res = get_llm(prompt)

        if res and isinstance(res, dict) and "matches" in res:
            return res
        else:
            return {
                "ability_tags": ["信息不足"],
                "profile_summary": "当前可分析信息有限，无法开展深度研判。",
                "matches": [{"position": self.all_positions[0] if self.all_positions else "未知", "score": 60, "reason": "保底推荐，缺少足够信息做深度分析"}]
            }

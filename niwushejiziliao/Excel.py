# -*- coding: utf-8 -*-
"""
面试题库 Excel → files/questions/questions.json

用法（在项目根目录执行）：
    python Excel.py
    python Excel.py --input 面试题库_全岗位_20261105_v14.xlsx --output files/questions/questions.json

关键点：
1. 输出路径默认就是 files/questions/questions.json（与 src/interview/question.py 的 DATA_FILE 一致）
2. 反问类题目（"你还有什么问题要问我们吗"等）一律丢弃，不写入 JSON
3. 分类是关键词规则，所有文本先做归一化（去空白/换行/全角符号）再匹配，避免漏判
"""

import argparse
import json
import re
import sys
from collections import OrderedDict
from pathlib import Path

import pandas as pd

# ============================================================
# 路径锚定：Excel.py 放在项目根目录
# ============================================================
ROOT = Path(__file__).resolve().parent
DEFAULT_INPUT = ROOT / "面试题库_全岗位_20261105_v14.xlsx"
DEFAULT_OUTPUT = ROOT / "files" / "questions" / "questions.json"
DROPPED_LOG = ROOT / "files" / "questions" / "_dropped_reflect.txt"

# ============================================================
# 输出分类：7 类（候选人反问环节不放题库）
# ============================================================
CATEGORIES = [
    "自我介绍",
    "自我认知问题",
    "STAR经历深挖题",
    "岗位行业认知题",
    "专业实操题",
    "职业规划&稳定性题",
    "压力思辨题",
]

ANSWER_FIELDS = [
    "参考要点",
    "答题框架",
    "评分维度与权重",
    "优秀回答样例",
    "常见错误/红线",
]

REQUIRED_COLUMNS = ["QID", "题干", "一级大类", "二级岗位", "三级子岗位", "四级技能点", "题型"]


# ============================================================
# 文本归一化 + 反问判定
# ============================================================
_WS_RE = re.compile(r"[\s\u3000\u00a0]+")
_FULL2HALF = str.maketrans("，。？！：；（）【】“”‘’", ",.?!:;()[]\"\"''")


def norm(text: str) -> str:
    """去所有空白字符（含换行、全角空格），全角标点转半角，英文小写"""
    if not text:
        return ""
    s = _WS_RE.sub("", str(text))
    s = s.translate(_FULL2HALF)
    return s.lower()


# 反问环节判定：只要命中任意一条，就丢弃
# 注意：只匹配“候选人向面试官提问”的表述，
#      不能误伤“你对我们公司有什么了解”“业界中间件有什么了解”这类知识考察题
REFLECT_PATTERNS = [
    r"反问",                                        # 反问环节 / 反问：技术栈
    r"(还|有)?(什么|哪些)问题(要|想)(问|提)",          # 你还有什么问题要问我们吗
    r"问题(要|想)问(我们|我|面试官)",                  # 有什么问题要问我
    r"(想|要)问(一下)?(我们|你们|面试官|您|hr)",        # 想问我们 / 想问一下面试官
    r"有什么(想|要)问",                               # 有什么想问的
    r"你(还|有)?(什么|哪些)(想|要)(了解|问)",              # 你有什么想了解的
    r"(要|想)问我(的|吗)",                            # 有什么想要问我的
    r"问我点什么",
    r"^对.{1,12}(想了解|有什么想了解)",                 # 对贝壳想了解什么
]
REFLECT_RE = re.compile("|".join(REFLECT_PATTERNS))


def is_reflect_question(q: str) -> bool:
    """归一化后再判断，避免换行/全角空格/“？”导致漏判"""
    return bool(REFLECT_RE.search(norm(q)))


# ============================================================
# 分类
# ============================================================
PLANNING_SKILLS = {"职业规划", "稳定性", "求职动机", "动机与匹配"}
PLANNING_KEYWORDS = [
    "职业规划", "未来规划", "五年规划", "三年规划", "职业发展",
    "期望薪资", "薪资期望", "其他offer", "offer", "离职",
    "为什么离开", "为什么从上一家", "为什么不留", "base", "城市",
    "接受调剂", "调剂", "接受加班", "加班", "稳定性", "多久能入职",
    "为什么选择我们", "为什么来", "求职动机", "选择这份工作的动机",
    "最想学习", "学习到什么", "户口", "换工作", "换城市",
    "看新的机会", "为什么选择", "为什么想做",
    "选择这个岗位的原因", "选择这个方向的原因", "选择这份工作",
    "为什么觉得自己适合",
]

PRESSURE_INTERVIEW_TYPE = ["行为面", "hr面", "通用面/hr面", "通用面"]

STRONG_STAR = [
    "描述一次", "分享一次", "讲一次", "举例", "经历过",
    "有一次", "印象最深", "最有成就感", "最大成就", "最自豪", "最难忘",
]

PRESSURE_KEYWORDS = [
    "压力", "冲突", "分歧", "被否定", "否定", "难搞", "投诉",
    "危机", "突发", "紧急", "临时", "不被认可", "竞争",
    "意见不一致", "不同意", "被挑战", "反驳", "拒绝",
    "说服", "协调", "怎么处理", "如何应对", "怎么办",
]

PRESSURE_STRONG = [
    "压力大的时候", "缓解压力", "遇到冲突", "产生分歧",
    "意见不一致", "被领导否定", "被同事否定", "难搞的客户",
    "客户投诉", "突发情况", "紧急情况", "和别人竞争", "竞争同一个",
]

SELF_KEYWORDS = [
    "优点", "缺点", "性格", "自我评价", "你怎么看自己",
    "你觉得自己", "最大的优点", "最大的缺点", "自我认知",
    "兴趣爱好", "家庭情况", "哪里人", "学习成绩", "研究方向",
    "核心竞争力", "优势", "劣势", "适合做", "适合这个岗位", "匹配度",
]
BUSINESS_ADVANTAGE = [
    "竞争优势", "核心优势", "产品优势", "平台优势", "品牌优势", "差异化优势",
]

COGNITION_SKILLS = {
    "岗位认知", "岗位理解", "行业理解", "行业认知",
    "行业洞察", "行业敏感度", "能力模型",
}
COGNITION_KEYWORDS = [
    "对岗位的理解", "对行业的理解", "对这个岗位", "对这个行业",
    "岗位理解", "行业理解", "行业趋势", "行业前景", "行业发展",
    "怎么看这个行业", "怎么看这个岗位", "岗位需要具备",
    "岗位需要哪些能力", "岗位的核心", "岗位的定位", "能力模型",
    "需要具备哪些能力", "需要哪些能力", "核心能力", "素质模型",
    "需要些什么样的能力", "应该具备什么特征", "最重要的三个能力",
    "核心价值是什么", "商业模式", "竞争格局", "赛道", "市场地位",
    "未来发展", "了解多少", "还有什么了解", "为什么选择这个行业",
]

TECH_WORDS = [
    "hashmap", "jvm", "mysql", "redis", "tcp", "http", "索引", "线程",
    "算法", "模型", "transformer", "attention", "rag", "lora", "sql",
    "测试", "用例", "接口", "性能", "数仓", "flink", "前端", "vue",
    "react", "js", "闭包", "原型", "事件循环", "缓存", "跨域", "安全",
    "xss", "csrf", "审计", "风控", "量化", "薪酬", "绩效", "招聘",
    "组织", "od", "行政", "活动", "内容", "运营", "增长", "投放",
    "用户", "品牌", "营销", "产品设计", "交互", "视觉", "设计",
    "用户体验", "需求", "数据", "指标", "策略", "规则", "系统",
    "架构", "部署", "运维", "网络", "数据库", "编程", "代码", "开发",
]

SELF_INTRO_WORDS = [
    "自我介绍", "介绍一下你自己", "介绍你自己", "简单介绍自己",
    "自我介绍一下", "介绍一下自己", "简单介绍一下自己",
]


def classify_question(q: str, t: str, s: str) -> str:
    """
    返回 7 类之一，或 '候选人反问环节'（调用方会丢弃）
    注意：入参已经过 norm()，即无空白、半角标点、英文小写
    """
    # 1. 自我介绍
    if "自我介绍" in t or any(k in q for k in SELF_INTRO_WORDS):
        return "自我介绍"

    # 2. 反问环节（丢弃）
    if is_reflect_question(q):
        return "候选人反问环节"

    # 3. 职业规划 & 稳定性
    if s in PLANNING_SKILLS or any(k in q for k in PLANNING_KEYWORDS):
        return "职业规划&稳定性题"

    # 4. 压力思辨
    if "压力面" in t:
        return "压力思辨题"
    if t in PRESSURE_INTERVIEW_TYPE:
        if any(k in q for k in STRONG_STAR):
            return "STAR经历深挖题"
        if any(k in q for k in PRESSURE_KEYWORDS + ["如果"]):
            return "压力思辨题"
        if t == "行为面":
            return "STAR经历深挖题"
    if any(k in q for k in PRESSURE_STRONG):
        return "压力思辨题"

    # 5. STAR 深挖
    if any(k in s for k in ["star", "数据闭环/star", "行为面试", "star方法论"]):
        return "STAR经历深挖题"
    if t == "行为面":
        return "STAR经历深挖题"

    # 6. 自我认知
    if s == "自我认知" or any(k in q for k in SELF_KEYWORDS):
        if not any(k in q for k in BUSINESS_ADVANTAGE):
            return "自我认知问题"

    # 7. 岗位行业认知
    if s in COGNITION_SKILLS or any(k in q for k in COGNITION_KEYWORDS):
        if any(k in q for k in TECH_WORDS) and not any(k in q for k in [
            "岗位", "行业", "公司", "能力", "素质",
            "特征", "核心价值", "商业模式", "竞争格局", "市场地位",
        ]):
            pass  # 纯技术题，落到专业实操
        else:
            return "岗位行业认知题"

    # 8. 兜底
    return "专业实操题"


# ============================================================
# 读取
# ============================================================
def safe_str(row, key) -> str:
    v = row.get(key, "")
    if pd.isna(v):
        return ""
    return str(v).strip()


def load_answer_map(path: Path, sheet_name: str = "参考答案") -> dict:
    df = pd.read_excel(path, sheet_name=sheet_name)
    df.columns = [str(c).strip() for c in df.columns]
    answer_map = {}
    for _, row in df.iterrows():
        qid = safe_str(row, "QID")
        if not qid:
            continue
        answer_map[qid] = {f: safe_str(row, f) for f in ANSWER_FIELDS}
    return answer_map


def format_qa(question: str, answer: dict) -> str:
    if not answer or not any(answer.get(f) for f in ANSWER_FIELDS):
        return f"问题：{question}"
    lines = [f"问题：{question}", "答案："]
    for f in ANSWER_FIELDS:
        v = answer.get(f, "").strip()
        if v:
            lines.append(f"【{f}】{v}")
    return "\n".join(lines)


# ============================================================
# 主流程
# ============================================================
def build_dataset(input_path, output_path, question_sheet="问题主表",
                  answer_sheet="参考答案", dedup=True, dropped_log=DROPPED_LOG):
    input_path, output_path = Path(input_path), Path(output_path)

    if not input_path.exists():
        sys.exit(f"[错误] 找不到题库 Excel：{input_path}")

    answer_map = load_answer_map(input_path, answer_sheet)
    print(f"载入参考答案：{len(answer_map)} 条")

    df = pd.read_excel(input_path, sheet_name=question_sheet)
    df.columns = [str(c).strip() for c in df.columns]

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        sys.exit(f"[错误] 问题主表缺少列：{missing}")

    result = OrderedDict()
    seen = {}

    total = used = skipped = hit_answer = miss_answer = 0
    dropped = []
    cat_counter = {c: 0 for c in CATEGORIES}

    for _, row in df.iterrows():
        total += 1
        qid = safe_str(row, "QID")
        q_raw = safe_str(row, "题干")
        if not qid or not q_raw:
            skipped += 1
            continue

        l1 = safe_str(row, "一级大类")
        l2 = safe_str(row, "二级岗位")
        l3 = safe_str(row, "三级子岗位")
        if not (l1 and l2 and l3):
            skipped += 1
            continue

        s_raw = safe_str(row, "四级技能点")
        t_raw = safe_str(row, "题型")

        q = norm(q_raw)
        s = norm(s_raw)
        t = norm(t_raw)

        category = classify_question(q, t, s)

        # 反问 → 丢弃，并留档方便核对
        if category == "候选人反问环节":
            dropped.append((qid, l1, l2, l3, q_raw))
            skipped += 1
            continue

        ans = answer_map.get(qid)
        if ans and any(ans.get(f) for f in ANSWER_FIELDS):
            hit_answer += 1
        else:
            miss_answer += 1

        if dedup:
            key = (l1, l2, l3, category)
            bucket = seen.setdefault(key, set())
            if q in bucket:
                skipped += 1
                continue
            bucket.add(q)

        result.setdefault(l1, OrderedDict())
        result[l1].setdefault(l2, OrderedDict())
        if l3 not in result[l1][l2]:
            result[l1][l2][l3] = OrderedDict((c, []) for c in CATEGORIES)

        result[l1][l2][l3][category].append(format_qa(q_raw, ans))
        cat_counter[category] += 1
        used += 1

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    # 丢弃清单落盘
    dropped_log.parent.mkdir(parents=True, exist_ok=True)
    with open(dropped_log, "w", encoding="utf-8") as f:
        for qid, l1, l2, l3, q in sorted(dropped):
            f.write(f"{qid}\t{l1}/{l2}/{l3}\t{q}\n")

    size_mb = output_path.stat().st_size / 1024 / 1024

    print("=" * 66)
    print(f"读取总行数        ：{total}")
    print(f"✅ 写入 JSON      ：{used}")
    print(f"❌ 跳过(空值/缺岗位/重复)：{skipped}")
    print(f"🗑️ 丢弃反问类     ：{len(dropped)}  → 清单见 {dropped_log}")
    print(f"✅ 有参考答案     ：{hit_answer}")
    print(f"⚠️ 无参考答案(只留题干)：{miss_answer}")
    print("-" * 66)
    for c in CATEGORIES:
        print(f"   {c:<14}：{cat_counter[c]}")
    print("-" * 66)
    print(f"输出文件          ：{output_path}  ({size_mb:.2f} MB)")
    l1c = len(result)
    l2c = sum(len(v) for v in result.values())
    l3c = sum(len(v2) for v1 in result.values() for v2 in v1.values())
    print(f"层级：一级 {l1c} / 二级 {l2c} / 三级 {l3c}")
    print("=" * 66)

    # 一致性自检：questions.json 的二级 key 是否和 files/categories.json 对齐
    cat_file = ROOT / "files" / "categories.json"
    if cat_file.exists():
        try:
            cats = json.loads(cat_file.read_text(encoding="utf-8"))
            mismatch = []
            for l1, tracks in result.items():
                cat_tracks = set(cats.get(l1, {}).keys())
                if not cat_tracks:
                    mismatch.append(f"  一级[{l1}] 在 categories.json 中不存在")
                    continue
                for l2 in tracks:
                    if l2 not in cat_tracks:
                        mismatch.append(f"  {l1}/{l2} 不在 categories.json 的二级中（该岗位抽不到题）")
                for l2 in cat_tracks:
                    if l2 not in tracks:
                        mismatch.append(f"  {l1}/{l2} 有分类目录但没有题目（该岗位抽不到题）")
            if mismatch:
                print("⚠️ 题库与岗位分类不一致：")
                for m in mismatch:
                    print(m)
            else:
                print("✅ 题库层级与 files/categories.json 完全对齐")
        except Exception as e:
            print(f"⚠️ categories.json 校验失败：{e}")

    return result


def main():
    ap = argparse.ArgumentParser(description="面试题库 Excel → questions.json")
    ap.add_argument("--input", default=str(DEFAULT_INPUT))
    ap.add_argument("--output", default=str(DEFAULT_OUTPUT))
    ap.add_argument("--question-sheet", default="问题主表")
    ap.add_argument("--answer-sheet", default="参考答案")
    ap.add_argument("--no-dedup", action="store_true")
    args = ap.parse_args()

    build_dataset(
        args.input, args.output,
        question_sheet=args.question_sheet,
        answer_sheet=args.answer_sheet,
        dedup=not args.no_dedup,
    )


if __name__ == "__main__":
    main()

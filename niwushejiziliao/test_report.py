# test_report.py
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
REPORT_JSON = PROJECT_ROOT / "files" / "evaluation_report.json"

# 模拟大模型返回的数据
mock_data = {
    "session_id": "abcd1234",
    "candidate": "张三",
    "position": "后端开发工程师",
    "evaluation_date": "2026-11-04 12:00:00",
    "average_score": 72.5,
    "overall_evaluation": {
        "overall_score": 75,
        "overall_summary": "候选人在基础八股文上表现尚可，表达流畅。但在结合实际业务场景、以及应对压力追问时，表现出了明显的经验不足。",
        "main_flaws": [
            "对微服务分布式事务的理解过于理论化",
            "在回答高并发压力题时，没有给出系统性的排查思路"
        ],
        "main_suggestions": [
            "建议在后续准备中，多复盘实际线上问题的排查过程",
            "面试时先讲结论，再分点阐述，最后补充细节"
        ]
    },
    "details": [
        {
            "q_index": "1",
            "category": "自我介绍",
            "question": "请用三分钟简单介绍一下你自己。",
            "score": 85,
            "comment": "表达流畅，逻辑清晰。",
            "flaws": "对项目的核心技术难点描述不够深入。",
            "suggestions": "建议用 STAR 法则重构自我介绍。"
        },
        {
            "q_index": "2",
            "category": "专业实操题",
            "question": "Redis 的缓存击穿、穿透和雪崩分别是什么？怎么解决？",
            "score": 60,
            "comment": "概念回答基本正确，但缺乏实际项目中的应用经验。",
            "flaws": "只背了概念，当被追问在项目中具体用了哪种策略时，回答含糊。",
            "suggestions": "建议结合你以前做过的电商项目，具体说明你当时是如何处理热点 Key 问题的。"
        }
    ]
}

REPORT_JSON.parent.mkdir(parents=True, exist_ok=True)
with open(REPORT_JSON, "w", encoding="utf-8") as f:
    json.dump(mock_data, f, ensure_ascii=False, indent=2)

print(f"假数据已生成：{REPORT_JSON}")

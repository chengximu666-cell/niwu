# src/interview/report.py
import os
import time
import webbrowser
from pathlib import Path
from jinja2 import Environment, FileSystemLoader
from src.utils.file_io import read_json
from src.wrong_book import get_wrong_questions # 引入读取错题

PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_JSON = PROJECT_ROOT / "files" / "evaluation_report.json"
TEMPLATE_DIR = PROJECT_ROOT / "files" / "templates"
OUTPUT_DIR = PROJECT_ROOT / "files" / "reports"

def generate_html_report():
    print("\n[系统] 正在准备生成 HTML 面试报告...")
    if not REPORT_JSON.exists(): return
    data = read_json(REPORT_JSON)
    if not data: return

    details = data.get("details", [])
    q_titles = [f"第{d.get('q_index', i+1)}题\n{d.get('category', '')}" for i, d in enumerate(details)]
    q_scores = [d.get('score', 0) for d in details]

    # 获取所有历史错题
    wrong_questions = get_wrong_questions()

    try:
        env = Environment(loader=FileSystemLoader(str(TEMPLATE_DIR)))
        template = env.get_template("report.html")
        html_content = template.render(
            candidate=data.get("candidate", "未知候选人"), 
            position=data.get("position", "未知岗位"),
            evaluation_date=data.get("evaluation_date", "未知时间"), 
            overall=data.get("overall_evaluation", {}),
            details=details, 
            q_titles=q_titles, 
            q_scores=q_scores,
            wrong_questions=wrong_questions # 将错题传给前端
        )
    except Exception as e:
        print(f"[错误] HTML 渲染失败：{e}")
        return

    try:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        output_file = OUTPUT_DIR / f"report_{int(time.time())}.html"
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(html_content)
        print(f"[成功] 网页报告已生成: {output_file}")
    except Exception as e:
        print(f"[错误] 写入 HTML 失败：{e}")
        return

    try:
        os.startfile(output_file)
    except:
        webbrowser.open(output_file.as_uri())
    return output_file
# pipeline.py
import json
import sys
from pathlib import Path

# 导入你的各个模块
from src.interview.selection import get_directions, get_tracks, get_positions, JobSelection
from src.interview.session import run_mock_interview
from src.interview.evaluator import run_evaluation
from src.utils.file_io import read_json

PROJECT_ROOT = Path(__file__).resolve().parent
REPORT_FILE = PROJECT_ROOT / "files" / "evaluation_report.json"


def select_job_interactive() -> JobSelection:
    """交互式三级选岗管线"""
    print("\n" + "="*45)
    print(" 欢迎使用 AI 模拟面试系统")
    print("="*45)

    # 1. 选大方向
    directions = get_directions()
    print("\n【请选择一级大方向】")
    for i, d in enumerate(directions):
        print(f"  {i + 1}. {d}")
    
    while True:
        try:
            idx = int(input("\n请输入序号: ")) - 1
            if 0 <= idx < len(directions):
                direction = directions[idx]
                break
        except ValueError:
            pass
        print("输入有误，请重新输入。")

    # 2. 选岗位方向
    tracks = get_tracks(direction)
    print(f"\n【请选择 {direction} 下的二级方向岗位】")
    for i, t in enumerate(tracks):
        print(f"  {i + 1}. {t}")
    
    while True:
        try:
            idx = int(input("\n请输入序号: ")) - 1
            if 0 <= idx < len(tracks):
                track = tracks[idx]
                break
        except ValueError:
            pass
        print("输入有误，请重新输入。")

    # 3. 选具体岗位
    positions = get_positions(direction, track)
    print(f"\n【请选择 {track} 下的三级具体岗位】")
    for i, p in enumerate(positions):
        print(f"  {i + 1}. {p}")
    
    while True:
        try:
            idx = int(input("\n请输入序号: ")) - 1
            if 0 <= idx < len(positions):
                position = positions[idx]
                break
        except ValueError:
            pass
        print("输入有误，请重新输入。")

    print(f"\n✅ 岗位选择完成: {direction} -> {track} -> {position}")
    return JobSelection(direction, track, position)


def print_final_report():
    """读取并格式化打印最终报告（之后这里会替换成渲染 HTML）"""
    report = read_json(REPORT_FILE)
    if not report:
        print("未能读取到评估报告。")
        return

    print("\n" + "★"*20 + " 面试综合评估报告 " + "★"*20)
    print(f"候选人: {report.get('candidate')} | 岗位: {report.get('position')}")
    
    overall = report.get("overall_evaluation", {})
    print(f"\n【总体得分】: {overall.get('overall_score', 0)} 分")
    print(f"【综合评价】: {overall.get('overall_summary', '无')}")
    
    print("\n【核心不当之处】:")
    for flaw in overall.get("main_flaws", []):
        print(f"  ❌ {flaw}")
        
    print("\n【核心改正建议】:")
    for sug in overall.get("main_suggestions", []):
        print(f"  💡 {sug}")

    print("\n" + "-"*50)
    print("【单题表现详情】")
    
    for idx, d in enumerate(report.get("details", [])):
        print(f"\n第 {idx+1} 题 [{d.get('category')}]: {d.get('question')}")
        print(f"  得分: {d.get('score')} 分 | 点评: {d.get('comment')}")
        print(f"  ❌ 不当之处: {d.get('flaws')}")
        print(f"  💡 改正建议: {d.get('suggestions')}")
    print("\n" + "★"*56 + "\n")


def main():
    """主流程管线"""
    try:
        # 第一步：选岗
        sel = select_job_interactive()
        
        # 第二步：开始面试
        candidate_name = input("\n请输入你的姓名 (直接回车默认叫张三): ").strip() or "张三"
        run_mock_interview(sel, candidate_name)
        
        # 第三步：评估打分
        print("\n面试环节结束，正在进入 AI 深度评估环节...")
        run_evaluation()
        
        # 第四步：展示报告
        print_final_report()
        
    except KeyboardInterrupt:
        print("\n\n[中断] 用户主动终止了测试。")
        sys.exit(0)
    except Exception as e:
        print(f"\n[报错] 测试流程出现异常: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

# src/wrong_book.py
import json
from pathlib import Path
from src.utils.file_io import read_json, write_json

PROJECT_ROOT = Path(__file__).resolve().parents[1]
WRONG_BOOK_FILE = PROJECT_ROOT / "files" / "wrong_questions.json"
USER_CONFIG_FILE = PROJECT_ROOT / "files" / "user_config.json"

def add_wrong_question(q_data: dict):
    """追加一道错题到 JSON（叠，不覆盖）"""
    current_data = read_json(WRONG_BOOK_FILE)
    if not isinstance(current_data, dict) or "wrong_list" not in current_data:
        current_data = {"wrong_list": []}
        
    current_data["wrong_list"].append(q_data)
    write_json(WRONG_BOOK_FILE, current_data)
    print(f"[错题本] 已成功收录 1 道错题。")

def get_wrong_questions() -> list:
    """获取全部历史错题"""
    data = read_json(WRONG_BOOK_FILE)
    return data.get("wrong_list", []) if data else []

def save_threshold(threshold: int):
    """保存用户设置的错题阈值"""
    write_json(USER_CONFIG_FILE, {"threshold": threshold})

def get_threshold() -> int:
    """获取错题阈值，默认 60"""
    data = read_json(USER_CONFIG_FILE)
    return data.get("threshold", 60) if data else 60
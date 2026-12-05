# src/interview/selection.py
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional
from src.utils.file_io import read_json

PROJECT_ROOT = Path(__file__).resolve().parents[2]
FILES_DIR = PROJECT_ROOT / "files"
DATA_FILE = FILES_DIR / "categories.json"

CATEGORIES: Dict[str, Dict[str, Dict[str, List[str]]]] = read_json(DATA_FILE)
if not CATEGORIES:
    raise RuntimeError(f"岗位分类数据为空,请检查 {DATA_FILE}")

@dataclass
class JobSelection:
    direction: str
    track: str
    position: str

def get_directions() -> List[str]:
    return list(CATEGORIES.keys())

def get_tracks(direction: str) -> List[str]:
    return list(CATEGORIES.get(direction, {}).keys())

def get_positions(direction: str, track: str) -> List[str]:
    return list(CATEGORIES.get(direction, {}).get(track, {}).keys())

@dataclass
class SelectionState:
    direction: Optional[str] = None
    track: Optional[str] = None
    position: Optional[str] = None

    def select_direction(self, direction: str) -> None:
        if direction not in CATEGORIES:
            raise ValueError(f"未知大方向: {direction}")
        self.direction = direction
        self.track = None
        self.position = None

    def select_track(self, track: str) -> None:
        if track not in get_tracks(self.direction or ""):
            raise ValueError(f"大方向 {self.direction} 下没有 {track}")
        self.track = track
        self.position = None

    def select_position(self, position: str) -> None:
        if position not in get_positions(self.direction or "", self.track or ""):
            raise ValueError(f"没有该具体岗位: {position}")
        self.position = position

    @property
    def complete(self) -> bool:
        return bool(self.direction and self.track and self.position)

    def to_selection(self) -> JobSelection:
        if not self.complete:
            raise ValueError("三级未选齐,不能开始面试")
        return JobSelection(self.direction, self.track, self.position)

def get_skills(sel: JobSelection) -> List[str]:
    return CATEGORIES.get(sel.direction, {}).get(sel.track, {}).get(sel.position, [])
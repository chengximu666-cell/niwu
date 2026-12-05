# 文件的读取与写入，要求路径为相对路径，数据为结构化数据
# ->：函数返回值标注（类型提示）
# Union：代表「可以是多种类型其中一种」
import json
from pathlib import Path


#自定义异常，声明错误类型
class FileNotOpenError(Exception):
    """文件操作异常！"""
    pass

#文件写入
def write_json(file_path: Path, structured_data: dict) -> None:
    file_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        #缩进2行+保留中文
        with open(file_path, "w", encoding="UTF-8") as f:
            json.dump(structured_data, f, ensure_ascii=False, indent=2)
    except IOError as e:
        raise FileNotOpenError(f"写入文件失败 {file_path}") from e


#文件读取（修复增强版）
def read_json(file_path: Path) -> dict:
    #若文件没有就返回空字典
    if not file_path.is_file():
        print(f"[警告] JSON文件不存在: {file_path.resolve()}")
        return {}

    try:
        with open(file_path, "r", encoding="UTF-8") as f:
            raw_text = f.read()
            # 打印文件前300字符，方便调试非法内容
            return json.loads(raw_text)
    except json.JSONDecodeError as e:
        print(f"[严重警告] JSON文件格式解析失败 {file_path.resolve()}, 错误信息: {str(e)}")
        print(f"[调试] 文件开头内容:\n{raw_text[:300]}")
        # 文件损坏、空白、格式错误 → 视作空数据
        return {}
    except IOError as e:
        raise FileNotOpenError(f"读取文件失败 {file_path}") from e
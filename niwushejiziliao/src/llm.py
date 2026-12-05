import json

from src.utils.api_request import _base_post, ApiTimeoutError, ApiHttpError, ApiConnectError, ApiUnknownError
from src.base import Base

#发prompt，返回文本

# 1. 自定义结果载体：统一存储该模型返回的数据
class LlmResult:
    def __init__(self, content: str):
        self.content = content

# 2. 对外暴露调用函数，给pipeline使用
def generate_llm_text(prompt: str) -> LlmResult:
    # 参数简单校验
    if not prompt.strip():
        raise ValueError("提示词不能为空")

    # 读取config中当前模型配置
    config = Base.get_config()["llm"]

    # 拼接当前模型专属请求头
    headers = {
        "Content-Type": "application/json"
    }
    if config["api_key"].strip():
        headers["Authorization"] = f"Bearer {config['api_key']}"

    # 判断接口类型：根据api_url区分火山方舟responses接口
    if "ark.cn-beijing.volces.com/api/v3/responses" in config["api_url"]:
        # ====== 火山方舟 Ark responses 格式 ======
        payload = {
            "model": config["model_name"],
            "input": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "input_text",
                            "text": prompt
                        }
                    ]
                }
            ],
            "thinking": {"type": "disabled"} # 关闭深度思考，不再返回reasoning块（可选强烈推荐）
        }
    else:
        # ====== 原有通用OpenAI/Ollama格式（保留不动） ======
        payload = {
            "model": config["model_name"],
            "messages": [
                {"role": "user", "content": prompt}
            ]
        }

    # 调用底层post
    raw_response = _base_post(
        url=config["api_url"],
        headers=headers,
        json_data=payload
        # timeout=90  如果_base_post支持，可以打开此行
    )

    # 调试：打印原始返回，出现报错优先看这里！
    print(f"【LLM原始返回】{raw_response}")

    res_text = ""
    # 解析返回（同样双分支处理返回结构，使用安全.get()）
    if "choices" in raw_response:
        # OpenAI / Ollama /api/chat
        choice = raw_response["choices"][0]
        msg = choice.get("message", {})
        res_text = msg.get("content", "")
    elif "message" in raw_response:
        # Ollama generate简易接口
        msg = raw_response["message"]
        res_text = msg.get("content", "")
    elif "output" in raw_response:
        # 火山Ark responses：遍历output数组，只取type=="message"正式回答
        output_list = raw_response.get("output", [])
        for item in output_list:
            if item.get("type") == "message":
                content_arr = item.get("content", [])
                if content_arr:
                    res_text = content_arr[0].get("text", "")
                break

    if not res_text:
        raise ApiUnknownError(f"模型返回数据无法识别或文本为空，原始数据：{raw_response}")

    return LlmResult(content=res_text)


#获取设定的llm结构化数据
def get_llm(prompt:str)->dict|None:

    # 强制约束大模型输出格式【加强版本】
    system_constraint = """
任务要求：只输出纯净JSON，绝对不能增加任何解释、前言、思考、章节正文。
禁止markdown、禁止```json标记、禁止多余换行注释。
输出结果严格满足json.loads()直接解析成功，不要尾随逗号。
"""
    #拼接完整提示词
    full_prompt = f"{system_constraint}\n【任务】{prompt}"

    try:
        llm_result:LlmResult = generate_llm_text(prompt = full_prompt)
        raw_text = llm_result.content.strip()
        print(f"【结构化接口原始输出】\n{raw_text}")

        #防不存在
        if not raw_text:
            print("LLM返回为空")
            return None

        #清洗兜底
        # 1.移除代码块标记
        if raw_text.startswith("```json"):
            raw_text = raw_text.removeprefix("```json").removesuffix("```").strip()
        # 2. 尝试截取第一个{ 和最后一个}，过滤前后多余文字【关键新增】
        start_idx = raw_text.find("{")
        end_idx = raw_text.rfind("}")
        if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
            raw_text = raw_text[start_idx:end_idx+1]
        raw_text = raw_text.strip()

        #转json到python字典
        character_dict = json.loads(raw_text)
        return character_dict

    except json.JSONDecodeError as err:
        print(f"LLM返回文本无法解析为JSON:{err}")
        print("清洗后的文本：", raw_text)
        return None
    except Exception as e:
        print(f"LLM未知错误:{e}")
        return None
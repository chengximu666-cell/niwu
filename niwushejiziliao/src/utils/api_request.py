#LLM，文生图，文生音频，图生视频的api接口

import requests


# 自定义API异常，给上层区分错误类型
class ApiTimeoutError(Exception):
    """请求超时"""
    pass

class ApiHttpError(Exception):
    """接口4xx/5xx错误"""
    pass

class ApiConnectError(Exception):
    """网络连不上"""
    pass

class ApiUnknownError(Exception):
    """其他未知请求异常"""
    pass

#请求发送
def _base_post(url:str,headers:dict,json_data:dict,timeout:int = 240):
    try:
        #发送请求
        resp = requests.post(url,headers = headers, json = json_data, timeout = timeout)

        #自动抛出状态码
        resp.raise_for_status()

        #以json返回
        return resp.json()

    #几种异常设置
    except requests.exceptions.Timeout:
        raise ApiTimeoutError(f"触发超时限制：{timeout}s")
    except requests.exceptions.HTTPError:
        raise ApiHttpError(f"接口返回错误码：{resp.status_code},返回内容：{resp.text}")
    except requests.exceptions.ConnectionError:
        raise ApiConnectError(f"网络连接失败，无法访问")
    except Exception as e:
        raise ApiUnknownError(f"未知错误：{str(e)}")



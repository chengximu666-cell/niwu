#全局程序保障
import yaml
import os

_GLOBAL_CFG = None  #全局单一配置

class Base:

    #==========================================yaml单例==========================================================
    #调用yaml时：
    #from src.base import Base
    #self.cfg["key1"]["key2"]

    def __init__(self):
        #实例自动加载配置
        self.cfg = Base.get_config()

    @staticmethod
    def get_config():
        global _GLOBAL_CFG

        #若发现单例存在就直接返回单例用已有单例
        if _GLOBAL_CFG is not None:
            return _GLOBAL_CFG

        yaml_path = "./config.yaml"
        #异常主动抛出——当没有根目录的yaml文件
        if not os.path.exists(yaml_path):
            raise FileNotFoundError("根目录缺少config.yaml")

        #yaml给全局配置_GLOBAL_CFG
        with open(yaml_path,"r",encoding="utf-8")as f:
            _GLOBAL_CFG = yaml.safe_load(f)
        return _GLOBAL_CFG




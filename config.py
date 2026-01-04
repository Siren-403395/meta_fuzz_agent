"""
配置文件：定义系统参数和LLM配置
"""
import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

class Config:
    """系统配置类"""
    
    # LLM配置
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "openai")  # openai, anthropic
    LLM_MODEL: str = os.getenv("LLM_MODEL", "gpt-4-turbo-preview")
    API_KEY: Optional[str] = os.getenv("API_KEY")
    
    # 工作目录
    WORK_DIR: Path = Path("./workspace")
    OUTPUT_DIR: Path = Path("./output")
    
    # Fuzzer配置
    SUPPORTED_FUZZERS = ["afl", "aflplusplus"]
    
    # Agent配置
    MAX_SEARCH_ITERATIONS: int = 10
    MAX_PATCH_ATTEMPTS: int = 3
    CONTEXT_WINDOW_SIZE: int = 16000
    
    # 策略知识库配置
    STRATEGY_DB_PATH: Path = Path("./strategy/knowledge_base.json")
    
    @classmethod
    def init_directories(cls):
        """初始化必要的目录"""
        cls.WORK_DIR.mkdir(exist_ok=True)
        cls.OUTPUT_DIR.mkdir(exist_ok=True)


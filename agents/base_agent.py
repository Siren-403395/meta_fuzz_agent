"""
基础Agent类：提供所有Agent的通用接口和LLM调用功能
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
import json
import os

class BaseAgent(ABC):
    """所有Agent的基类"""
    
    def __init__(self, name: str, config: Dict[str, Any]):
        """
        初始化Agent
        
        Args:
            name: Agent名称
            config: 配置字典，包含LLM相关配置
        """
        self.name = name
        self.config = config
        self.llm_provider = config.get("llm_provider", "openai")
        self.llm_model = config.get("llm_model", "gpt-4-turbo-preview")
        self.api_key = config.get("api_key") or os.getenv("API_KEY")
        
    @abstractmethod
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行Agent的主要任务
        
        Args:
            context: 上下文信息字典
            
        Returns:
            执行结果字典
        """
        pass
    
    def call_llm(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        调用LLM API
        
        Args:
            prompt: 用户提示
            system_prompt: 系统提示（可选）
            
        Returns:
            LLM返回的文本
        """
        if self.llm_provider == "openai":
            return self._call_openai(prompt, system_prompt)
        elif self.llm_provider == "anthropic":
            return self._call_anthropic(prompt, system_prompt)
        else:
            raise ValueError(f"Unsupported LLM provider: {self.llm_provider}")
    
    def _call_openai(self, prompt: str, system_prompt: Optional[str]) -> str:
        """调用OpenAI API"""
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.api_key)
            
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            response = client.chat.completions.create(
                model=self.llm_model,
                messages=messages,
                temperature=0.7
            )
            return response.choices[0].message.content
        except ImportError:
            raise ImportError("openai package not installed. Run: pip install openai")
        except Exception as e:
            return f"[LLM Error: {str(e)}]"
    
    def _call_anthropic(self, prompt: str, system_prompt: Optional[str]) -> str:
        """调用Anthropic API"""
        try:
            from anthropic import Anthropic
            client = Anthropic(api_key=self.api_key)
            
            system_msg = system_prompt or ""
            response = client.messages.create(
                model=self.llm_model,
                max_tokens=4096,
                system=system_msg,
                messages=[{"role": "user", "content": prompt}]
            )
            return response.content[0].text
        except ImportError:
            raise ImportError("anthropic package not installed. Run: pip install anthropic")
        except Exception as e:
            return f"[LLM Error: {str(e)}]"
    
    def parse_json_response(self, response: str) -> Dict[str, Any]:
        """
        从LLM响应中解析JSON
        
        Args:
            response: LLM返回的文本
            
        Returns:
            解析后的JSON字典
        """
        # 尝试提取JSON代码块
        if "```json" in response:
            start = response.find("```json") + 7
            end = response.find("```", start)
            json_str = response[start:end].strip()
        elif "```" in response:
            start = response.find("```") + 3
            end = response.find("```", start)
            json_str = response[start:end].strip()
        else:
            json_str = response.strip()
        
        try:
            return json.loads(json_str)
        except json.JSONDecodeError:
            # 如果解析失败，返回原始文本包装在字典中
            return {"raw_response": response}


"""
Analyzer Agent: 分析待测程序特征，提取关键信息用于优化决策
"""
from typing import Dict, Any, List
from .base_agent import BaseAgent

class AnalyzerAgent(BaseAgent):
    """程序分析Agent：理解程序特征，识别优化瓶颈"""
    
    SYSTEM_PROMPT = """你是一个专业的程序分析专家，擅长分析C/C++程序的特性，识别fuzzing优化的关键信息。
你的任务是：
1. 分析程序的结构特征（函数调用图、控制流复杂度）
2. 识别输入处理模式（文件格式解析、网络协议等）
3. 检测潜在的性能瓶颈（深层嵌套、复杂循环）
4. 提取Magic bytes、校验和等关键特征
5. 评估程序的fuzzing友好性

请以结构化的方式输出分析结果。"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__("Analyzer", config)
    
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行程序分析
        
        Args:
            context: 包含程序源码路径、静态分析结果等
            
        Returns:
            分析结果，包含特征向量和优化建议
        """
        source_code = context.get("source_code", "")
        source_path = context.get("source_path", "")
        static_features = context.get("static_features", {})
        
        prompt = self._build_analysis_prompt(source_code, source_path, static_features)
        
        response = self.call_llm(prompt, self.SYSTEM_PROMPT)
        analysis_result = self.parse_json_response(response)
        
        # 如果解析失败，使用原始响应
        if "raw_response" in analysis_result:
            analysis_result = {
                "analysis": analysis_result["raw_response"],
                "features": self._extract_features_from_text(response),
                "bottlenecks": []
            }
        
        return {
            "status": "success",
            "analysis": analysis_result,
            "features": analysis_result.get("features", {}),
            "bottlenecks": analysis_result.get("bottlenecks", []),
            "optimization_hints": analysis_result.get("optimization_hints", [])
        }
    
    def _build_analysis_prompt(self, source_code: str, source_path: str, 
                              static_features: Dict[str, Any]) -> str:
        """构建分析提示词"""
        prompt = f"""分析以下程序的特征，识别fuzzing优化的关键信息：

程序路径: {source_path}

静态分析结果:
{self._format_static_features(static_features)}

程序源码（前2000字符）:
{source_code[:2000]}

请以JSON格式返回分析结果，包含以下字段：
{{
    "features": {{
        "complexity": "高/中/低",
        "input_type": "文件格式/网络协议/命令行参数",
        "has_magic_bytes": true/false,
        "has_checksum": true/false,
        "control_flow_depth": 数字,
        "function_count": 数字
    }},
    "bottlenecks": [
        {{"type": "瓶颈类型", "location": "位置", "description": "描述"}}
    ],
    "optimization_hints": [
        "优化建议1", "优化建议2"
    ],
    "analysis": "详细分析文本"
}}"""
        return prompt
    
    def _format_static_features(self, features: Dict[str, Any]) -> str:
        """格式化静态特征输出"""
        if not features:
            return "暂无静态分析数据"
        
        lines = []
        for key, value in features.items():
            lines.append(f"  {key}: {value}")
        return "\n".join(lines)
    
    def _extract_features_from_text(self, text: str) -> Dict[str, Any]:
        """从文本中提取特征（备用方法）"""
        # 简单的关键词提取
        features = {
            "complexity": "中",
            "input_type": "未知",
            "has_magic_bytes": "magic" in text.lower() or "signature" in text.lower(),
            "has_checksum": "checksum" in text.lower() or "crc" in text.lower(),
            "control_flow_depth": 3,
            "function_count": text.count("function") + text.count("int main")
        }
        return features


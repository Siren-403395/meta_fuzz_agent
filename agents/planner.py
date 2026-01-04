"""
Planner Agent: 基于分析结果制定优化策略计划
"""
from typing import Dict, Any, List
from .base_agent import BaseAgent

class PlannerAgent(BaseAgent):
    """规划Agent：基于程序特征制定优化策略计划"""
    
    SYSTEM_PROMPT = """你是一个fuzzing优化策略专家，熟悉各种fuzzing优化技术：
- DARWIN: 自适应变异调度
- WAFLGO: 基于路径引导的定向测试
- G²FUZZ: 语法引导输入生成
- Bandit优化: 基于多臂老虎机的变异选择
- 能量调度: 基于路径复杂度的能量分配

你的任务是根据程序分析结果，选择最合适的优化策略组合，并制定详细的实施计划。"""
    
    # 策略知识库（简化版）
    STRATEGIES = {
        "darwin": {
            "name": "自适应变异调度",
            "description": "根据变异效果动态调整变异操作的概率分布",
            "suitable_for": ["复杂控制流", "多分支程序"],
            "location": "afl-fuzz.c: mutate()"
        },
        "waflgo": {
            "name": "路径引导定向测试",
            "description": "引导fuzzer优先覆盖关键代码路径",
            "suitable_for": ["有明确目标函数", "需要深度测试"],
            "location": "afl-fuzz.c: calculate_score()"
        },
        "grammar": {
            "name": "语法引导生成",
            "description": "使用语法规则生成结构化输入",
            "suitable_for": ["文件格式解析", "协议处理", "有magic bytes"],
            "location": "afl-fuzz.c: common_fuzz_stuff()"
        },
        "energy": {
            "name": "智能能量调度",
            "description": "根据路径复杂度分配测试能量",
            "suitable_for": ["路径复杂度差异大", "需要平衡探索与利用"],
            "location": "afl-fuzz.c: calculate_score()"
        }
    }
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__("Planner", config)
    
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        制定优化计划
        
        Args:
            context: 包含分析结果、fuzzer类型等
            
        Returns:
            优化计划，包含策略选择、实施步骤、预期收益
        """
        analysis_result = context.get("analysis_result", {})
        fuzzer_type = context.get("fuzzer_type", "aflplusplus")
        features = analysis_result.get("features", {})
        bottlenecks = analysis_result.get("bottlenecks", [])
        
        prompt = self._build_planning_prompt(features, bottlenecks, fuzzer_type)
        response = self.call_llm(prompt, self.SYSTEM_PROMPT)
        plan = self.parse_json_response(response)
        
        # 如果解析失败，使用默认策略
        if "raw_response" in plan:
            plan = self._generate_default_plan(features, bottlenecks)
        
        return {
            "status": "success",
            "selected_strategies": plan.get("strategies", []),
            "implementation_steps": plan.get("steps", []),
            "expected_benefits": plan.get("expected_benefits", []),
            "rationale": plan.get("rationale", "")
        }
    
    def _build_planning_prompt(self, features: Dict[str, Any], 
                              bottlenecks: List[Dict[str, Any]], 
                              fuzzer_type: str) -> str:
        """构建规划提示词"""
        strategies_info = "\n".join([
            f"- {key}: {info['name']} - {info['description']} (适用于: {', '.join(info['suitable_for'])})"
            for key, info in self.STRATEGIES.items()
        ])
        
        prompt = f"""基于以下程序分析结果，制定fuzzing优化策略计划：

目标Fuzzer: {fuzzer_type}

程序特征:
{self._format_features(features)}

识别瓶颈:
{self._format_bottlenecks(bottlenecks)}

可选策略:
{strategies_info}

请以JSON格式返回优化计划：
{{
    "strategies": [
        {{
            "name": "策略名称",
            "type": "策略类型(darwin/waflgo/grammar/energy)",
            "priority": 优先级(1-5),
            "location": "修改位置",
            "description": "实施描述"
        }}
    ],
    "steps": [
        {{"step": 1, "action": "操作描述", "file": "文件路径", "function": "函数名"}}
    ],
    "expected_benefits": [
        "预期收益1", "预期收益2"
    ],
    "rationale": "策略选择理由"
}}"""
        return prompt
    
    def _format_features(self, features: Dict[str, Any]) -> str:
        """格式化特征"""
        lines = []
        for key, value in features.items():
            lines.append(f"  {key}: {value}")
        return "\n".join(lines)
    
    def _format_bottlenecks(self, bottlenecks: List[Dict[str, Any]]) -> str:
        """格式化瓶颈信息"""
        if not bottlenecks:
            return "  无明确瓶颈"
        lines = []
        for i, bottleneck in enumerate(bottlenecks, 1):
            lines.append(f"  {i}. {bottleneck.get('type', '未知')}: {bottleneck.get('description', '')}")
        return "\n".join(lines)
    
    def _generate_default_plan(self, features: Dict[str, Any], 
                              bottlenecks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """生成默认优化计划（备用方法）"""
        strategies = []
        
        # 基于特征选择策略
        if features.get("has_magic_bytes"):
            strategies.append({
                "name": "语法引导生成",
                "type": "grammar",
                "priority": 5,
                "location": "afl-fuzz.c",
                "description": "添加语法规则以生成有效的文件头"
            })
        
        if features.get("complexity") == "高":
            strategies.append({
                "name": "自适应变异调度",
                "type": "darwin",
                "priority": 4,
                "location": "afl-fuzz.c:mutate()",
                "description": "优化变异操作的概率分布"
            })
        
        return {
            "strategies": strategies,
            "steps": [
                {"step": 1, "action": "分析当前fuzzer代码结构", "file": "afl-fuzz.c", "function": "main"},
                {"step": 2, "action": "定位关键函数", "file": "afl-fuzz.c", "function": "mutate"},
                {"step": 3, "action": "实施策略修改", "file": "afl-fuzz.c", "function": "相关函数"}
            ],
            "expected_benefits": ["提高覆盖率", "更快发现漏洞"],
            "rationale": "基于程序特征选择优化策略"
        }


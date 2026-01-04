"""
Coder Agent: 基于优化计划生成具体的代码补丁
"""
from typing import Dict, Any, List, Optional
from .base_agent import BaseAgent

class CoderAgent(BaseAgent):
    """编码Agent：生成fuzzer源码修改补丁"""
    
    SYSTEM_PROMPT = """你是一个C语言编程专家，擅长修改和优化fuzzing工具源码。
你的任务是根据优化计划，生成符合C语言规范的代码补丁（git diff格式）。

要求：
1. 代码必须编译通过
2. 保持原有代码风格
3. 添加必要的注释
4. 确保修改的安全性和正确性
5. 输出标准的git diff格式"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__("Coder", config)
    
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        生成代码补丁
        
        Args:
            context: 包含优化计划、fuzzer源码等
            
        Returns:
            生成的补丁代码
        """
        plan = context.get("optimization_plan", {})
        fuzzer_code = context.get("fuzzer_code", "")
        fuzzer_path = context.get("fuzzer_path", "afl-fuzz.c")
        strategies = plan.get("selected_strategies", [])
        
        prompt = self._build_coding_prompt(strategies, fuzzer_code, fuzzer_path, plan)
        response = self.call_llm(prompt, self.SYSTEM_PROMPT)
        
        # 提取补丁代码
        patch = self._extract_patch(response)
        
        return {
            "status": "success",
            "patch": patch,
            "raw_response": response,
            "modified_files": self._extract_modified_files(patch)
        }
    
    def _build_coding_prompt(self, strategies: List[Dict[str, Any]], 
                            fuzzer_code: str, fuzzer_path: str,
                            plan: Dict[str, Any]) -> str:
        """构建编码提示词"""
        strategies_text = "\n".join([
            f"- {s['name']} ({s['type']}): {s.get('description', '')} [位置: {s.get('location', 'unknown')}]"
            for s in strategies
        ])
        
        steps_text = "\n".join([
            f"{s['step']}. {s['action']} - {s.get('file', '')}:{s.get('function', '')}"
            for s in plan.get("steps", [])
        ])
        
        prompt = f"""根据以下优化计划生成C代码补丁：

目标文件: {fuzzer_path}

优化策略:
{strategies_text}

实施步骤:
{steps_text}

策略理由: {plan.get('rationale', '')}

相关源代码（关键部分，前3000字符）:
{fuzzer_code[:3000]}

请生成git diff格式的补丁代码，包含：
1. 必要的头文件包含（如果添加了新功能）
2. 新的辅助函数（如果策略需要）
3. 对现有函数的修改
4. 清晰的注释说明修改目的

输出格式要求：
```diff
--- a/{fuzzer_path}
+++ b/{fuzzer_path}
@@ -行号,行数 +行号,行数 @@
 代码上下文
-删除的代码
+添加的代码
 更多上下文
```

请直接输出补丁代码，不要包含其他解释文本。"""
        return prompt
    
    def _extract_patch(self, response: str) -> str:
        """从响应中提取补丁代码"""
        # 查找diff代码块
        if "```diff" in response:
            start = response.find("```diff") + 7
            end = response.find("```", start)
            return response[start:end].strip()
        elif "```" in response:
            # 尝试查找包含diff的代码块
            start = response.find("```")
            if start != -1:
                start += 3
                end = response.find("```", start)
                if end != -1:
                    patch = response[start:end].strip()
                    # 检查是否是diff格式
                    if patch.startswith("---") or patch.startswith("diff --git"):
                        return patch
        
        # 如果没有找到代码块，检查整个响应是否像diff
        if response.strip().startswith("---") or response.strip().startswith("diff"):
            return response.strip()
        
        # 否则返回原始响应（可能需要后续处理）
        return response.strip()
    
    def _extract_modified_files(self, patch: str) -> List[str]:
        """从补丁中提取修改的文件列表"""
        files = []
        lines = patch.split("\n")
        
        for line in lines:
            if line.startswith("--- a/") or line.startswith("+++ b/"):
                file_path = line.split("/", 1)[1] if "/" in line else line
                if file_path not in files:
                    files.append(file_path)
            elif line.startswith("diff --git"):
                parts = line.split()
                if len(parts) >= 3:
                    file_path = parts[2].replace("a/", "")
                    if file_path not in files:
                        files.append(file_path)
        
        return files


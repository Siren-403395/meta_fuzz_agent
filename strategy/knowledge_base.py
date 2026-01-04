"""
策略知识库：存储和管理fuzzing优化策略知识
"""
from typing import Dict, Any, List, Optional
from pathlib import Path
import json

class StrategyKnowledgeBase:
    """策略知识库：管理优化策略知识"""
    
    DEFAULT_STRATEGIES = {
        "darwin": {
            "name": "自适应变异调度 (DARWIN)",
            "type": "mutation_scheduling",
            "description": "根据变异效果动态调整变异操作的概率分布，采用进化算法优化变异策略",
            "suitable_for": ["复杂控制流", "多分支程序", "需要平衡探索与利用"],
            "keywords": ["mutation", "scheduling", "evolution", "probability"],
            "implementation_hints": [
                "修改afl-fuzz.c中的mutate()函数",
                "添加变异效果跟踪机制",
                "实现概率分布动态调整算法"
            ],
            "references": ["DARWIN: Survival of the Fittest Fuzzing Mutators. NDSS 2023"]
        },
        "waflgo": {
            "name": "路径引导定向测试 (WAFLGO)",
            "type": "directed_fuzzing",
            "description": "基于关键代码路径引导fuzzer优先覆盖目标区域",
            "suitable_for": ["有明确目标函数", "需要深度测试", "定向漏洞挖掘"],
            "keywords": ["directed", "path", "guidance", "target"],
            "implementation_hints": [
                "修改calculate_score()函数",
                "添加距离计算机制",
                "调整种子选择优先级"
            ],
            "references": ["WAFLGO: Critical-Code Guided Directed Greybox Fuzzing. USENIX Security 2024"]
        },
        "grammar": {
            "name": "语法引导生成 (G²FUZZ)",
            "type": "input_generation",
            "description": "使用语法规则生成结构化输入，特别适用于文件格式解析程序",
            "suitable_for": ["文件格式解析", "协议处理", "有magic bytes", "结构化输入"],
            "keywords": ["grammar", "syntax", "structured", "generation"],
            "implementation_hints": [
                "添加语法规则定义",
                "修改输入生成逻辑",
                "集成LLM生成器（可选）"
            ],
            "references": ["G²FUZZ: Grammar-Guided Fuzzing via LLM-Generated Input Generators. USENIX Security 2025"]
        },
        "energy": {
            "name": "智能能量调度",
            "type": "energy_scheduling",
            "description": "根据路径复杂度和历史表现分配测试能量",
            "suitable_for": ["路径复杂度差异大", "需要平衡探索与利用", "长期fuzzing"],
            "keywords": ["energy", "allocation", "scheduling", "priority"],
            "implementation_hints": [
                "修改calculate_score()函数",
                "实现能量分配算法",
                "跟踪路径执行统计"
            ],
            "references": ["Various energy-aware fuzzing works"]
        },
        "bandit": {
            "name": "多臂老虎机优化 (SLOPT)",
            "type": "bandit_optimization",
            "description": "使用多臂老虎机算法优化变异操作选择",
            "suitable_for": ["需要自适应学习", "多变异策略", "长期运行"],
            "keywords": ["bandit", "multi-armed", "optimization", "adaptive"],
            "implementation_hints": [
                "实现bandit算法",
                "跟踪变异操作效果",
                "动态调整选择策略"
            ],
            "references": ["SLOPT: Bandit Optimization Framework for Mutation-Based Fuzzing. 2022"]
        }
    }
    
    def __init__(self, db_path: Optional[Path] = None):
        """
        初始化策略知识库
        
        Args:
            db_path: 知识库文件路径（JSON格式）
        """
        self.db_path = db_path or Path("./strategy/knowledge_base.json")
        self.strategies = self._load_strategies()
    
    def _load_strategies(self) -> Dict[str, Any]:
        """加载策略数据"""
        if self.db_path.exists():
            try:
                with open(self.db_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass
        
        # 使用默认策略
        return self.DEFAULT_STRATEGIES.copy()
    
    def save_strategies(self):
        """保存策略数据到文件"""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.db_path, 'w', encoding='utf-8') as f:
            json.dump(self.strategies, f, indent=2, ensure_ascii=False)
    
    def get_strategy(self, strategy_id: str) -> Optional[Dict[str, Any]]:
        """获取指定策略信息"""
        return self.strategies.get(strategy_id)
    
    def search_strategies(self, query: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        根据查询条件搜索策略
        
        Args:
            query: 查询条件，如 {"keywords": ["grammar"], "suitable_for": ["文件格式"]}
            
        Returns:
            匹配的策略列表
        """
        results = []
        
        for strategy_id, strategy in self.strategies.items():
            match = True
            
            # 关键词匹配
            if "keywords" in query:
                query_keywords = [k.lower() for k in query["keywords"]]
                strategy_keywords = [k.lower() for k in strategy.get("keywords", [])]
                if not any(k in " ".join(strategy_keywords) for k in query_keywords):
                    match = False
            
            # 适用场景匹配
            if "suitable_for" in query:
                query_scenarios = [s.lower() for s in query["suitable_for"]]
                strategy_scenarios = [s.lower() for s in strategy.get("suitable_for", [])]
                if not any(s in " ".join(strategy_scenarios) for s in query_scenarios):
                    match = False
            
            # 类型匹配
            if "type" in query:
                if strategy.get("type") != query["type"]:
                    match = False
            
            if match:
                results.append({
                    "id": strategy_id,
                    **strategy
                })
        
        return results
    
    def add_strategy(self, strategy_id: str, strategy_info: Dict[str, Any]):
        """添加新策略到知识库"""
        self.strategies[strategy_id] = strategy_info
        self.save_strategies()
    
    def get_all_strategies(self) -> Dict[str, Any]:
        """获取所有策略"""
        return self.strategies.copy()


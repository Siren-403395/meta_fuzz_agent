"""
MetaFuzz-LM 主控制流程
实现"理解-决策-优化-验证"的完整优化循环
"""
import argparse
import sys
from pathlib import Path
from typing import Dict, Any, Optional
import json

# 导入配置和模块
from config import Config
from agents import AnalyzerAgent, PlannerAgent, CoderAgent
from analysis import FeatureExtractor
from strategy import StrategyKnowledgeBase
from patch import PatchValidator

class MetaFuzzController:
    """MetaFuzzing优化系统主控制器"""
    
    def __init__(self, config: Config):
        """
        初始化控制器
        
        Args:
            config: 系统配置
        """
        self.config = config
        Config.init_directories()
        
        # 初始化组件
        agent_config = {
            "llm_provider": config.LLM_PROVIDER,
            "llm_model": config.LLM_MODEL,
            "api_key": config.API_KEY
        }
        
        self.analyzer = AnalyzerAgent(agent_config)
        self.planner = PlannerAgent(agent_config)
        self.coder = CoderAgent(agent_config)
        self.feature_extractor = FeatureExtractor()
        self.strategy_kb = StrategyKnowledgeBase(config.STRATEGY_DB_PATH)
        self.validator = PatchValidator(config.WORK_DIR)
        
        # 保存结果
        self.results = {
            "target_program": "",
            "fuzzer_type": "",
            "features": {},
            "analysis": {},
            "plan": {},
            "patch": "",
            "validation": {}
        }
    
    def run_optimization(self, target_program: Path, fuzzer_type: str, 
                        fuzzer_code_path: Optional[Path] = None) -> Dict[str, Any]:
        """
        执行完整的优化流程
        
        Args:
            target_program: 待测程序路径
            fuzzer_type: Fuzzer类型（afl/aflplusplus）
            fuzzer_code_path: Fuzzer源码路径（可选）
            
        Returns:
            优化结果字典
        """
        print(f"[MetaFuzz-LM] 开始优化流程")
        print(f"  目标程序: {target_program}")
        print(f"  Fuzzer类型: {fuzzer_type}")
        print("-" * 60)
        
        self.results["target_program"] = str(target_program)
        self.results["fuzzer_type"] = fuzzer_type
        
        try:
            # 阶段1: 特征提取
            print("\n[阶段1] 特征提取...")
            features = self.feature_extractor.extract_static_features(target_program)
            self.results["features"] = features
            print(f"  ✓ 提取到 {len(features)} 个特征")
            
            # 阶段2: 程序分析
            print("\n[阶段2] 程序分析（Analyzer Agent）...")
            try:
                source_code = target_program.read_text(encoding='utf-8', errors='ignore')[:5000]
            except Exception:
                source_code = ""
            
            analysis_context = {
                "source_code": source_code,
                "source_path": str(target_program),
                "static_features": features
            }
            analysis_result = self.analyzer.execute(analysis_context)
            self.results["analysis"] = analysis_result
            print(f"  ✓ 分析完成")
            if analysis_result.get("bottlenecks"):
                print(f"  ✓ 识别到 {len(analysis_result['bottlenecks'])} 个瓶颈")
            
            # 阶段3: 策略规划
            print("\n[阶段3] 策略规划（Planner Agent）...")
            planning_context = {
                "analysis_result": analysis_result,
                "fuzzer_type": fuzzer_type,
                "features": features
            }
            plan = self.planner.execute(planning_context)
            self.results["plan"] = plan
            print(f"  ✓ 规划完成")
            if plan.get("selected_strategies"):
                print(f"  ✓ 选择 {len(plan['selected_strategies'])} 个优化策略")
                for strategy in plan["selected_strategies"][:3]:  # 显示前3个
                    print(f"    - {strategy.get('name', '未知策略')}")
            
            # 阶段4: 补丁生成
            print("\n[阶段4] 补丁生成（Coder Agent）...")
            # 读取fuzzer源码（如果有）
            fuzzer_code = ""
            if fuzzer_code_path and fuzzer_code_path.exists():
                try:
                    fuzzer_code = fuzzer_code_path.read_text(encoding='utf-8', errors='ignore')[:5000]
                except Exception:
                    fuzzer_code = ""
            
            coding_context = {
                "optimization_plan": plan,
                "fuzzer_code": fuzzer_code,
                "fuzzer_path": "afl-fuzz.c"  # 默认路径
            }
            patch_result = self.coder.execute(coding_context)
            self.results["patch"] = patch_result.get("patch", "")
            print(f"  ✓ 补丁生成完成")
            if patch_result.get("patch"):
                patch_lines = len(patch_result["patch"].split('\n'))
                print(f"  ✓ 补丁大小: {patch_lines} 行")
            
            # 阶段5: 补丁验证
            print("\n[阶段5] 补丁验证...")
            if self.results["patch"]:
                validation = self.validator.validate_patch(
                    self.results["patch"], 
                    target_program
                )
                self.results["validation"] = validation
                if validation.get("format_valid"):
                    print(f"  ✓ 格式验证通过")
                if validation.get("syntax_valid"):
                    print(f"  ✓ 语法验证通过")
                if validation.get("warnings"):
                    print(f"  ⚠ 发现 {len(validation['warnings'])} 个警告")
                if validation.get("errors"):
                    print(f"  ✗ 发现 {len(validation['errors'])} 个错误")
            
            print("\n" + "=" * 60)
            print("[MetaFuzz-LM] 优化流程完成！")
            print("=" * 60)
            
            return self.results
            
        except Exception as e:
            print(f"\n[错误] 优化流程失败: {str(e)}")
            import traceback
            traceback.print_exc()
            return {
                "status": "error",
                "error": str(e),
                **self.results
            }
    
    def save_results(self, output_path: Optional[Path] = None):
        """保存优化结果到文件"""
        if output_path is None:
            output_path = self.config.OUTPUT_DIR / "optimization_result.json"
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, indent=2, ensure_ascii=False)
        
        print(f"\n结果已保存到: {output_path}")
        
        # 同时保存补丁到单独文件
        if self.results.get("patch"):
            patch_path = output_path.parent / "generated_patch.diff"
            with open(patch_path, 'w', encoding='utf-8') as f:
                f.write(self.results["patch"])
            print(f"补丁已保存到: {patch_path}")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="MetaFuzz-LM: 基于大语言模型的自适应 Meta-Fuzzing 优化系统"
    )
    parser.add_argument(
        "--target",
        type=str,
        required=True,
        help="待测程序路径（C/C++源代码文件）"
    )
    parser.add_argument(
        "--fuzzer",
        type=str,
        choices=["afl", "aflplusplus"],
        default="aflplusplus",
        help="目标Fuzzer类型（默认: aflplusplus）"
    )
    parser.add_argument(
        "--fuzzer-code",
        type=str,
        help="Fuzzer源码路径（可选，用于更精确的补丁生成）"
    )
    parser.add_argument(
        "--output",
        type=str,
        help="结果输出路径（可选）"
    )
    
    args = parser.parse_args()
    
    # 检查目标程序是否存在
    target_path = Path(args.target)
    if not target_path.exists():
        print(f"[错误] 目标程序不存在: {target_path}")
        sys.exit(1)
    
    # 初始化配置
    config = Config()
    if not config.API_KEY:
        print("[警告] 未设置API_KEY环境变量，LLM调用可能失败")
        print("请设置环境变量: export API_KEY=your_api_key")
    
    # 创建控制器并运行
    controller = MetaFuzzController(config)
    
    fuzzer_code_path = None
    if args.fuzzer_code:
        fuzzer_code_path = Path(args.fuzzer_code)
    
    output_path = None
    if args.output:
        output_path = Path(args.output)
    
    results = controller.run_optimization(target_path, args.fuzzer, fuzzer_code_path)
    controller.save_results(output_path)
    
    # 返回状态码
    if results.get("status") == "error":
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == "__main__":
    main()


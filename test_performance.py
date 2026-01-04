"""
性能测试脚本：测试 MetaFuzz-LM 系统的执行效率
"""
import time
import json
from pathlib import Path
from typing import Dict, Any, List
from dataclasses import dataclass, asdict
import sys

# 导入系统模块
from config import Config
from analysis import FeatureExtractor
from strategy import StrategyKnowledgeBase
from patch import PatchValidator


@dataclass
class PerformanceMetrics:
    """性能指标数据类"""
    stage: str
    duration: float  # 秒
    details: Dict[str, Any] = None


class PerformanceTester:
    """性能测试器"""
    
    def __init__(self):
        self.metrics: List[PerformanceMetrics] = []
        self.config = Config()
    
    def time_function(self, func, *args, **kwargs):
        """计时执行函数"""
        start_time = time.time()
        try:
            result = func(*args, **kwargs)
            duration = time.time() - start_time
            return result, duration
        except Exception as e:
            duration = time.time() - start_time
            return {"error": str(e)}, duration
    
    def test_feature_extraction(self, target_file: Path) -> Dict[str, Any]:
        """测试特征提取性能"""
        print("\n[测试1] 特征提取性能测试...")
        
        extractor = FeatureExtractor()
        result, duration = self.time_function(
            extractor.extract_static_features, 
            target_file
        )
        
        self.metrics.append(PerformanceMetrics(
            stage="特征提取",
            duration=duration,
            details={
                "文件大小": target_file.stat().st_size if target_file.exists() else 0,
                "提取的特征数量": len(result) if isinstance(result, dict) else 0
            }
        ))
        
        print(f"  ✓ 完成，耗时: {duration:.3f}秒")
        if isinstance(result, dict):
            print(f"  ✓ 提取到 {len(result)} 个特征")
            print(f"  ✓ 代码行数: {result.get('line_count', 0)}")
            print(f"  ✓ 函数数量: {result.get('function_count', 0)}")
        
        return result
    
    def test_strategy_knowledge_base(self) -> Dict[str, Any]:
        """测试策略知识库性能"""
        print("\n[测试2] 策略知识库性能测试...")
        
        kb = StrategyKnowledgeBase()
        
        # 测试1: 加载知识库
        result1, duration1 = self.time_function(
            lambda: StrategyKnowledgeBase()
        )
        self.metrics.append(PerformanceMetrics(
            stage="策略知识库加载",
            duration=duration1,
            details={"策略数量": len(kb.get_all_strategies())}
        ))
        
        # 测试2: 策略搜索
        search_query = {"keywords": ["grammar"], "suitable_for": ["文件格式"]}
        result2, duration2 = self.time_function(
            kb.search_strategies, 
            search_query
        )
        self.metrics.append(PerformanceMetrics(
            stage="策略搜索",
            duration=duration2,
            details={"匹配策略数": len(result2)}
        ))
        
        print(f"  ✓ 知识库加载: {duration1:.3f}秒")
        print(f"  ✓ 策略搜索: {duration2:.3f}秒")
        print(f"  ✓ 总策略数: {len(kb.get_all_strategies())}")
        print(f"  ✓ 匹配策略数: {len(result2)}")
        
        return {"kb": kb, "search_results": result2}
    
    def test_patch_validation(self, patch_content: str) -> Dict[str, Any]:
        """测试补丁验证性能"""
        print("\n[测试3] 补丁验证性能测试...")
        
        validator = PatchValidator(self.config.WORK_DIR)
        
        result, duration = self.time_function(
            validator.validate_patch,
            patch_content,
            Path("test_file.c")
        )
        
        self.metrics.append(PerformanceMetrics(
            stage="补丁验证",
            duration=duration,
            details={
                "格式有效": result.get("format_valid", False),
                "语法有效": result.get("syntax_valid", False),
                "错误数": len(result.get("errors", [])),
                "警告数": len(result.get("warnings", []))
            }
        ))
        
        print(f"  ✓ 完成，耗时: {duration:.3f}秒")
        print(f"  ✓ 格式验证: {'通过' if result.get('format_valid') else '失败'}")
        print(f"  ✓ 语法验证: {'通过' if result.get('syntax_valid') else '失败'}")
        
        return result
    
    def test_full_pipeline(self, target_file: Path, mock_llm: bool = False) -> Dict[str, Any]:
        """测试完整流程性能（可选Mock LLM）"""
        print("\n[测试4] 完整流程性能测试...")
        
        if mock_llm:
            print("  ⚠ 使用Mock LLM（跳过实际API调用）")
            # 这里可以使用Mock对象，但为了简化，我们只测试非LLM部分
            print("  ℹ 完整流程需要真实的LLM调用，建议单独测试")
            return {}
        
        try:
            from main import MetaFuzzController
            
            controller = MetaFuzzController(self.config)
            
            start_time = time.time()
            results = controller.run_optimization(
                target_file,
                "aflplusplus"
            )
            duration = time.time() - start_time
            
            self.metrics.append(PerformanceMetrics(
                stage="完整流程",
                duration=duration,
                details={
                    "状态": results.get("status", "unknown"),
                    "策略数": len(results.get("plan", {}).get("selected_strategies", [])),
                    "补丁大小": len(results.get("patch", ""))
                }
            ))
            
            print(f"  ✓ 完整流程耗时: {duration:.3f}秒")
            return results
            
        except Exception as e:
            print(f"  ✗ 完整流程测试失败: {str(e)}")
            print(f"  ℹ 提示: 需要配置API_KEY才能运行完整流程")
            return {"error": str(e)}
    
    def test_feature_extraction_performance(self, target_file: Path, iterations: int = 10):
        """测试特征提取的多次执行性能"""
        print(f"\n[测试5] 特征提取性能测试（{iterations}次迭代）...")
        
        extractor = FeatureExtractor()
        durations = []
        
        for i in range(iterations):
            _, duration = self.time_function(
                extractor.extract_static_features,
                target_file
            )
            durations.append(duration)
        
        avg_duration = sum(durations) / len(durations)
        min_duration = min(durations)
        max_duration = max(durations)
        
        self.metrics.append(PerformanceMetrics(
            stage=f"特征提取（{iterations}次迭代）",
            duration=avg_duration,
            details={
                "平均耗时": avg_duration,
                "最小耗时": min_duration,
                "最大耗时": max_duration,
                "总耗时": sum(durations)
            }
        ))
        
        print(f"  ✓ 平均耗时: {avg_duration:.3f}秒")
        print(f"  ✓ 最小耗时: {min_duration:.3f}秒")
        print(f"  ✓ 最大耗时: {max_duration:.3f}秒")
        print(f"  ✓ 总耗时: {sum(durations):.3f}秒")
    
    def generate_report(self, output_path: Path = None):
        """生成性能报告"""
        if output_path is None:
            output_path = Path("performance_report.json")
        
        # 计算总耗时
        total_duration = sum(m.duration for m in self.metrics)
        
        report = {
            "测试时间": time.strftime("%Y-%m-%d %H:%M:%S"),
            "总耗时": total_duration,
            "测试阶段": [asdict(m) for m in self.metrics],
            "性能摘要": {
                "最快阶段": min(self.metrics, key=lambda x: x.duration).stage,
                "最慢阶段": max(self.metrics, key=lambda x: x.duration).stage,
                "平均耗时": total_duration / len(self.metrics) if self.metrics else 0
            }
        }
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        return report
    
    def print_summary(self):
        """打印性能摘要"""
        print("\n" + "=" * 60)
        print("性能测试摘要")
        print("=" * 60)
        
        if not self.metrics:
            print("  没有测试数据")
            return
        
        total_duration = sum(m.duration for m in self.metrics)
        
        print(f"\n总耗时: {total_duration:.3f}秒")
        print(f"\n各阶段耗时:")
        
        for metric in self.metrics:
            percentage = (metric.duration / total_duration * 100) if total_duration > 0 else 0
            print(f"  {metric.stage:20s} : {metric.duration:7.3f}秒 ({percentage:5.1f}%)")
        
        fastest = min(self.metrics, key=lambda x: x.duration)
        slowest = max(self.metrics, key=lambda x: x.duration)
        
        print(f"\n最快阶段: {fastest.stage} ({fastest.duration:.3f}秒)")
        print(f"最慢阶段: {slowest.stage} ({slowest.duration:.3f}秒)")
        print("=" * 60)


def create_sample_patch():
    """创建示例补丁用于测试"""
    return """--- a/afl-fuzz.c
+++ b/afl-fuzz.c
@@ -100,10 +100,15 @@ void mutate(u8 *out_buf, u32 len) {
   // 原有代码
   u32 pos = rand() % len;
   
+  // 优化: 添加语法引导输入生成
+  if (has_magic_bytes(out_buf, len)) {
+    generate_structured_input(out_buf, len);
+    return;
+  }
+  
   // 继续原有逻辑
   out_buf[pos] ^= (1 << (rand() % 8));
 }
"""


def main():
    """主测试函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="MetaFuzz-LM 性能测试")
    parser.add_argument(
        "--target",
        type=str,
        default="examples/sample_target.c",
        help="测试目标程序路径"
    )
    parser.add_argument(
        "--full",
        action="store_true",
        help="运行完整流程测试（需要API_KEY）"
    )
    parser.add_argument(
        "--iterations",
        type=int,
        default=10,
        help="特征提取迭代次数（默认: 10）"
    )
    parser.add_argument(
        "--output",
        type=str,
        help="性能报告输出路径"
    )
    
    args = parser.parse_args()
    
    target_file = Path(args.target)
    if not target_file.exists():
        print(f"[错误] 目标文件不存在: {target_file}")
        print(f"请确保示例文件存在，或使用 --target 指定文件路径")
        sys.exit(1)
    
    print("=" * 60)
    print("MetaFuzz-LM 性能测试")
    print("=" * 60)
    print(f"目标文件: {target_file}")
    print(f"文件大小: {target_file.stat().st_size} 字节")
    
    tester = PerformanceTester()
    
    try:
        # 测试1: 特征提取
        features = tester.test_feature_extraction(target_file)
        
        # 测试2: 策略知识库
        tester.test_strategy_knowledge_base()
        
        # 测试3: 补丁验证
        sample_patch = create_sample_patch()
        tester.test_patch_validation(sample_patch)
        
        # 测试4: 特征提取性能（多次迭代）
        tester.test_feature_extraction_performance(target_file, args.iterations)
        
        # 测试5: 完整流程（可选）
        if args.full:
            tester.test_full_pipeline(target_file, mock_llm=False)
        else:
            print("\n[测试4] 完整流程测试（跳过）")
            print("  提示: 使用 --full 参数运行完整流程测试（需要API_KEY）")
        
        # 生成报告
        output_path = Path(args.output) if args.output else Path("performance_report.json")
        report = tester.generate_report(output_path)
        
        # 打印摘要
        tester.print_summary()
        
        print(f"\n详细报告已保存到: {output_path}")
        
    except KeyboardInterrupt:
        print("\n\n测试被用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n[错误] 测试过程中发生异常: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()


"""
简化的性能测试演示脚本
不依赖外部API，只测试本地模块性能
"""
import time
from pathlib import Path
from analysis import FeatureExtractor
from strategy import StrategyKnowledgeBase
from patch import PatchValidator

def test_feature_extraction():
    """测试特征提取性能"""
    print("\n" + "="*60)
    print("测试1: 特征提取性能")
    print("="*60)
    
    target_file = Path("examples/sample_target.c")
    if not target_file.exists():
        print(f"  错误: 文件不存在 {target_file}")
        return
    
    extractor = FeatureExtractor()
    
    # 单次测试
    start = time.time()
    features = extractor.extract_static_features(target_file)
    duration = time.time() - start
    
    print(f"  耗时: {duration:.4f}秒")
    print(f"  提取特征数: {len(features)}")
    print(f"  代码行数: {features.get('line_count', 0)}")
    print(f"  函数数量: {features.get('function_count', 0)}")
    
    # 多次测试计算平均
    iterations = 10
    durations = []
    for i in range(iterations):
        start = time.time()
        extractor.extract_static_features(target_file)
        durations.append(time.time() - start)
    
    avg_time = sum(durations) / len(durations)
    print(f"\n  多次测试 ({iterations}次):")
    print(f"    平均耗时: {avg_time:.4f}秒")
    print(f"    最快: {min(durations):.4f}秒")
    print(f"    最慢: {max(durations):.4f}秒")
    
    return duration


def test_strategy_kb():
    """测试策略知识库性能"""
    print("\n" + "="*60)
    print("测试2: 策略知识库性能")
    print("="*60)
    
    # 加载知识库
    start = time.time()
    kb = StrategyKnowledgeBase()
    load_time = time.time() - start
    
    strategies = kb.get_all_strategies()
    print(f"  知识库加载耗时: {load_time:.4f}秒")
    print(f"  策略总数: {len(strategies)}")
    
    # 策略搜索
    search_query = {"keywords": ["grammar"], "suitable_for": ["文件格式"]}
    start = time.time()
    results = kb.search_strategies(search_query)
    search_time = time.time() - start
    
    print(f"  策略搜索耗时: {search_time:.4f}秒")
    print(f"  匹配策略数: {len(results)}")
    if results:
        print(f"  匹配策略: {', '.join([r['name'] for r in results])}")
    
    return load_time + search_time


def test_patch_validation():
    """测试补丁验证性能"""
    print("\n" + "="*60)
    print("测试3: 补丁验证性能")
    print("="*60)
    
    sample_patch = """--- a/afl-fuzz.c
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
    
    validator = PatchValidator(Path("workspace"))
    
    start = time.time()
    result = validator.validate_patch(sample_patch, Path("test_file.c"))
    duration = time.time() - start
    
    print(f"  验证耗时: {duration:.4f}秒")
    print(f"  格式有效: {result.get('format_valid', False)}")
    print(f"  语法有效: {result.get('syntax_valid', False)}")
    print(f"  错误数: {len(result.get('errors', []))}")
    print(f"  警告数: {len(result.get('warnings', []))}")
    
    return duration


def main():
    """运行所有测试"""
    print("="*60)
    print("MetaFuzz-LM 性能测试演示")
    print("="*60)
    print("\n注意: 此测试只评估本地模块性能，不涉及LLM API调用")
    
    total_start = time.time()
    
    times = []
    
    # 测试1
    try:
        t1 = test_feature_extraction()
        times.append(("特征提取", t1))
    except Exception as e:
        print(f"  测试1失败: {e}")
    
    # 测试2
    try:
        t2 = test_strategy_kb()
        times.append(("策略知识库", t2))
    except Exception as e:
        print(f"  测试2失败: {e}")
    
    # 测试3
    try:
        t3 = test_patch_validation()
        times.append(("补丁验证", t3))
    except Exception as e:
        print(f"  测试3失败: {e}")
    
    total_time = time.time() - total_start
    
    # 打印总结
    print("\n" + "="*60)
    print("性能测试总结")
    print("="*60)
    print(f"\n总耗时: {total_time:.4f}秒")
    print("\n各模块耗时:")
    for name, duration in times:
        percentage = (duration / total_time * 100) if total_time > 0 else 0
        print(f"  {name:15s}: {duration:8.4f}秒 ({percentage:5.1f}%)")
    
    if times:
        fastest = min(times, key=lambda x: x[1])
        slowest = max(times, key=lambda x: x[1])
        print(f"\n最快模块: {fastest[0]} ({fastest[1]:.4f}秒)")
        print(f"最慢模块: {slowest[0]} ({slowest[1]:.4f}秒)")
    
    print("\n" + "="*60)
    print("测试完成！")
    print("="*60)


if __name__ == "__main__":
    main()


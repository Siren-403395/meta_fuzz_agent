"""
使用示例：展示如何使用 MetaFuzz-LM 系统
"""
from pathlib import Path
from config import Config
from main import MetaFuzzController

def example_basic_usage():
    """基本使用示例"""
    
    # 1. 初始化配置
    config = Config()
    config.API_KEY = "your-api-key-here"  # 设置你的API密钥
    
    # 2. 创建控制器
    controller = MetaFuzzController(config)
    
    # 3. 指定目标程序（一个C程序文件）
    target_program = Path("examples/sample_target.c")
    
    # 4. 运行优化流程
    results = controller.run_optimization(
        target_program=target_program,
        fuzzer_type="aflplusplus"
    )
    
    # 5. 查看结果
    print("\n优化结果摘要:")
    print(f"选择的策略数量: {len(results.get('plan', {}).get('selected_strategies', []))}")
    print(f"生成的补丁行数: {len(results.get('patch', '').split(chr(10)))}")
    
    # 6. 保存结果
    controller.save_results()


def example_with_fuzzer_code():
    """使用Fuzzer源码的示例"""
    
    config = Config()
    config.API_KEY = "your-api-key-here"
    controller = MetaFuzzController(config)
    
    # 指定目标程序和Fuzzer源码
    target_program = Path("examples/target.c")
    fuzzer_code = Path("aflplusplus/afl-fuzz.c")  # AFL++源码路径
    
    results = controller.run_optimization(
        target_program=target_program,
        fuzzer_type="aflplusplus",
        fuzzer_code_path=fuzzer_code
    )
    
    controller.save_results()


if __name__ == "__main__":
    print("MetaFuzz-LM 使用示例")
    print("=" * 60)
    print("\n注意：运行前请确保：")
    print("1. 已设置API_KEY环境变量")
    print("2. 已安装所有依赖（pip install -r requirements.txt）")
    print("3. 准备了目标程序文件")
    print("\n运行示例代码前，请先配置API密钥！")


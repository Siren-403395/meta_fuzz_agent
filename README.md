<<<<<<< HEAD
# MetaFuzz-LM: 基于大语言模型的自适应 Meta-Fuzzing 优化系统

## 项目简介

MetaFuzz-LM 是一个创新的 fuzzing 工具自动优化系统，通过大语言模型（LLM）自动分析待测软件特性，识别优化瓶颈，并生成针对性的 fuzzer 源码优化方案。

## 核心特性

- **自动特征分析**：提取程序结构、调用关系、路径复杂度等关键特征
- **智能策略选择**：基于程序特征智能选择与生成优化方案
- **自动补丁生成**：生成可直接应用的 fuzzer 源码修改补丁
- **经验迁移机制**：记录优化经验，实现跨项目的策略复用

## 系统架构

```
┌─────────────────────────────────────────┐
│          MetaFuzz-LM 主控制器            │
└───────────────┬─────────────────────────┘
                │
    ┌───────────┼───────────┐
    │           │           │
    ▼           ▼           ▼
┌─────────┐ ┌─────────┐ ┌─────────┐
│ Analyzer│ │ Planner │ │  Coder  │
│  Agent  │ │  Agent  │ │  Agent  │
└─────────┘ └─────────┘ └─────────┘
```

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 配置API密钥

设置环境变量（选择其一）：

```bash
# OpenAI
export API_KEY=your_openai_api_key

# 或 Anthropic
export API_KEY=your_anthropic_api_key
```

或在代码中设置（不推荐用于生产环境）。

### 运行优化流程

```bash
# 基本使用
python main.py --target examples/sample_target.c --fuzzer aflplusplus

# 指定Fuzzer源码路径（可选，用于更精确的补丁生成）
python main.py --target examples/sample_target.c --fuzzer aflplusplus --fuzzer-code /path/to/afl-fuzz.c

# 指定输出路径
python main.py --target examples/sample_target.c --fuzzer aflplusplus --output results/result.json
```

### 查看结果

优化完成后，系统会生成：
- `output/optimization_result.json`: 完整的优化结果（包含特征、分析、计划、补丁等）
- `output/generated_patch.diff`: 生成的代码补丁文件（Git diff格式）

## 目录结构

```
meta_fuzz_c/
├── agents/           # Agent 实现模块
│   ├── analyzer.py   # 分析Agent
│   ├── planner.py    # 规划Agent
│   └── coder.py      # 编码Agent
├── analysis/         # 代码分析模块
│   └── feature_extractor.py
├── strategy/         # 策略知识库
│   └── knowledge_base.py
├── patch/            # 补丁生成与验证
│   └── validator.py  # 补丁验证器
├── main.py           # 主入口
└── config.py         # 配置文件
```

## 性能测试

系统提供了性能测试工具，可以评估各个模块的执行效率：

```bash
# 快速性能测试（只测试本地模块，不调用LLM API）
python demo_test.py

# 完整性能测试（包含所有模块）
python test_performance.py --target examples/sample_target.c --iterations 10

# 包含完整流程的性能测试（需要API_KEY）
python test_performance.py --target examples/sample_target.c --full
```

测试会输出各模块的执行时间和性能统计。

## 参考文献

- DARWIN (NDSS 2023): 自适应变异调度
- WAFLGO (USENIX 2024): 基于路径引导的定向测试
- G²FUZZ (USENIX 2025): LLM驱动的语法引导输入生成
- AutoCodeRover: 自动化软件改进框架设计参考

=======
# meta_fuzz_agent
>>>>>>> 8edebfe36be6a9f55c6547c177a2687fc4d7bdda

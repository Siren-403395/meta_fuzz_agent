# MetaFuzz-LM 系统架构文档

## 系统概览

MetaFuzz-LM 采用多Agent协作架构，参考 AutoCodeRover 的设计理念，实现了"理解-决策-优化-验证"的完整优化循环。

## 架构图

```
┌─────────────────────────────────────────────────────────┐
│                  MetaFuzzController                      │
│                  (主控制器)                              │
└───────────────┬─────────────────────────────────────────┘
                │
    ┌───────────┼───────────┬───────────────┐
    │           │           │               │
    ▼           ▼           ▼               ▼
┌─────────┐ ┌─────────┐ ┌─────────┐  ┌──────────────┐
│Analyzer │ │Planner  │ │  Coder  │  │FeatureExtract│
│ Agent   │ │ Agent   │ │ Agent   │  │   or         │
└────┬────┘ └────┬────┘ └────┬────┘  └──────┬───────┘
     │           │            │              │
     └───────────┴────────────┴──────────────┘
                    │
                    ▼
            ┌───────────────┐
            │PatchValidator │
            └───────────────┘
```

## 核心模块说明

### 1. Agent模块 (`agents/`)

#### BaseAgent (`agents/base_agent.py`)
- **职责**: 所有Agent的基类
- **功能**: 
  - 提供统一的LLM调用接口（支持OpenAI和Anthropic）
  - JSON响应解析
  - 错误处理

#### AnalyzerAgent (`agents/analyzer.py`)
- **职责**: 分析待测程序特征，识别优化瓶颈
- **输入**: 程序源码、静态分析结果
- **输出**: 程序特征、瓶颈列表、优化建议
- **参考**: 类似 AutoCodeRover 中的 Analysis 模块

#### PlannerAgent (`agents/planner.py`)
- **职责**: 基于分析结果制定优化策略计划
- **输入**: 程序分析结果、特征信息
- **输出**: 选择的策略列表、实施步骤、预期收益
- **特点**: 集成策略知识库（DARWIN、WAFLGO、G²FUZZ等）

#### CoderAgent (`agents/coder.py`)
- **职责**: 生成具体的代码补丁
- **输入**: 优化计划、Fuzzer源码
- **输出**: Git diff格式的补丁代码
- **参考**: 类似 AutoCodeRover 中的 Patch Generation 模块

### 2. 分析模块 (`analysis/`)

#### FeatureExtractor (`analysis/feature_extractor.py`)
- **职责**: 提取程序的静态特征
- **功能**:
  - 代码复杂度分析
  - 输入模式检测
  - Magic bytes检测
  - 校验和检测
  - I/O操作检测

### 3. 策略模块 (`strategy/`)

#### StrategyKnowledgeBase (`strategy/knowledge_base.py`)
- **职责**: 管理优化策略知识库
- **功能**:
  - 存储策略信息（DARWIN、WAFLGO、G²FUZZ等）
  - 策略搜索和匹配
  - 策略知识的扩展和更新

### 4. 补丁模块 (`patch/`)

#### PatchValidator (`patch/validator.py`)
- **职责**: 验证生成的补丁
- **功能**:
  - 补丁格式验证
  - C语法检查（基础）
  - 代码质量检查
  - Dry-run应用检查

### 5. 主控制器 (`main.py`)

#### MetaFuzzController
- **职责**: 协调各个模块，执行完整的优化流程
- **工作流**:
  1. 特征提取 → FeatureExtractor
  2. 程序分析 → AnalyzerAgent
  3. 策略规划 → PlannerAgent
  4. 补丁生成 → CoderAgent
  5. 补丁验证 → PatchValidator

## 数据流

```
目标程序
    ↓
[特征提取] → 静态特征
    ↓
[程序分析] → 分析结果（特征、瓶颈、建议）
    ↓
[策略规划] → 优化计划（策略选择、实施步骤）
    ↓
[补丁生成] → 代码补丁（Git diff格式）
    ↓
[补丁验证] → 验证结果（格式、语法、质量）
    ↓
输出结果（JSON + 补丁文件）
```

## 与AutoCodeRover的对比

| 维度 | AutoCodeRover | MetaFuzz-LM |
|------|--------------|-------------|
| 目标 | 修复Bug/添加功能 | 优化Fuzzing工具 |
| 搜索方式 | AST-based代码搜索 | 程序特征分析 |
| Agent架构 | Reproducer, Search, Patch, Review | Analyzer, Planner, Coder |
| 输出 | 修复补丁 | Fuzzer优化补丁 |
| 验证 | 运行测试用例 | 补丁格式/语法验证 |

## 扩展点

1. **新的Agent**: 继承 `BaseAgent`，实现 `execute()` 方法
2. **新的策略**: 在 `StrategyKnowledgeBase` 中添加策略定义
3. **新的特征**: 在 `FeatureExtractor` 中添加提取方法
4. **新的验证**: 在 `PatchValidator` 中添加验证规则

## 未来改进方向

1. **动态分析集成**: 结合AFL运行时数据
2. **多轮迭代优化**: 基于验证结果的自修正循环
3. **经验学习机制**: 跨项目的策略迁移
4. **更精细的验证**: 编译测试、单元测试集成


# 快速开始指南

## 1. 环境准备

### 系统要求
- Python 3.8+
- LLM API密钥（OpenAI 或 Anthropic）

### 安装步骤

```bash
# 1. 克隆或下载项目
cd meta_fuzz_c

# 2. 安装Python依赖
pip install -r requirements.txt

# 3. 配置API密钥
# 方式1: 环境变量（推荐）
export API_KEY=your_api_key_here

# 方式2: 创建 .env 文件
echo "API_KEY=your_api_key_here" > .env
```

## 2. 运行示例

### 示例1: 分析示例程序

```bash
python main.py --target examples/sample_target.c --fuzzer aflplusplus
```

这将执行完整的优化流程：
1. 提取程序特征
2. 分析程序特性
3. 选择优化策略
4. 生成优化补丁
5. 验证补丁格式

### 示例2: 使用自己的程序

```bash
python main.py --target /path/to/your/target.c --fuzzer aflplusplus
```

## 3. 理解输出

### 控制台输出

优化过程中会显示各个阶段的进度：

```
[MetaFuzz-LM] 开始优化流程
  目标程序: examples/sample_target.c
  Fuzzer类型: aflplusplus
------------------------------------------------------------

[阶段1] 特征提取...
  ✓ 提取到 9 个特征

[阶段2] 程序分析（Analyzer Agent）...
  ✓ 分析完成
  ✓ 识别到 2 个瓶颈

[阶段3] 策略规划（Planner Agent）...
  ✓ 规划完成
  ✓ 选择 2 个优化策略
    - 语法引导生成
    - 自适应变异调度

[阶段4] 补丁生成（Coder Agent）...
  ✓ 补丁生成完成
  ✓ 补丁大小: 45 行

[阶段5] 补丁验证...
  ✓ 格式验证通过
  ✓ 语法验证通过

============================================================
[MetaFuzz-LM] 优化流程完成！
============================================================
```

### 输出文件

运行完成后，在 `output/` 目录下会生成：

1. **optimization_result.json**: 完整的优化结果
   ```json
   {
     "target_program": "examples/sample_target.c",
     "fuzzer_type": "aflplusplus",
     "features": { ... },
     "analysis": { ... },
     "plan": { ... },
     "patch": "...",
     "validation": { ... }
   }
   ```

2. **generated_patch.diff**: 生成的补丁文件（Git diff格式）
   ```diff
   --- a/afl-fuzz.c
   +++ b/afl-fuzz.c
   @@ -100,10 +100,15 @@
    // 原有代码
   +// 优化: 添加语法引导输入生成
   +void generate_structured_input(...) {
   +    // 新代码
   +}
    ```

## 4. 应用补丁

生成的补丁可以应用到Fuzzer源码：

```bash
# 进入Fuzzer源码目录
cd /path/to/aflplusplus

# 应用补丁
git apply /path/to/meta_fuzz_c/output/generated_patch.diff

# 编译（根据Fuzzer的具体编译方式）
make
```

## 5. 自定义配置

### 修改LLM模型

编辑 `config.py` 或设置环境变量：

```python
# config.py
LLM_MODEL = "gpt-4-turbo-preview"  # 或其他模型
LLM_PROVIDER = "openai"  # 或 "anthropic"
```

### 添加自定义策略

编辑 `strategy/knowledge_base.py`，在 `DEFAULT_STRATEGIES` 中添加新策略。

## 6. 常见问题

### Q: API调用失败？

**A**: 检查：
- API密钥是否正确设置
- 是否有API调用额度
- 网络连接是否正常

### Q: 补丁生成失败？

**A**: 可能原因：
- 目标程序代码无法读取
- LLM响应格式不正确
- 上下文过长（超过模型限制）

### Q: 如何提高补丁质量？

**A**: 建议：
- 提供Fuzzer源码路径（`--fuzzer-code`参数）
- 使用更强的LLM模型（如GPT-4）
- 在策略知识库中添加更详细的实施提示

## 7. 下一步

- 查看 [ARCHITECTURE.md](ARCHITECTURE.md) 了解系统架构
- 查看 [example_usage.py](example_usage.py) 了解编程接口
- 阅读源代码了解各模块实现细节


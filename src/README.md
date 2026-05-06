# ECC 大脑 源代码

本目录存放 ECC 认知大脑 12 个模块的 Python 实现。

## 目录结构

```
src/
├── __init__.py              ← 包初始化
├── bus.py                   ← ECC 内部协同总线
├── module_registry.py       ← 12模块注册表
├── main.py                  ← 最小闭环入口
├── ecc_01_context.py        ← 情境解析 (8个子单元)
├── ecc_02_target.py         ← 目标管理 (8个子单元)
├── ecc_03_causal.py         ← 因果推理 (8个子单元)
├── ecc_04_simulation.py     ← 心智模拟 (8个子单元)
├── ecc_05_ethics.py         ← 伦理仲裁 (9个子单元)
├── ecc_06_analogy.py        ← 类比迁移 (9个子单元)
├── ecc_07_working_memory.py ← 工作记忆 (9个子单元)
├── ecc_08_metacognition.py  ← 元认知 (10个子单元)
├── ecc_09_endogenous.py     ← 内生动机 (9个子单元)
├── ecc_10_social.py         ← 社会心智 (11个子单元)
├── ecc_11_creative.py       ← 抽象创造 (11个子单元)
└── ecc_12_scheduler.py      ← 资源调度 (12个子单元)
```

## 运行方式

### 单模块测试
```bash
python ecc_01_context.py
```

### 最小闭环
```bash
python main.py
```

## 子单元说明

每个模块文件内部包含该模块的所有子单元实现（作为类方法），不单独拆文件。

## 依赖

Python 3.9+，标准库，无第三方依赖。
```
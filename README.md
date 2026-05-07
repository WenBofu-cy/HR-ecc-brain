# HR-ecc-brain · ECC 认知大脑

**具身认知与决策中枢**，12 模块 · 112 子单元。

负责感知理解、任务规划、因果推理、心智模拟与伦理仲裁。是 EM-Core 的 "思维核心"。


## 1. 这是什么？

ECC 认知大脑是人形机器人的认知决策中枢。它接收多模态感知数据，解析用户指令，拆解任务目标，推演行为后果，模拟执行方案，最终通过伦理仲裁后下发行为意图。

查看全部模块说明：[spec/README.md](spec/README.md)


## 2. 核心特性

- **12 维认知模块**：情境解析 → 目标管理 → 因果推理 → 心智模拟 → 类比迁移 → 元认知 → 内生动机 → 社会心智 → 抽象创造
- **三级流转规则**：内部协同层 → 中枢汇聚层 → 外部交互层
- **三大安全公理**：内生优先、外挂隔离、人机主权闭锁
- **伦理仲裁**：ECC-05 拥有全局最高否决权


## 3. 仓库目录

```
HR-ecc-brain/
├── README.md
├── DISCLAIMER.md
├── spec/
│   └── README.md
├── src/
│   ├── __init__.py
│   ├── bus.py
│   ├── module_registry.py
│   └── main.py
├── tests/
└── changelog/
```

- [spec/](spec/) — 12 个模块接口规格
- [spec/README.md](spec/README.md) — 模块拆解总览
- [src/](src/) — 12 个模块代码骨架
- [bus.py](src/bus.py) — ECC 内部总线
- [module_registry.py](src/module_registry.py) — 模块注册表
- [main.py](src/main.py) — 最小闭环入口


## 4. 快速开始

1. 阅读 [模块拆解总览](spec/README.md) 了解 12 模块职责
2. 查看 [接口规格](spec/) 了解各模块输入输出
3. 运行 `python src/main.py` 体验最小闭环（情境解析→目标拆解→因果推理→心智模拟→伦理仲裁）


## 5. 许可证与免责

采用 [CC BY 4.0](https://gitee.com/expanding-research/em-core-hr-spec/blob/master/LICENSE) 协议开源。使用前请阅读 [免责声明](DISCLAIMER.md)。
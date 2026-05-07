# HR-ecc-brain · ECC 认知大脑

**具身认知与决策中枢**，12 模块 · 112 子单元，负责感知理解、任务规划、因果推理、心智模拟与伦理仲裁。

是 EM-Core 的 "思维核心"，通过 ECC-12 资源调度模块统一对外通信。


##  1. 这是什么？

ECC 认知大脑是人形机器人的认知决策中枢。它接收多模态感知数据，解析用户指令，拆解任务目标，推演行为后果，模拟执行方案，最终通过伦理仲裁后下发行为意图。

ECC 与大模型采用松耦合设计：大模型提供语言理解与知识检索等辅助能力，ECC 负责内生认知决策，不依赖外部模型。


##  2. 核心特性

- **12 维认知模块**：情境解析 → 目标管理 → 因果推理 → 心智模拟 → 类比迁移 → 元认知 → 内生动机 → 社会心智 → 抽象创造
- **三级流转规则**：内部协同层 → 中枢汇聚层 → 外部交互层
- **三大安全公理**：内生优先、外挂隔离、人机主权闭锁，内核级硬编码
- **伦理仲裁**：ECC-05 拥有全局最高否决权，所有决策必须通过安全审查


## 3. 仓库目录

```
EM-Core-HR-spec/
├── README.md
├── EM-Core-HR-V2.3-Spec.md
├── DELIVERY_STATUS.md
├── DISCLAIMER.md
├── LICENSE
├── docs/
│   ├── system-data-flow.md
│   ├── security-ethics-spec.md
│   ├── world-model-protocol.md
│   └── sensor-actuator-interface.md
├── integration/
│   ├── README.md
│   ├── cross_system_bus.py
│   └── integration_test.py
├── HR-mlnf-mem/
├── HR-ecc-brain/
└── HR-mcc-cerebellum/
```


##  4. 快速开始

1. 查看 [接口规格](spec/) 了解各模块输入输出
2. 运行 `python src/main.py` 体验最小闭环（情境解析→目标拆解→因果推理→心智模拟→伦理仲裁）


##  5. 许可证与免责

本仓库采用 [CC BY 4.0](https://gitee.com/expanding-research/em-core-hr-spec/blob/master/LICENSE) 协议开源。使用前请阅读 [免责声明](DISCLAIMER.md)。
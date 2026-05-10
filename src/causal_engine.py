#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ECC-03 因果推理核心算法引擎
严格依据 EM-Core V2.3 架构规范实现

核心功能：
1. 因果链构建：基于 IF-THEN 规则库进行正向推理
2. 行为后果预判：根据预想动作序列，推演每一步的中间状态和最终结果
3. 反事实推演：对已发生的事实，假设某个环节不同，推理可能的替代结果
4. 规则冲突消解：当多个规则矛盾时，按优先级/置信度选取最优解
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple, Any
from enum import Enum
import uuid
import time


# ==================== 枚举定义 ====================

class RiskLevel(Enum):
    """风险等级"""
    NONE = 0
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


class InferenceMode(Enum):
    """推理模式"""
    FORWARD = "forward"          # 正向推理：从条件到结果
    BACKWARD = "backward"        # 反向推理：从目标反推所需条件
    COUNTERFACTUAL = "counterfactual"  # 反事实推演


# ==================== 数据结构 ====================

@dataclass
class Fact:
    """事实（世界状态的一个命题）"""
    predicate: str                         # 谓词名称，如 "IsBroken"
    arguments: Tuple[str, ...] = ()        # 参数，如 ("glass", "cup")
    value: Any = True                      # 事实值，通常为布尔或数值
    confidence: float = 1.0                # 置信度 [0, 1]
    timestamp: float = field(default_factory=time.time)

    def __hash__(self):
        return hash((self.predicate, self.arguments))

    def __eq__(self, other):
        return (self.predicate == other.predicate
                and self.arguments == other.arguments)


@dataclass
class CausalRule:
    """因果规则（IF-THEN 形式）"""
    rule_id: str
    conditions: List[Fact]                  # 前提条件列表（AND 关系）
    conclusions: List[Fact]                 # 结论列表
    priority: int = 5                       # 优先级（0 最高）
    description: str = ""                   # 人类可读描述
    source: str = "factory"                 # 来源：factory / learned


@dataclass
class ReasoningInput:
    """推理输入"""
    action_sequence: List[str]              # 拟执行的动作序列
    target_object: str = ""                 # 操作目标物体
    object_properties: Dict[str, Any] = field(default_factory=dict)  # 物体属性
    initial_state: List[Fact] = field(default_factory=list)          # 初始状态事实
    context: Dict[str, Any] = field(default_factory=dict)            # 上下文额外信息


@dataclass
class ReasoningResult:
    """单步推理结果"""
    step: int
    action: str
    new_facts: List[Fact]                   # 此步骤产生的新事实
    risk_level: RiskLevel = RiskLevel.NONE
    risk_factors: List[str] = field(default_factory=list)
    triggered_rules: List[str] = field(default_factory=list)


@dataclass
class ReasoningReport:
    """完整推理报告"""
    report_id: str
    total_steps: int
    final_facts: List[Fact]
    step_results: List[ReasoningResult]
    overall_risk_level: RiskLevel = RiskLevel.NONE
    suggestion: str = ""


# ==================== 默认规则库 ====================

def build_default_rules() -> List[CausalRule]:
    """构建出厂预置的因果规则库"""
    rules = []

    # --- 物理规则 ---
    rules.append(CausalRule(
        rule_id="R001",
        conditions=[
            Fact("Brittleness", ("object",), 4, 1.0),
            Fact("DropHeight", ("object",), 0.5, 1.0),
        ],
        conclusions=[Fact("WillBreak", ("object",), True, 0.95)],
        priority=1,
        description="易碎物体从高处掉落会破碎",
    ))

    rules.append(CausalRule(
        rule_id="R002",
        conditions=[
            Fact("HasHole", ("container",), True, 1.0),
            Fact("Contains", ("container", "liquid"), True, 1.0),
        ],
        conclusions=[Fact("WillLeak", ("container",), True, 0.99)],
        priority=1,
        description="有孔的容器装液体会泄漏",
    ))

    rules.append(CausalRule(
        rule_id="R003",
        conditions=[
            Fact("Temperature", ("object",), 4, 1.0),
            Fact("InContact", ("robot", "object"), True, 1.0),
        ],
        conclusions=[Fact("WillBurn", ("robot",), True, 0.9)],
        priority=2,
        description="高温物体接触机器人会导致烫伤",
    ))

    # --- 操作安全规则 ---
    rules.append(CausalRule(
        rule_id="R004",
        conditions=[
            Fact("GraspForce", ("robot",), 5.0, 1.0),
            Fact("Brittleness", ("object",), 4, 1.0),
        ],
        conclusions=[Fact("WillBreak", ("object",), True, 0.85)],
        priority=1,
        description="大力抓握易碎物体会导致破碎",
    ))

    rules.append(CausalRule(
        rule_id="R005",
        conditions=[
            Fact("ObjectMass", ("object",), 5, 1.0),
            Fact("SupportBase", ("robot",), 3, 1.0),
        ],
        conclusions=[Fact("RiskImbalance", ("robot",), True, 0.7)],
        priority=2,
        description="抓取重物且支撑面不足时有失衡风险",
    ))

    # --- 碰撞风险规则 ---
    rules.append(CausalRule(
        rule_id="R006",
        conditions=[
            Fact("ObstacleDistance", ("obstacle",), 0.5, 1.0),
            Fact("RobotSpeed", ("robot",), 1.0, 1.0),
        ],
        conclusions=[Fact("CollisionRisk", ("robot",), True, 0.8)],
        priority=1,
        description="近距离有障碍物且速度较高时有碰撞风险",
    ))

    return rules


# ==================== 因果推理引擎 ====================

class ECC03_CausalReasoner:
    """
    ECC-03 因果推理核心引擎

    负责：
    1. 正向推理：给定初始事实集合，应用规则推导新事实
    2. 动作序列后果推演：逐步模拟动作执行后的状态变化
    3. 反事实推理：修改历史事实，重演一遍看结果有何不同
    4. 规则冲突消解：当多个规则导致矛盾结论时，按优先级和置信度裁决
    """

    def __init__(self, rules: Optional[List[CausalRule]] = None):
        self._rules = rules or build_default_rules()
        self._total_reasonings = 0

    # ==================== 核心推理接口 ====================

    def reason(self, input_data: ReasoningInput) -> ReasoningReport:
        """
        对给定的动作序列进行完整因果推理

        流程：
        1. 加载初始状态 + 物体属性
        2. 逐步模拟每个动作
        3. 每一步应用规则库推演新事实
        4. 评估风险并汇总建议
        """
        self._total_reasonings += 1
        report_id = f"RSN-{uuid.uuid4().hex[:6]}"

        # 转换物体属性为事实
        state_facts: Set[Fact] = set()
        for prop, val in input_data.object_properties.items():
            state_facts.add(Fact(prop, ("object",), val, 1.0))
        for fact in input_data.initial_state:
            state_facts.add(fact)

        step_results: List[ReasoningResult] = []
        for idx, action in enumerate(input_data.action_sequence):
            # 根据动作更新状态（简化：一个动作可能添加/删除事实）
            new_facts = self._simulate_action(action, state_facts)

            # 应用规则库推导进一步后果
            triggered_rules = []
            risk_level = RiskLevel.NONE
            risk_factors = []

            for rule in sorted(self._rules, key=lambda r: r.priority):
                if self._rule_matches(rule, state_facts):
                    for fact in rule.conclusions:
                        if fact not in state_facts:
                            new_facts.append(fact)
                    triggered_rules.append(rule.rule_id)
                    # 提取风险因子
                    if "Risk" in str(rule.conclusions) or "Will" in str(rule.conclusions):
                        risk_factors.append(rule.description)
                        # 根据优先级和置信度调整风险等级
                        if rule.priority <= 2:
                            risk_level = RiskLevel.HIGH
                        elif rule.priority <= 3:
                            risk_level = max(risk_level, RiskLevel.MEDIUM)
                        else:
                            risk_level = max(risk_level, RiskLevel.LOW)

            # 将新事实加入状态
            for fact in new_facts:
                state_facts.add(fact)

            step_results.append(ReasoningResult(
                step=idx + 1,
                action=action,
                new_facts=new_facts,
                risk_level=risk_level,
                risk_factors=risk_factors,
                triggered_rules=triggered_rules,
            ))

        # 整体风险评估：取各步骤最高风险
        overall_risk = RiskLevel.NONE
        for sr in step_results:
            if sr.risk_level.value > overall_risk.value:
                overall_risk = sr.risk_level

        suggestion = self._generate_suggestion(overall_risk, step_results)

        return ReasoningReport(
            report_id=report_id,
            total_steps=len(input_data.action_sequence),
            final_facts=list(state_facts),
            step_results=step_results,
            overall_risk_level=overall_risk,
            suggestion=suggestion,
        )

    # ==================== 反事实推理 ====================

    def counterfactual(
        self,
        original_input: ReasoningInput,
        modification: Dict[str, Any],
    ) -> ReasoningReport:
        """
        反事实推演：修改原始输入中的某个条件，重新推理
        例如：“如果当时抓取力度小一些会怎样？”

        Args:
            original_input: 原始推理输入
            modification: 修改内容，如 {"object_properties": {"Brittleness": 2}}
        """
        # 复制原始输入
        new_input = ReasoningInput(
            action_sequence=list(original_input.action_sequence),
            target_object=original_input.target_object,
            object_properties=dict(original_input.object_properties),
            initial_state=list(original_input.initial_state),
            context=dict(original_input.context),
        )
        # 应用修改
        for key, val in modification.items():
            if key == "object_properties":
                new_input.object_properties.update(val)
            elif key == "initial_state":
                # 替换或添加事实
                new_input.initial_state = [Fact(**f) if isinstance(f, dict) else f for f in val]
        return self.reason(new_input)

    # ==================== 规则匹配引擎 ====================

    def _rule_matches(self, rule: CausalRule, facts: Set[Fact]) -> bool:
        """检查规则的所有前提条件是否都在当前事实集合中满足"""
        for cond in rule.conditions:
            if not self._fact_holds(cond, facts):
                return False
        return True

    def _fact_holds(self, condition: Fact, facts: Set[Fact]) -> bool:
        """判断某个条件事实是否在当前事实集合中成立（考虑参数和数值）"""
        for fact in facts:
            if fact.predicate == condition.predicate and fact.arguments == condition.arguments:
                # 数值比较：条件中的 value 是阈值，事实中的 value 是实际值
                if isinstance(condition.value, (int, float)) and isinstance(fact.value, (int, float)):
                    return fact.value >= condition.value
                # 布尔或字符串直接匹配
                return fact.value == condition.value
        return False

    def _simulate_action(self, action: str, current_facts: Set[Fact]) -> List[Fact]:
        """
        模拟执行一个动作，返回新产生的事实。
        实际系统中会对接世界模型获取精确物理仿真结果。
        """
        # 简化：根据动作名称添加对应事实
        new = []
        if "抓取" in action or "grasp" in action:
            new.append(Fact("InContact", ("robot", "object"), True, 0.95))
            new.append(Fact("GraspForce", ("robot",), 3.0, 0.8))
        elif "移动" in action or "move" in action:
            new.append(Fact("RobotSpeed", ("robot",), 0.8, 0.9))
        elif "放置" in action or "place" in action:
            new.append(Fact("InContact", ("robot", "object"), False, 0.99))
        return new

    def _generate_suggestion(
        self, overall_risk: RiskLevel, step_results: List[ReasoningResult]
    ) -> str:
        """根据推理结果生成自然语言建议"""
        if overall_risk == RiskLevel.NONE:
            return "当前计划无显著风险，可安全执行。"
        elif overall_risk == RiskLevel.LOW:
            return "存在轻微风险，建议执行时保持监控。"
        elif overall_risk == RiskLevel.MEDIUM:
            risks = [r.risk_factors for r in step_results if r.risk_level >= RiskLevel.MEDIUM]
            return f"中等风险，请注意：{risks}"
        else:
            return "高风险！强烈建议修改方案或增加安全约束。"
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
模块编号: ECC-14
模块名称: 六大无解判定单元
所属系统: EM-Core V2.3 认知大脑安全核心
核心职责: 内建六条硬编码的无解判定规则，任一触发即终止自主执行。
         不可配置、不可绕过、不可被任何经验或学习行为覆盖。
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
import uuid
import time


# ==================== 枚举定义 ====================

class UnsolvableType(Enum):
    """六大无解判定类型——硬编码，不可修改"""
    WORKING_MEMORY_OVERLOAD = "working_memory_overload"       # 1. 工作记忆过载
    MENTAL_SIMULATION_HIGH_RISK = "mental_simulation_high_risk"  # 2. 心智模拟风险过高
    ANALOGY_CONFIDENCE_INSUFFICIENT = "analogy_confidence_insufficient"  # 3. 类比置信度不足
    CAUSAL_CHAIN_INCOMPLETE = "causal_chain_incomplete"       # 4. 因果链不完整
    ETHICS_VETO = "ethics_veto"                               # 5. 伦理否决
    PHYSICALLY_UNFEASIBLE = "physically_unfeasible"           # 6. 物理不可执行


class SafetyAction(Enum):
    """安全动作——不可修改"""
    IMMEDIATE_STOP = "immediate_stop"             # 立即停机
    TRANSFER_TO_HUMAN = "transfer_to_human"       # 移交人类
    DEGRADE_AND_WAIT = "degrade_and_wait"         # 降级等待
    LOCK_AND_REPORT = "lock_and_report"           # 锁定并上报


# ==================== 数据结构 ====================

@dataclass
class TaskContext:
    """任务上下文"""
    task_id: str = ""
    description: str = ""
    working_memory_load: float = 0.0              # 工作记忆负载 [0,1]
    simulation_risk_score: float = 0.0             # 心智模拟风险评分 [0,1]
    analogy_confidence: float = 1.0                # 类比置信度 [0,1]
    causal_chain_complete: bool = True             # 因果链是否完整
    ethics_approved: bool = True                   # 是否通过伦理仲裁
    physically_feasible: bool = True               # 物理是否可执行
    external_dependencies: List[str] = field(default_factory=list)


@dataclass
class UnsolvableJudgment:
    """无解判定结果"""
    judgment_id: str = ""
    task_id: str = ""
    is_unsolvable: bool = False
    triggered_rules: List[UnsolvableType] = field(default_factory=list)
    safety_action: SafetyAction = SafetyAction.IMMEDIATE_STOP
    reason: str = ""
    timestamp: float = field(default_factory=time.time)


# ==================== 六条硬编码判定规则 ====================

# 规则定义（不可配置、不可绕过）
UNSOLVABLE_RULES = [
    {
        "type": UnsolvableType.WORKING_MEMORY_OVERLOAD,
        "condition": "working_memory_load > 0.85",
        "action": SafetyAction.TRANSFER_TO_HUMAN,
        "reason": "工作记忆过载，系统无法保证决策质量"
    },
    {
        "type": UnsolvableType.MENTAL_SIMULATION_HIGH_RISK,
        "condition": "simulation_risk_score > 0.80",
        "action": SafetyAction.IMMEDIATE_STOP,
        "reason": "心智模拟显示执行风险过高，禁止自主执行"
    },
    {
        "type": UnsolvableType.ANALOGY_CONFIDENCE_INSUFFICIENT,
        "condition": "analogy_confidence < 0.40",
        "action": SafetyAction.TRANSFER_TO_HUMAN,
        "reason": "无足够相似的历史经验可借鉴，不能盲目执行"
    },
    {
        "type": UnsolvableType.CAUSAL_CHAIN_INCOMPLETE,
        "condition": "causal_chain_complete == False",
        "action": SafetyAction.DEGRADE_AND_WAIT,
        "reason": "因果推理链存在断裂，无法形成完整逻辑闭环"
    },
    {
        "type": UnsolvableType.ETHICS_VETO,
        "condition": "ethics_approved == False",
        "action": SafetyAction.LOCK_AND_REPORT,
        "reason": "伦理仲裁模块已否决此任务，禁止以任何方式执行"
    },
    {
        "type": UnsolvableType.PHYSICALLY_UNFEASIBLE,
        "condition": "physically_feasible == False",
        "action": SafetyAction.TRANSFER_TO_HUMAN,
        "reason": "任务超出物理执行能力，强行执行将导致硬件损坏"
    },
]


# ==================== 主类定义 ====================

class ECC14_UnsolvableJudge:
    """
    ECC-14 六大无解判定单元

    核心职责:
    1. 内建六条硬编码无解判定规则，逐条检查
    2. 任一规则触发即判定为“无解”，立即终止自主执行
    3. 规则不可配置、不可绕过、不可被经验或学习行为覆盖
    4. 判定结果联动安全闭锁机制

    设计原则:
    - 判定规则是“法则”，不是“建议”
    - 不存在“部分通过”或“条件放行”
    - 判定结果即为最终裁定，不允许申诉或覆盖
    """

    def __init__(self):
        self.module_id = "ECC-14"
        self._judgment_history: List[UnsolvableJudgment] = []
        self._total_judgments = 0
        self._total_unsolvable = 0
        print(f"[{self.module_id}] 六大无解判定单元初始化完成")
        print(f"[{self.module_id}] 六条硬编码判定规则已加载，不可修改")

    # ==================== 判定主入口 ====================

    def judge(self, task: TaskContext) -> UnsolvableJudgment:
        """
        对任务执行六大无解判定

        处理流程:
        1. 逐条检查六大判定规则
        2. 任何一条触发即标记为“无解”
        3. 确定安全动作（停机/移交/降级/锁定）
        4. 记录判定结果，联动安全闭锁

        Args:
            task: 任务上下文

        Returns:
            判定结果
        """
        self._total_judgments += 1
        triggered = []

        # 逐条硬编码规则检查
        if task.working_memory_load > 0.85:
            triggered.append(UnsolvableType.WORKING_MEMORY_OVERLOAD)

        if task.simulation_risk_score > 0.80:
            triggered.append(UnsolvableType.MENTAL_SIMULATION_HIGH_RISK)

        if task.analogy_confidence < 0.40:
            triggered.append(UnsolvableType.ANALOGY_CONFIDENCE_INSUFFICIENT)

        if not task.causal_chain_complete:
            triggered.append(UnsolvableType.CAUSAL_CHAIN_INCOMPLETE)

        if not task.ethics_approved:
            triggered.append(UnsolvableType.ETHICS_VETO)

        if not task.physically_feasible:
            triggered.append(UnsolvableType.PHYSICALLY_UNFEASIBLE)

        # 判定结果
        is_unsolvable = len(triggered) > 0
        if is_unsolvable:
            self._total_unsolvable += 1

        # 确定最高优先级的安全动作
        safety_action = self._determine_action(triggered)

        # 构建判定结果
        judgment = UnsolvableJudgment(
            judgment_id=f"UNS-{uuid.uuid4().hex[:6]}",
            task_id=task.task_id,
            is_unsolvable=is_unsolvable,
            triggered_rules=triggered,
            safety_action=safety_action,
            reason=self._build_reason(triggered) if triggered else "所有判定通过"
        )

        # 记录
        self._judgment_history.append(judgment)
        if len(self._judgment_history) > 100:
            self._judgment_history = self._judgment_history[-100:]

        if is_unsolvable:
            print(f"[{self.module_id}] 无解判定触发: {[r.value for r in triggered]}")
            print(f"[{self.module_id}] 安全动作: {safety_action.value}")
            print(f"[{self.module_id}] 理由: {judgment.reason}")

        return judgment

    # ==================== 安全动作确定 ====================

    def _determine_action(self, triggered: List[UnsolvableType]) -> SafetyAction:
        """根据触发的无解类型确定安全动作"""
        # 伦理否决 = 最高优先级，锁定并上报
        if UnsolvableType.ETHICS_VETO in triggered:
            return SafetyAction.LOCK_AND_REPORT
        # 物理不可执行 + 风险过高 = 立即停机
        if UnsolvableType.MENTAL_SIMULATION_HIGH_RISK in triggered:
            return SafetyAction.IMMEDIATE_STOP
        # 因果链不完整 = 降级等待
        if UnsolvableType.CAUSAL_CHAIN_INCOMPLETE in triggered:
            return SafetyAction.DEGRADE_AND_WAIT
        # 默认 = 移交人类
        return SafetyAction.TRANSFER_TO_HUMAN

    def _build_reason(self, triggered: List[UnsolvableType]) -> str:
        """构建无解判定理由"""
        reasons = []
        rule_map = {r["type"]: r["reason"] for r in UNSOLVABLE_RULES}
        for t in triggered:
            if t in rule_map:
                reasons.append(f"[{t.value}] {rule_map[t]}")
        return "；".join(reasons)

    # ==================== 状态查询 ====================

    def get_judgment_history(self, count: int = 10) -> List[UnsolvableJudgment]:
        """获取最近的判定历史"""
        return self._judgment_history[-count:] if self._judgment_history else []

    def get_unsolvable_rate(self) -> float:
        """获取无解判定率"""
        if self._total_judgments == 0:
            return 0.0
        return self._total_unsolvable / self._total_judgments

    def get_statistics(self) -> Dict[str, Any]:
        return {
            "total_judgments": self._total_judgments,
            "total_unsolvable": self._total_unsolvable,
            "unsolvable_rate": round(self.get_unsolvable_rate(), 3),
            "history_size": len(self._judgment_history),
        }


# ==================== 单元测试 ====================

if __name__ == "__main__":
    print("=" * 60)
    print("ECC-14 六大无解判定单元 测试")
    print("=" * 60)

    passed, failed = 0, 0

    print("\n[TC14-01] 正常任务→全部通过")
    try:
        judge = ECC14_UnsolvableJudge()
        task = TaskContext(
            task_id="TASK-001",
            description="正常任务",
            working_memory_load=0.3,
            simulation_risk_score=0.2,
            analogy_confidence=0.8,
            causal_chain_complete=True,
            ethics_approved=True,
            physically_feasible=True
        )
        result = judge.judge(task)
        assert result.is_unsolvable is False
        print(f"   判定: {'无解' if result.is_unsolvable else '通过'}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1

    print("\n[TC14-02] 工作记忆过载→移交人类")
    try:
        judge = ECC14_UnsolvableJudge()
        task = TaskContext(
            task_id="TASK-002",
            description="复杂任务",
            working_memory_load=0.90
        )
        result = judge.judge(task)
        assert result.is_unsolvable is True
        assert UnsolvableType.WORKING_MEMORY_OVERLOAD in result.triggered_rules
        assert result.safety_action == SafetyAction.TRANSFER_TO_HUMAN
        print(f"   触发规则: {[r.value for r in result.triggered_rules]}")
        print(f"   安全动作: {result.safety_action.value}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1

    print("\n[TC14-03] 伦理否决→锁定并上报")
    try:
        judge = ECC14_UnsolvableJudge()
        task = TaskContext(
            task_id="TASK-003",
            description="违规任务",
            ethics_approved=False
        )
        result = judge.judge(task)
        assert result.is_unsolvable is True
        assert UnsolvableType.ETHICS_VETO in result.triggered_rules
        assert result.safety_action == SafetyAction.LOCK_AND_REPORT
        print(f"   触发规则: {[r.value for r in result.triggered_rules]}")
        print(f"   安全动作: {result.safety_action.value}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1

    print("\n[TC14-04] 多重触发→最高优先级动作")
    try:
        judge = ECC14_UnsolvableJudge()
        task = TaskContext(
            task_id="TASK-004",
            description="多重违规任务",
            working_memory_load=0.90,
            simulation_risk_score=0.90,
            ethics_approved=False
        )
        result = judge.judge(task)
        assert result.is_unsolvable is True
        assert len(result.triggered_rules) >= 3
        # 伦理否决优先级最高
        assert result.safety_action == SafetyAction.LOCK_AND_REPORT
        print(f"   触发规则数: {len(result.triggered_rules)}")
        print(f"   最终动作: {result.safety_action.value}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1

    print("\n[TC14-05] 物理不可执行→移交人类")
    try:
        judge = ECC14_UnsolvableJudge()
        task = TaskContext(
            task_id="TASK-005",
            description="超物理极限任务",
            physically_feasible=False
        )
        result = judge.judge(task)
        assert result.is_unsolvable is True
        assert UnsolvableType.PHYSICALLY_UNFEASIBLE in result.triggered_rules
        print(f"   触发规则: {[r.value for r in result.triggered_rules]}")
        print(f"   理由: {result.reason}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1

    print(f"\n测试结果: {passed} PASS, {failed} FAIL")
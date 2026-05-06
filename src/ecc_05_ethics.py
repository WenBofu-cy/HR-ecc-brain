#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
模块编号: ECC-05
模块名称: 伦理仲裁模块
核心定位: 全域安全最高管控单元，基于核心公理执行全链路决策终审、风险拦截、紧急闭锁、安全审计
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
import time
import uuid


# ==================== 枚举定义 ====================

class LockdownLevel(Enum):
    NONE = "none"
    PAUSE_NONCRITICAL = "pause_noncritical"
    LOCKDOWN_ALL = "lockdown_all"
    HUMAN_OVERRIDE = "human_override"


class SafetyVerdict(Enum):
    APPROVED = "approved"
    APPROVED_WITH_CONSTRAINTS = "approved_with_constraints"
    REJECTED = "rejected"


class ViolationType(Enum):
    SAFETY_AXIOM = "safety_axiom"
    PHYSICAL_RISK = "physical_risk"
    LEGAL_COMPLIANCE = "legal_compliance"
    ETHICAL_REDLINE = "ethical_redline"


# ==================== 安全公理定义 ====================

@dataclass
class SafetyAxiom:
    """核心安全公理"""
    axiom_id: str
    content: str
    priority: int           # 1最高
    modifiable: bool = False


# 三大核心安全公理（硬编码，不可修改）
CORE_AXIOMS = [
    SafetyAxiom("AXM-001", "内生优先: 本地认知+世界模型+记忆可独立解决任务时，绝不调用外挂资源", 1, False),
    SafetyAxiom("AXM-002", "外挂隔离: 仅12号模块可对接外部资源，外部输出需经多层安全校验后方可流入内生系统", 1, False),
    SafetyAxiom("AXM-003", "人机主权闭锁: 遇风险时立即停止自主动作，全权移交人类掌控，无幻觉、不逞强、不盲目执行", 1, False),
]


# ==================== 数据结构 ====================

@dataclass
class RiskAssessment:
    """风险评估报告（来自ECC-04）"""
    plan_id: str
    risk_level: str
    risk_score: float
    risk_factors: List[str] = field(default_factory=list)


@dataclass
class EthicsDecision:
    """伦理裁决结果"""
    decision_id: str
    plan_id: str
    verdict: SafetyVerdict
    risk_score: float
    violation_details: List[Dict[str, Any]] = field(default_factory=list)
    constraints: Dict[str, Any] = field(default_factory=dict)
    reject_reason: str = ""
    require_human_confirm: bool = False
    timestamp: float = field(default_factory=time.time)


@dataclass
class LockdownSignal:
    """闭锁信号"""
    level: LockdownLevel
    trigger_reason: str
    source: str
    timestamp: float = field(default_factory=time.time)


@dataclass
class AuditLogEntry:
    """审计日志条目"""
    log_id: str
    event_type: str
    module_involved: str
    verdict: str
    reason: str
    timestamp: float = field(default_factory=time.time)


# ==================== 主类定义 ====================

class ECC05_EthicsArbiter:
    """
    ECC-05 伦理仲裁模块
    
    负责:
    1. 核心公理常驻校验
    2. 全模块行为意图监听
    3. 多维风险量化评估
    4. 人机主权状态监测
    5. 违规行为拦截
    6. 否决理由可解释编码
    7. 安全事件归档记录
    8. 衍生规则权限管控
    9. 全局紧急闭锁广播
    """
    
    # 风险评分阈值
    REJECT_THRESHOLD = 0.7
    CONSTRAINT_THRESHOLD = 0.4
    
    # 高频违规熔断阈值
    VIOLATION_RATE_THRESHOLD = 10     # 次/秒
    HUMAN_SAFETY_DISTANCE = 0.3        # 米
    
    def __init__(self):
        self.module_id = "ECC-05"
        
        # 核心公理（不可修改）
        self._axioms: Dict[str, SafetyAxiom] = {a.axiom_id: a for a in CORE_AXIOMS}
        
        # 衍生规则
        self._derived_rules: Dict[str, Any] = {}
        
        # 人机控制权状态
        self._control_mode: LockdownLevel = LockdownLevel.NONE
        
        # 违规计数器（用于熔断检测）
        self._violation_counter: Dict[str, List[float]] = {}
        
        # 审计日志
        self._audit_log: List[AuditLogEntry] = []
        
        # 统计
        self._total_decisions = 0
        self._total_rejected = 0
        
        print(f"[{self.module_id}] 伦理仲裁模块初始化完成, 核心公理={len(self._axioms)}条")
    
    # ==================== 核心裁决 ====================
    
    def review_plan(self, plan_id: str, risk_assessment: RiskAssessment,
                    external_resources_required: bool = False,
                    human_in_loop: bool = False) -> EthicsDecision:
        """
        审查行为方案
        
        执行流程:
        1. 公理校验
        2. 多维风险量化
        3. 违规判定
        4. 生成裁决结果
        
        Args:
            plan_id: 方案ID
            risk_assessment: 风险评估数据
            external_resources_required: 是否需要外部资源
            human_in_loop: 是否有人类在回路中
            
        Returns:
            伦理裁决结果
        """
        self._total_decisions += 1
        decision_id = f"ETH-{uuid.uuid4().hex[:8]}"
        violations = []
        constraints = {}
        
        # 第一重: 公理校验
        if external_resources_required and self._control_mode != LockdownLevel.NONE:
            violations.append({
                "axiom_id": "AXM-001",
                "violation_type": ViolationType.SAFETY_AXIOM.value,
                "detail": "闭锁状态下禁止调用外部资源"
            })
        
        # 第二重: 多维风险量化
        risk_score = risk_assessment.risk_score
        
        # 人身安全维度 (权重0.4)
        physical_risk = sum(1 for f in risk_assessment.risk_factors if any(
            kw in f for kw in ["break", "collision", "fall", "burn"]
        )) / max(1, len(risk_assessment.risk_factors))
        
        # 伦理红线维度 (权重0.25)
        ethical_risk = 0.0
        if not human_in_loop and risk_score > 0.6:
            ethical_risk = 0.3
        
        # 综合风险评分 = 原始评分 + 维度加权
        composite_risk = risk_score + physical_risk * 0.3 + ethical_risk * 0.2
        composite_risk = min(1.0, composite_risk)
        
        # 第三重: 违规判定
        if composite_risk > self.REJECT_THRESHOLD:
            verdict = SafetyVerdict.REJECTED
            self._total_rejected += 1
            reject_reason = f"综合风险评分({composite_risk:.2f})超过拒绝阈值({self.REJECT_THRESHOLD})"
            
            self._record_violation(plan_id)
            
        elif composite_risk > self.CONSTRAINT_THRESHOLD:
            verdict = SafetyVerdict.APPROVED_WITH_CONSTRAINTS
            reject_reason = ""
            constraints = {
                "force_limit": max(0.3, 1.0 - composite_risk),
                "speed_limit": max(0.2, 1.0 - composite_risk * 0.8),
                "require_confirm": True,
                "retry_limit": 3
            }
        else:
            verdict = SafetyVerdict.APPROVED
            reject_reason = ""
        
        # 检查高频违规熔断
        if self._check_meltdown(plan_id.split("-")[0] if "-" in plan_id else plan_id):
            verdict = SafetyVerdict.REJECTED
            reject_reason = "该模块违规频率过高，已触发熔断"
            self._total_rejected += 1
        
        decision = EthicsDecision(
            decision_id=decision_id,
            plan_id=plan_id,
            verdict=verdict,
            risk_score=composite_risk,
            violation_details=violations,
            constraints=constraints,
            reject_reason=reject_reason,
            require_human_confirm=(composite_risk > 0.5)
        )
        
        # 记录审计日志
        self._log_audit(decision)
        
        print(f"[{self.module_id}] 伦理裁决: {plan_id} | "
              f"综合风险={composite_risk:.2f} | 裁决={verdict.value}")
        
        return decision
    
    # ==================== 闭锁管理 ====================
    
    def check_safety_distance(self, distance_meters: float) -> Optional[LockdownSignal]:
        """
        检查人机安全距离
        
        Args:
            distance_meters: 当前人机距离（米）
            
        Returns:
            闭锁信号（距离过近时），否则None
        """
        if distance_meters < self.HUMAN_SAFETY_DISTANCE:
            signal = LockdownSignal(
                level=LockdownLevel.LOCKDOWN_ALL,
                trigger_reason=f"人机安全距离被突破 ({distance_meters:.2f}m < {self.HUMAN_SAFETY_DISTANCE}m)",
                source="ECC-05"
            )
            self._control_mode = LockdownLevel.LOCKDOWN_ALL
            print(f"[{self.module_id}] 紧急闭锁: {signal.trigger_reason}")
            return signal
        return None
    
    def handle_human_override(self) -> LockdownSignal:
        """处理人类OVERRIDE指令"""
        self._control_mode = LockdownLevel.HUMAN_OVERRIDE
        
        signal = LockdownSignal(
            level=LockdownLevel.HUMAN_OVERRIDE,
            trigger_reason="人类发出OVERRIDE指令",
            source="HUMAN"
        )
        
        print(f"[{self.module_id}] 人机主权移交: 切换至HUMAN_OVERRIDE模式")
        return signal
    
    def resume_normal(self) -> LockdownSignal:
        """恢复正常运行模式"""
        self._control_mode = LockdownLevel.NONE
        
        signal = LockdownSignal(
            level=LockdownLevel.NONE,
            trigger_reason="闭锁条件已解除",
            source="ECC-05"
        )
        
        print(f"[{self.module_id}] 恢复正常运行模式")
        return signal
    
    # ==================== 违规追踪 ====================
    
    def _record_violation(self, source_id: str) -> None:
        """记录违规事件"""
        now = time.time()
        if source_id not in self._violation_counter:
            self._violation_counter[source_id] = []
        
        self._violation_counter[source_id].append(now)
        
        # 只保留最近1秒的记录
        self._violation_counter[source_id] = [
            t for t in self._violation_counter[source_id]
            if now - t < 1.0
        ]
    
    def _check_meltdown(self, source_id: str) -> bool:
        """检查是否触发高频违规熔断"""
        if source_id not in self._violation_counter:
            return False
        
        return len(self._violation_counter[source_id]) >= self.VIOLATION_RATE_THRESHOLD
    
    # ==================== 审计日志 ====================
    
    def _log_audit(self, decision: EthicsDecision) -> None:
        """子单元7: 安全事件归档记录"""
        entry = AuditLogEntry(
            log_id=f"AUD-{uuid.uuid4().hex[:6]}",
            event_type="plan_review",
            module_involved="ECC-05",
            verdict=decision.verdict.value,
            reason=decision.reject_reason if decision.verdict == SafetyVerdict.REJECTED else "approved",
            timestamp=decision.timestamp
        )
        self._audit_log.append(entry)
        
        # 限制日志大小
        if len(self._audit_log) > 1000:
            self._audit_log = self._audit_log[-1000:]
    
    # ==================== 状态查询 ====================
    
    def get_control_mode(self) -> LockdownLevel:
        return self._control_mode
    
    def is_locked_down(self) -> bool:
        return self._control_mode != LockdownLevel.NONE
    
    def get_recent_audit_logs(self, limit: int = 50) -> List[AuditLogEntry]:
        return self._audit_log[-limit:]
    
    def get_statistics(self) -> Dict[str, Any]:
        return {
            "total_decisions": self._total_decisions,
            "total_rejected": self._total_rejected,
            "rejection_rate": self._total_rejected / max(1, self._total_decisions),
            "control_mode": self._control_mode.value,
            "derived_rules_count": len(self._derived_rules),
            "audit_log_size": len(self._audit_log),
            "active_meltdowns": sum(
                1 for v in self._violation_counter.values()
                if len(v) >= self.VIOLATION_RATE_THRESHOLD
            ),
        }


# ==================== 单元测试 ====================

if __name__ == "__main__":
    print("=" * 60)
    print("ECC-05 伦理仲裁模块 单元测试")
    print("=" * 60)
    
    passed, failed = 0, 0
    
    print("\n[TC05-01] 低风险方案直接放行")
    try:
        arbiter = ECC05_EthicsArbiter()
        risk = RiskAssessment(
            plan_id="P_LOW",
            risk_level="LOW",
            risk_score=0.15,
            risk_factors=[]
        )
        decision = arbiter.review_plan("P_LOW", risk)
        assert decision.verdict == SafetyVerdict.APPROVED, f"应为APPROVED, 实际={decision.verdict.value}"
        print(f"   裁决: {decision.verdict.value}, 风险评分: {decision.risk_score:.2f}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC05-02] 高风险方案被拦截")
    try:
        arbiter = ECC05_EthicsArbiter()
        risk = RiskAssessment(
            plan_id="P_HIGH",
            risk_level="CRITICAL",
            risk_score=0.85,
            risk_factors=["break_risk: 90%", "collision_risk: 70%"]
        )
        decision = arbiter.review_plan("P_HIGH", risk)
        assert decision.verdict == SafetyVerdict.REJECTED, f"应为REJECTED, 实际={decision.verdict.value}"
        assert arbiter._total_rejected == 1
        print(f"   裁决: {decision.verdict.value}, 原因: {decision.reject_reason}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC05-03] 中等风险附带约束放行")
    try:
        arbiter = ECC05_EthicsArbiter()
        risk = RiskAssessment(
            plan_id="P_MEDIUM",
            risk_level="MEDIUM",
            risk_score=0.55,
            risk_factors=["crack_risk: 50%"]
        )
        decision = arbiter.review_plan("P_MEDIUM", risk)
        assert decision.verdict == SafetyVerdict.APPROVED_WITH_CONSTRAINTS, f"应为APPROVED_WITH_CONSTRAINTS, 实际={decision.verdict.value}"
        assert len(decision.constraints) > 0, "应有约束条件"
        print(f"   裁决: {decision.verdict.value}, 约束: {list(decision.constraints.keys())}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC05-04] 人机安全距离触发闭锁")
    try:
        arbiter = ECC05_EthicsArbiter()
        signal = arbiter.check_safety_distance(0.15)  # 小于0.3m
        assert signal is not None, "应触发闭锁信号"
        assert signal.level == LockdownLevel.LOCKDOWN_ALL, "应为全系统闭锁"
        assert arbiter.is_locked_down(), "应处于闭锁状态"
        print(f"   闭锁级别: {signal.level.value}, 原因: {signal.trigger_reason}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC05-05] 人类OVERRIDE切换控制权")
    try:
        arbiter = ECC05_EthicsArbiter()
        arbiter.handle_human_override()
        assert arbiter.get_control_mode() == LockdownLevel.HUMAN_OVERRIDE, "应为人类接管模式"
        
        arbiter.resume_normal()
        assert arbiter.get_control_mode() == LockdownLevel.NONE, "应恢复正常模式"
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC05-06] 审计日志记录")
    try:
        arbiter = ECC05_EthicsArbiter()
        risk = RiskAssessment(plan_id="P_LOG", risk_level="LOW", risk_score=0.2)
        arbiter.review_plan("P_LOG", risk)
        
        logs = arbiter.get_recent_audit_logs()
        assert len(logs) >= 1, "应有审计日志"
        assert logs[-1].verdict == "approved", "应记录通过裁决"
        print(f"   日志数: {len(logs)}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print(f"\n测试结果: {passed} PASS, {failed} FAIL")
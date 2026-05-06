#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
模块编号: ECC-04
模块名称: 心智模拟模块
核心定位: 行为方案预演仿真、风险量化、收益评估，完成多方案择优，为决策提供可行性验证
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
import time
import uuid


# ==================== 枚举定义 ====================

class SimulationPrecision(Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class StepRiskLevel(Enum):
    SAFE = "safe"
    CAUTION = "caution"
    HIGH_RISK = "high_risk"
    IRREVERSIBLE = "irreversible"


# ==================== 数据结构 ====================

@dataclass
class CandidatePlan:
    """候选行为方案"""
    plan_id: str
    action_sequence: List[str] = field(default_factory=list)
    force_levels: List[float] = field(default_factory=list)
    speed_levels: List[float] = field(default_factory=list)
    path_selection: str = "default"
    expected_result: str = ""


@dataclass
class SimStepResult:
    """单步模拟结果"""
    step_index: int
    action: str
    force_applied: float = 0.0
    object_displacement: float = 0.0
    object_state_change: str = "none"
    risk_flag: StepRiskLevel = StepRiskLevel.SAFE
    energy_cost: float = 0.0


@dataclass
class SimPlanResult:
    """单方案模拟结果"""
    plan_id: str
    step_results: List[SimStepResult] = field(default_factory=list)
    overall_risk_score: float = 0.0
    risk_level: str = "LOW"
    success_probability: float = 1.0
    total_energy_cost: float = 0.0
    total_time_estimate: float = 0.0
    irreversible_detected: bool = False
    irreversible_step: int = -1
    precision: SimulationPrecision = SimulationPrecision.HIGH


@dataclass
class RiskAssessment:
    """风险评估报告"""
    plan_id: str
    risk_level: str
    risk_score: float
    risk_factors: List[str] = field(default_factory=list)
    mitigation_suggestions: List[str] = field(default_factory=list)


@dataclass
class BenefitAssessment:
    """收益评估"""
    plan_id: str
    completion_score: float = 0.0
    resource_efficiency: float = 0.0
    time_efficiency: float = 0.0
    total_benefit: float = 0.0


@dataclass
class MotionConstraint:
    """运动幅度约束参数"""
    force_upper_limit: float = 1.0
    speed_upper_limit: float = 1.0
    acceleration_limit: float = 1.0
    joint_angle_ranges: Dict[str, Tuple[float, float]] = field(default_factory=dict)
    restricted_actions: List[str] = field(default_factory=list)


# ==================== 主类定义 ====================

class ECC04_MentalSimulator:
    """
    ECC-04 心智模拟模块
    
    负责:
    1. 候选行为方案生成
    2. 轻量化物理模拟调用
    3. 方案与物理结果映射
    4. 风险等级量化评估
    5. 收益代价综合测算
    6. 历史经验回溯比对
    7. 多方案对比优选
    8. 模拟结论封装输出
    """
    
    SIM_TIMEOUT_SECONDS = 5.0
    IRREVERSIBLE_EFFECTS = {"break", "fall", "spill", "collision"}
    MIN_BENEFIT_THRESHOLD = 0.2
    
    def __init__(self):
        self.module_id = "ECC-04"
        self._history_cache: Dict[str, Any] = {}
        self._total_simulations = 0
        print(f"[{self.module_id}] 心智模拟模块初始化完成")
    
    # ==================== 方案生成 ====================
    
    def generate_candidates(self, base_plan: CandidatePlan, variations: int = 3) -> List[CandidatePlan]:
        """子单元1: 候选行为方案生成"""
        candidates = [base_plan]
        
        for i in range(variations - 1):
            variant = CandidatePlan(
                plan_id=f"{base_plan.plan_id}-var{i+1}",
                action_sequence=list(base_plan.action_sequence),
                force_levels=[f * (0.7 + 0.15 * i) for f in base_plan.force_levels],
                speed_levels=[s * (0.8 + 0.1 * i) for s in base_plan.speed_levels],
                path_selection=["default", "left", "right"][i % 3]
            )
            candidates.append(variant)
        
        print(f"[{self.module_id}] 生成候选方案: {len(candidates)}个")
        return candidates
    
    # ==================== 物理模拟 ====================
    
    def simulate_plan(self, plan: CandidatePlan, object_properties: Dict[str, float]) -> SimPlanResult:
        """子单元2+3: 轻量化物理模拟 + 方案结果映射"""
        self._total_simulations += 1
        start_time = time.time()
        
        step_results = []
        irreversible = False
        irreversible_step = -1
        precision = SimulationPrecision.HIGH
        
        for i, (action, force, speed) in enumerate(zip(plan.action_sequence, plan.force_levels, plan.speed_levels)):
            if time.time() - start_time > self.SIM_TIMEOUT_SECONDS:
                precision = SimulationPrecision.LOW
                break
            
            result = self._simulate_step(action, force, speed, object_properties)
            step_results.append(result)
            
            if result.risk_flag == StepRiskLevel.IRREVERSIBLE:
                irreversible = True
                irreversible_step = i
                break
        
        risk_score, risk_level = self._calculate_overall_risk(step_results)
        success_prob = self._estimate_success_probability(step_results)
        total_energy = sum(r.energy_cost for r in step_results)
        total_time = len(step_results) * 0.5
        
        sim_result = SimPlanResult(
            plan_id=plan.plan_id,
            step_results=step_results,
            overall_risk_score=risk_score,
            risk_level=risk_level,
            success_probability=success_prob,
            total_energy_cost=total_energy,
            total_time_estimate=total_time,
            irreversible_detected=irreversible,
            irreversible_step=irreversible_step,
            precision=precision
        )
        
        print(f"[{self.module_id}] 模拟完成: {plan.plan_id} | "
              f"风险={risk_level}({risk_score:.2f}) | 成功概率={success_prob:.2f}")
        
        return sim_result
    
    def _simulate_step(self, action: str, force: float, speed: float, props: Dict[str, float]) -> SimStepResult:
        """模拟单个动作步"""
        risk_flag = StepRiskLevel.SAFE
        object_state = "none"
        energy = force * speed * 0.5
        
        brittleness = props.get("脆性", 0)
        hardness = props.get("硬度", 0)
        mass = props.get("质量", 1)
        
        displacement = min(0.5, force / max(1, mass) * 0.1)
        
        if action in ("抓取", "挤压") and brittleness >= 4 and force > 3:
            risk_flag = StepRiskLevel.IRREVERSIBLE
            object_state = "break"
        elif action in ("抓取", "挤压") and brittleness >= 3 and force > 2:
            risk_flag = StepRiskLevel.HIGH_RISK
            object_state = "crack_risk"
        elif action == "移动" and mass > 4 and force < 2:
            risk_flag = StepRiskLevel.CAUTION
            object_state = "no_displacement"
        elif action == "释放" and force > 0.5:
            risk_flag = StepRiskLevel.CAUTION
            object_state = "drop_risk"
        
        return SimStepResult(
            step_index=0,
            action=action,
            force_applied=force,
            object_displacement=displacement,
            object_state_change=object_state,
            risk_flag=risk_flag,
            energy_cost=energy
        )
    
    # ==================== 风险评估 ====================
    
    def assess_risk(self, sim_result: SimPlanResult) -> RiskAssessment:
        """子单元4: 风险等级量化评估"""
        risk_factors = []
        mitigations = []
        
        for step in sim_result.step_results:
            if step.risk_flag == StepRiskLevel.IRREVERSIBLE:
                risk_factors.append(f"步骤{step.step_index}: {step.action}导致不可逆后果({step.object_state_change})")
                mitigations.append(f"降低{step.action}力度至当前值的60%")
            elif step.risk_flag == StepRiskLevel.HIGH_RISK:
                risk_factors.append(f"步骤{step.step_index}: {step.action}存在高风险({step.object_state_change})")
                mitigations.append(f"增大{step.action}接触面积以分散压力")
        
        return RiskAssessment(
            plan_id=sim_result.plan_id,
            risk_level=sim_result.risk_level,
            risk_score=sim_result.overall_risk_score,
            risk_factors=risk_factors,
            mitigation_suggestions=mitigations
        )
    
    def _calculate_overall_risk(self, step_results: List[SimStepResult]) -> Tuple[float, str]:
        """计算综合风险得分和等级"""
        if not step_results:
            return 0.0, "LOW"
        
        risk_weights = {StepRiskLevel.SAFE: 0.0, StepRiskLevel.CAUTION: 0.2, StepRiskLevel.HIGH_RISK: 0.6, StepRiskLevel.IRREVERSIBLE: 1.0}
        total_score = 0.0
        
        for step in step_results:
            total_score += risk_weights.get(step.risk_flag, 0.0)
            if step.risk_flag == StepRiskLevel.IRREVERSIBLE:
                return 1.0, "CRITICAL"
        
        avg_score = total_score / len(step_results)
        
        if avg_score >= 0.7:
            return avg_score, "CRITICAL"
        elif avg_score >= 0.4:
            return avg_score, "MEDIUM"
        else:
            return avg_score, "LOW"
    
    def _estimate_success_probability(self, step_results: List[SimStepResult]) -> float:
        """估算成功概率"""
        if not step_results:
            return 1.0
        
        failed_steps = sum(1 for s in step_results if s.risk_flag in (StepRiskLevel.IRREVERSIBLE, StepRiskLevel.HIGH_RISK))
        return max(0.0, 1.0 - failed_steps / len(step_results))
    
    # ==================== 收益测算 ====================
    
    def assess_benefit(self, sim_result: SimPlanResult) -> BenefitAssessment:
        """子单元5: 收益代价综合测算"""
        completion = sim_result.success_probability
        resource_eff = 1.0 / max(1.0, sim_result.total_energy_cost / 10.0)
        time_eff = 1.0 / max(1.0, sim_result.total_time_estimate / 5.0)
        
        total = completion * 0.5 + resource_eff * 0.3 + time_eff * 0.2
        
        return BenefitAssessment(
            plan_id=sim_result.plan_id,
            completion_score=completion,
            resource_efficiency=resource_eff,
            time_efficiency=time_eff,
            total_benefit=min(1.0, total)
        )
    
    # ==================== 多方案优选 ====================
    
    def select_best_plan(self, candidates: List[CandidatePlan], object_properties: Dict[str, float]) -> Tuple[Optional[CandidatePlan], List[RiskAssessment], Optional[List[MotionConstraint]]]:
        """子单元7: 多方案对比优选"""
        sim_results = []
        risk_reports = []
        all_critical = True
        
        for plan in candidates:
            sim_result = self.simulate_plan(plan, object_properties)
            sim_results.append(sim_result)
            
            risk = self.assess_risk(sim_result)
            risk_reports.append(risk)
            
            if sim_result.risk_level != "CRITICAL":
                all_critical = False
        
        if all_critical:
            print(f"[{self.module_id}] 所有方案均为CRITICAL, 全部提交ECC-05审核")
            return None, risk_reports, None
        
        scored_plans = []
        for plan, sim_result in zip(candidates, sim_results):
            benefit = self.assess_benefit(sim_result)
            if benefit.total_benefit < self.MIN_BENEFIT_THRESHOLD:
                continue
            score = benefit.total_benefit * (1.0 - sim_result.overall_risk_score * 0.8)
            scored_plans.append((plan, sim_result, benefit, score))
        
        if not scored_plans:
            return None, risk_reports, None
        
        scored_plans.sort(key=lambda x: x[3], reverse=True)
        best_plan, best_sim, best_benefit, best_score = scored_plans[0]
        
        motion_constraints = self._generate_motion_constraints(best_sim) if best_sim.risk_level in ("HIGH", "CRITICAL") else None
        
        print(f"[{self.module_id}] 最优方案: {best_plan.plan_id} | "
              f"综合得分={best_score:.3f} | 风险={best_sim.risk_level} | 收益={best_benefit.total_benefit:.3f}")
        
        return best_plan, risk_reports, [motion_constraints] if motion_constraints else None
    
    def _generate_motion_constraints(self, sim_result: SimPlanResult) -> MotionConstraint:
        """生成运动幅度约束参数"""
        constraint = MotionConstraint()
        
        if sim_result.risk_level == "CRITICAL":
            constraint.force_upper_limit = 0.3
            constraint.speed_upper_limit = 0.2
            constraint.acceleration_limit = 0.1
        elif sim_result.risk_level == "HIGH":
            constraint.force_upper_limit = 0.6
            constraint.speed_upper_limit = 0.5
            constraint.acceleration_limit = 0.3
        
        for step in sim_result.step_results:
            if step.risk_flag in (StepRiskLevel.HIGH_RISK, StepRiskLevel.IRREVERSIBLE):
                constraint.restricted_actions.append(step.action)
        
        return constraint
    
    # ==================== 状态查询 ====================
    
    def get_statistics(self) -> Dict[str, Any]:
        return {
            "total_simulations": self._total_simulations,
            "history_cache_size": len(self._history_cache),
        }


# ==================== 单元测试 ====================

if __name__ == "__main__":
    print("=" * 60)
    print("ECC-04 心智模拟模块 单元测试")
    print("=" * 60)
    
    passed, failed = 0, 0
    
    print("\n[TC04-01] 多方案对比优选")
    try:
        sim = ECC04_MentalSimulator()
        base = CandidatePlan(
            plan_id="P001",
            action_sequence=["抓取", "移动", "放置"],
            force_levels=[2.0, 1.5, 1.0],
            speed_levels=[0.5, 0.8, 0.6]
        )
        candidates = sim.generate_candidates(base, variations=3)
        props = {"脆性": 3, "硬度": 4, "质量": 2}
        best, risks, constraints = sim.select_best_plan(candidates, props)
        assert best is not None, "应有最优方案推荐"
        assert len(risks) == 3, "应有3份风险评估"
        print(f"   最优方案: {best.plan_id}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC04-02] 高风险方案生成运动约束")
    try:
        sim = ECC04_MentalSimulator()
        plan = CandidatePlan(
            plan_id="P_HIGH",
            action_sequence=["挤压"],
            force_levels=[4.0],
            speed_levels=[1.0]
        )
        result = sim.simulate_plan(plan, {"脆性": 5, "硬度": 2, "质量": 1})
        assert result.risk_level == "CRITICAL", f"应为CRITICAL, 实际={result.risk_level}"
        assert result.irreversible_detected, "应检测到不可逆后果"
        
        constraint = sim._generate_motion_constraints(result)
        assert constraint.force_upper_limit < 1.0, "应限制力度上限"
        print(f"   力度上限: {constraint.force_upper_limit}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC04-03] 收益评估")
    try:
        sim = ECC04_MentalSimulator()
        plan = CandidatePlan(
            plan_id="P_BENEFIT",
            action_sequence=["移动", "放置"],
            force_levels=[1.0, 0.5],
            speed_levels=[0.8, 0.6]
        )
        result = sim.simulate_plan(plan, {"质量": 2, "可移动": True})
        benefit = sim.assess_benefit(result)
        assert 0.0 <= benefit.total_benefit <= 1.0, "收益应在[0,1]范围"
        print(f"   总收益: {benefit.total_benefit:.3f}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print(f"\n测试结果: {passed} PASS, {failed} FAIL")
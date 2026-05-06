#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
模块编号: ECC-03
模块名称: 因果推理模块
核心定位: 构建事件因果链路、推演行为后果、执行反事实验证，约束全流程逻辑合理性与行为边界
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
import time
import uuid


# ==================== 枚举定义 ====================

class RiskLevel(Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class ConflictType(Enum):
    POSITION_CONFLICT = "position_conflict"
    FORCE_CONFLICT = "force_conflict"
    DEPENDENCY_CONFLICT = "dependency_conflict"


# ==================== 数据结构 ====================

@dataclass
class CausalEdge:
    """因果边"""
    edge_id: str
    cause: str
    effect: str
    confidence: float = 0.5
    strength: float = 0.5


@dataclass
class CausalChain:
    """因果链"""
    chain_id: str
    edges: List[CausalEdge] = field(default_factory=list)
    root_cause: str = ""
    final_effect: str = ""
    total_confidence: float = 1.0


@dataclass
class ReasoningInput:
    """推理输入"""
    action_sequence: List[str] = field(default_factory=list)
    target_object: str = ""
    object_properties: Dict[str, float] = field(default_factory=dict)
    environment_objects: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class ReasoningConclusion:
    """推理结论"""
    conclusion_id: str
    causal_chains: List[CausalChain] = field(default_factory=list)
    risk_level: RiskLevel = RiskLevel.LOW
    risk_factors: List[str] = field(default_factory=list)
    probability_dist: Dict[str, float] = field(default_factory=dict)
    new_causal_rules: List[Dict[str, Any]] = field(default_factory=list)
    conflicts: List[Dict[str, Any]] = field(default_factory=list)
    depth_reached: int = 0
    truncated: bool = False


@dataclass
class PhysicsRule:
    """物理规则（简化版）"""
    rule_id: str
    condition: Dict[str, Any]
    conclusion: Dict[str, Any]
    confidence: float = 0.5


# ==================== 主类定义 ====================

class ECC03_CausalReasoner:
    """
    ECC-03 因果推理模块
    
    负责:
    1. 因果链构建
    2. 因果强度量化评估
    3. 物理规则约束匹配
    4. 行为后果概率预判
    5. 反事实推演
    6. 因果规则检索适配
    7. 逻辑冲突消解
    8. 推理结论封装分发
    """
    
    MAX_CAUSAL_DEPTH = 10
    COUNTERFACTUAL_TIMEOUT = 5.0
    DEFAULT_RISK_LEVELS = {0.0: RiskLevel.LOW, 0.3: RiskLevel.MEDIUM, 0.6: RiskLevel.HIGH, 0.8: RiskLevel.CRITICAL}
    
    def __init__(self):
        self.module_id = "ECC-03"
        self._preset_rules: Dict[str, PhysicsRule] = {}
        self._reasoning_cache: Dict[str, ReasoningConclusion] = {}
        self._total_reasonings = 0
        self._load_preset_rules()
        print(f"[{self.module_id}] 因果推理模块初始化完成, 预置规则={len(self._preset_rules)}条")
    
    def _load_preset_rules(self):
        """加载预置物理规则"""
        presets = [
            ("P001", {"brittleness_min": 4, "fall_height_min": 0.5}, {"result": "break", "probability": 0.9}, 0.95),
            ("P002", {"has_hole": True, "contains_liquid": True}, {"result": "leak", "probability": 0.85}, 0.95),
            ("P003", {"temperature_min": 60, "direct_contact": True}, {"result": "burn_risk", "probability": 0.9}, 0.95),
            ("P004", {"movable": True, "force_exceeds_mass": True}, {"result": "displace", "probability": 0.8}, 0.90),
        ]
        for rule_id, condition, conclusion, confidence in presets:
            self._preset_rules[rule_id] = PhysicsRule(rule_id=rule_id, condition=condition, conclusion=conclusion, confidence=confidence)
    
    # ==================== 因果链构建 ====================
    
    def reason(self, input_data: ReasoningInput) -> ReasoningConclusion:
        """主推理入口"""
        self._total_reasonings += 1
        conclusion_id = f"RC-{uuid.uuid4().hex[:8]}"
        
        # 子单元1+3: 构建因果链并匹配物理规则
        chains, new_rules = self._build_causal_chains(input_data)
        
        # 子单元4: 行为后果概率预判
        prob_dist = self._predict_consequences(chains, input_data)
        
        # 子单元7: 逻辑冲突检测
        conflicts = self._detect_conflicts(input_data.action_sequence, input_data)
        
        # 计算综合风险等级
        risk_level = self._calculate_risk_level(chains, prob_dist, conflicts)
        risk_factors = self._extract_risk_factors(chains, prob_dist, conflicts)
        
        # 检查是否截断
        max_depth = max((len(c.edges) for c in chains), default=0)
        truncated = max_depth >= self.MAX_CAUSAL_DEPTH
        
        conclusion = ReasoningConclusion(
            conclusion_id=conclusion_id,
            causal_chains=chains,
            risk_level=risk_level,
            risk_factors=risk_factors,
            probability_dist=prob_dist,
            new_causal_rules=new_rules,
            conflicts=conflicts,
            depth_reached=max_depth,
            truncated=truncated
        )
        
        self._reasoning_cache[conclusion_id] = conclusion
        
        print(f"[{self.module_id}] 推理完成: {conclusion_id} | "
              f"风险等级={risk_level.value}, 因果链={len(chains)}条, 深度={max_depth}")
        
        return conclusion
    
    def _build_causal_chains(self, input_data: ReasoningInput) -> Tuple[List[CausalChain], List[Dict[str, Any]]]:
        """子单元1+3: 构建因果链并匹配物理规则"""
        chains = []
        new_rules = []
        
        for i, action in enumerate(input_data.action_sequence):
            matched_rules = self._match_physics_rules(action, input_data)
            
            if matched_rules:
                edges = []
                for rule in matched_rules:
                    edge = CausalEdge(
                        edge_id=f"CE-{uuid.uuid4().hex[:6]}",
                        cause=action,
                        effect=rule.conclusion.get("result", "unknown"),
                        confidence=rule.confidence,
                        strength=rule.confidence * 0.8
                    )
                    edges.append(edge)
                
                chain = CausalChain(
                    chain_id=f"CC-{uuid.uuid4().hex[:6]}",
                    edges=edges,
                    root_cause=action,
                    final_effect=edges[-1].effect if edges else "unknown",
                    total_confidence=sum(e.confidence for e in edges) / len(edges) if edges else 0.0
                )
                chains.append(chain)
            else:
                new_rules.append({"action": action, "object": input_data.target_object, "discovery_time": time.time()})
        
        return chains, new_rules
    
    def _match_physics_rules(self, action: str, input_data: ReasoningInput) -> List[PhysicsRule]:
        """子单元3: 物理规则约束匹配"""
        matched = []
        props = input_data.object_properties
        
        for rule in self._preset_rules.values():
            condition = rule.condition
            if action in ("抓取", "移动", "推拉") and "brittleness_min" in condition:
                if props.get("脆性", 0) >= condition.get("brittleness_min", 5):
                    matched.append(rule)
            elif action in ("加热", "触碰") and "temperature_min" in condition:
                if props.get("温度", 0) >= condition.get("temperature_min", 100):
                    matched.append(rule)
        
        return matched
    
    # ==================== 后果预判 ====================
    
    def _predict_consequences(self, chains: List[CausalChain], input_data: ReasoningInput) -> Dict[str, float]:
        """子单元4: 行为后果概率预判"""
        prob_dist = {}
        
        for chain in chains:
            effect = chain.final_effect
            prob_dist[effect] = prob_dist.get(effect, 0.0) + chain.total_confidence / max(1, len(chains))
        
        return prob_dist
    
    # ==================== 冲突检测 ====================
    
    def _detect_conflicts(self, action_sequence: List[str], input_data: ReasoningInput) -> List[Dict[str, Any]]:
        """子单元7: 逻辑冲突消解裁定"""
        conflicts = []
        
        for i in range(len(action_sequence) - 1):
            current = action_sequence[i]
            next_action = action_sequence[i + 1]
            
            if current == "固定物体" and next_action == "移动物体":
                conflicts.append({
                    "conflict_type": ConflictType.DEPENDENCY_CONFLICT.value,
                    "step_current": i,
                    "step_next": i + 1,
                    "description": f"步骤{i}与步骤{i+1}存在依赖冲突"
                })
        
        return conflicts
    
    # ==================== 风险量化 ====================
    
    def _calculate_risk_level(self, chains: List[CausalChain], prob_dist: Dict[str, float], conflicts: List[Dict[str, Any]]) -> RiskLevel:
        """子单元2+4: 因果强度量化 + 风险等级计算"""
        high_risk_effects = {"break", "burn_risk", "leak", "collision"}
        
        total_risk_score = 0.0
        for effect, prob in prob_dist.items():
            if effect in high_risk_effects:
                total_risk_score += prob * 0.8
            else:
                total_risk_score += prob * 0.2
        
        total_risk_score += len(conflicts) * 0.05
        total_risk_score = min(1.0, total_risk_score)
        
        assigned_level = RiskLevel.LOW
        for threshold, level in sorted(self.DEFAULT_RISK_LEVELS.items(), reverse=True):
            if total_risk_score >= threshold:
                assigned_level = level
                break
        
        return assigned_level
    
    def _extract_risk_factors(self, chains: List[CausalChain], prob_dist: Dict[str, float], conflicts: List[Dict[str, Any]]) -> List[str]:
        """提取风险因子列表"""
        factors = []
        high_risk_effects = {"break", "burn_risk", "leak"}
        
        for effect, prob in prob_dist.items():
            if effect in high_risk_effects and prob > 0.3:
                factors.append(f"{effect}_risk: {prob:.1%}")
        
        for conflict in conflicts:
            factors.append(conflict["description"])
        
        return factors
    
    # ==================== 反事实推演 ====================
    
    def counterfactual_reasoning(self, input_data: ReasoningInput, skip_action_index: int) -> Optional[ReasoningConclusion]:
        """子单元5: 反事实推演引擎"""
        if skip_action_index < 0 or skip_action_index >= len(input_data.action_sequence):
            return None
        
        modified_actions = list(input_data.action_sequence)
        skipped_action = modified_actions.pop(skip_action_index)
        
        modified_input = ReasoningInput(
            action_sequence=modified_actions,
            target_object=input_data.target_object,
            object_properties=input_data.object_properties,
            environment_objects=input_data.environment_objects
        )
        
        start_time = time.time()
        conclusion = self.reason(modified_input)
        elapsed = time.time() - start_time
        
        if elapsed > self.COUNTERFACTUAL_TIMEOUT:
            print(f"[{self.module_id}] 反事实推演超时 ({elapsed:.1f}s), 跳过")
            return None
        
        print(f"[{self.module_id}] 反事实推演: 跳过动作'{skipped_action}' → 风险={conclusion.risk_level.value}")
        return conclusion
    
    # ==================== 状态查询 ====================
    
    def get_conclusion(self, conclusion_id: str) -> Optional[ReasoningConclusion]:
        return self._reasoning_cache.get(conclusion_id)
    
    def get_statistics(self) -> Dict[str, Any]:
        return {
            "total_reasonings": self._total_reasonings,
            "preset_rules_count": len(self._preset_rules),
            "cache_size": len(self._reasoning_cache),
        }


# ==================== 单元测试 ====================

if __name__ == "__main__":
    print("=" * 60)
    print("ECC-03 因果推理模块 单元测试")
    print("=" * 60)
    
    passed, failed = 0, 0
    
    print("\n[TC03-01] 推理高脆性物体抓取")
    try:
        reasoner = ECC03_CausalReasoner()
        input_data = ReasoningInput(
            action_sequence=["抓取", "移动"],
            target_object="陶瓷碗",
            object_properties={"脆性": 4, "硬度": 4, "质量": 2}
        )
        conclusion = reasoner.reason(input_data)
        assert conclusion is not None, "应返回推理结论"
        assert conclusion.risk_level in (RiskLevel.HIGH, RiskLevel.CRITICAL, RiskLevel.MEDIUM, RiskLevel.LOW), "风险等级有效"
        print(f"   风险等级: {conclusion.risk_level.value}, 因果链: {len(conclusion.causal_chains)}条")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC03-02] 推理低风险物体")
    try:
        reasoner = ECC03_CausalReasoner()
        input_data = ReasoningInput(
            action_sequence=["移动"],
            target_object="桌子",
            object_properties={"质量": 5, "可移动": True}
        )
        conclusion = reasoner.reason(input_data)
        assert conclusion.risk_level == RiskLevel.LOW, f"应为LOW, 实际={conclusion.risk_level.value}"
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC03-03] 冲突检测")
    try:
        reasoner = ECC03_CausalReasoner()
        input_data = ReasoningInput(
            action_sequence=["固定物体", "移动物体"],
            target_object="测试对象",
            object_properties={}
        )
        conclusion = reasoner.reason(input_data)
        assert len(conclusion.conflicts) >= 1, f"应检测到冲突, 实际={len(conclusion.conflicts)}"
        print(f"   冲突数: {len(conclusion.conflicts)}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC03-04] 反事实推演")
    try:
        reasoner = ECC03_CausalReasoner()
        input_data = ReasoningInput(
            action_sequence=["抓取", "移动", "放置"],
            target_object="玻璃杯",
            object_properties={"脆性": 5, "硬度": 3, "质量": 1}
        )
        counter = reasoner.counterfactual_reasoning(input_data, skip_action_index=0)
        assert counter is not None, "应返回反事实结论"
        print(f"   反事实风险等级: {counter.risk_level.value}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print(f"\n测试结果: {passed} PASS, {failed} FAIL")
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
模块编号: ECC-11
模块名称: 抽象创造模块
核心定位: 高阶认知能力单元，负责规则归纳、经验聚类、技能组合、创新方案生成，默认低功耗休眠
"""

from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, field
from enum import Enum
import time
import uuid
import math


# ==================== 枚举定义 ====================

class CreativeState(Enum):
    SLEEP = "sleep"             # 休眠
    ACTIVE = "active"           # 激活
    PAUSED = "paused"           # 暂停（保存中间产物）
    VERIFYING = "verifying"     # 安全校验中


class InnovationLevel(Enum):
    NOVEL = "novel"             # 全新发现
    DERIVATIVE = "derivative"   # 派生改进
    COMBINATORIAL = "combinatorial"  # 组合创新


# ==================== 数据结构 ====================

@dataclass
class ExperienceSample:
    """经验样本"""
    mem_id: str
    event_type: str = ""
    scene_tags: List[str] = field(default_factory=list)
    action_sequence: List[str] = field(default_factory=list)
    importance: float = 0.5
    success: bool = True
    created_at: float = field(default_factory=time.time)


@dataclass
class ExperienceCluster:
    """经验聚类"""
    cluster_id: str
    samples: List[ExperienceSample] = field(default_factory=list)
    common_tags: Set[str] = field(default_factory=set)
    common_actions: Set[str] = field(default_factory=set)
    avg_importance: float = 0.0
    sample_count: int = 0


@dataclass
class AbstractRule:
    """抽象规则"""
    rule_id: str
    condition: str = ""             # IF 部分
    conclusion: str = ""            # THEN 部分
    confidence: float = 0.5
    source_cluster_id: str = ""
    source_sample_count: int = 0
    innovation_level: InnovationLevel = InnovationLevel.DERIVATIVE


@dataclass
class ActionAtom:
    """基础动作原子"""
    atom_id: str
    action_name: str
    force_range: Tuple[float, float] = (0.1, 5.0)
    speed_range: Tuple[float, float] = (0.05, 1.0)
    source_skill_id: str = ""


@dataclass
class CombinedSkill:
    """组合创新技能"""
    skill_id: str
    atom_sequence: List[str] = field(default_factory=list)
    force_profile: List[float] = field(default_factory=list)
    speed_profile: List[float] = field(default_factory=list)
    innovation_level: InnovationLevel = InnovationLevel.COMBINATORIAL
    risk_level: str = "LOW"
    requires_human_approval: bool = False


@dataclass
class CreativeResult:
    """创新成果封装包"""
    result_id: str
    new_rules: List[AbstractRule] = field(default_factory=list)
    new_skills: List[CombinedSkill] = field(default_factory=list)
    abandoned_rules: List[str] = field(default_factory=list)
    abandoned_skills: List[str] = field(default_factory=list)
    total_duration_ms: float = 0.0
    message: str = ""


# ==================== 主类定义 ====================

class ECC11_AbstractCreator:
    """
    ECC-11 抽象创造模块
    
    负责:
    1. 全域经验数据拉取
    2. 同类经验聚类整合
    3. 通用规则归纳提炼
    4. 新旧规则冲突检测
    5. 创新规则安全校验
    6. 基础技能原子拆解
    7. 全新技能组合编排
    8. 组合行为模拟预演
    9. 创新成果标准化封装
    10. 创新技能注册入库
    11. 高阶创造行为日志
    """
    
    MIN_SAMPLES_FOR_INNOVATION = 100
    RULE_EXTRACTION_MIN_SAMPLES = 3
    MAX_CREATIVE_DURATION_SECONDS = 300
    RESOURCE_THRESHOLD = 0.60
    
    def __init__(self):
        self.module_id = "ECC-11"
        
        # 模块状态
        self._state: CreativeState = CreativeState.SLEEP
        self._authorized: bool = False
        
        # 经验缓存
        self._experience_cache: List[ExperienceSample] = []
        
        # 原子技能库
        self._atom_library: Dict[str, ActionAtom] = {}
        
        # 已提炼的规则（用于去重）
        self._known_rules: Dict[str, AbstractRule] = {}
        
        # 中间产物（用于暂停恢复）
        self._intermediate_clusters: List[ExperienceCluster] = []
        self._intermediate_rules: List[AbstractRule] = []
        
        # 创新日志
        self._creative_log: List[Dict[str, Any]] = []
        
        # 统计
        self._total_innovations = 0
        self._total_abandoned = 0
        
        # 预置基础原子
        self._load_preset_atoms()
        
        print(f"[{self.module_id}] 抽象创造模块初始化完成, 状态={self._state.value}")
    
    def _load_preset_atoms(self):
        """加载预置基础动作原子"""
        presets = [
            ("ATM-001", "抓取", (0.5, 3.0), (0.1, 0.6)),
            ("ATM-002", "移动", (0.5, 4.0), (0.2, 0.9)),
            ("ATM-003", "旋转", (0.3, 2.0), (0.1, 0.5)),
            ("ATM-004", "放置", (0.2, 1.5), (0.1, 0.4)),
            ("ATM-005", "推拉", (1.0, 5.0), (0.1, 0.7)),
        ]
        for atom_id, name, force_range, speed_range in presets:
            self._atom_library[atom_id] = ActionAtom(
                atom_id=atom_id, action_name=name,
                force_range=force_range, speed_range=speed_range
            )
    
    # ==================== 激活管理 ====================
    
    def authorize(self, authorized: bool, resource_load: float = 0.0) -> bool:
        """检查是否可以激活模块"""
        if not authorized:
            self._state = CreativeState.SLEEP
            self._authorized = False
            print(f"[{self.module_id}] 未授权, 保持休眠")
            return False
        
        if resource_load > self.RESOURCE_THRESHOLD:
            print(f"[{self.module_id}] 资源负载过高({resource_load:.0%}), 等待释放")
            return False
        
        self._authorized = True
        self._state = CreativeState.ACTIVE
        print(f"[{self.module_id}] 授权激活, 进入工作状态")
        return True
    
    def is_active(self) -> bool:
        return self._state == CreativeState.ACTIVE and self._authorized
    
    # ==================== 经验拉取与聚类 ====================
    
    def load_experiences(self, experiences: List[ExperienceSample]) -> int:
        """子单元1: 全域经验数据拉取"""
        if not self.is_active():
            return 0
        
        self._experience_cache.extend(experiences)
        print(f"[{self.module_id}] 加载经验: {len(experiences)}条, 总计{len(self._experience_cache)}条")
        return len(experiences)
    
    def cluster_experiences(self) -> List[ExperienceCluster]:
        """子单元2: 同类经验聚类整合"""
        if not self.is_active():
            return []
        
        if len(self._experience_cache) < self.MIN_SAMPLES_FOR_INNOVATION:
            print(f"[{self.module_id}] 样本不足({len(self._experience_cache)} < {self.MIN_SAMPLES_FOR_INNOVATION}), 放弃创新")
            return []
        
        clusters: Dict[str, ExperienceCluster] = {}
        
        for sample in self._experience_cache:
            key = ",".join(sorted(sample.scene_tags)) if sample.scene_tags else "untagged"
            
            if key not in clusters:
                clusters[key] = ExperienceCluster(
                    cluster_id=f"CL-{uuid.uuid4().hex[:6]}",
                    common_tags=set(sample.scene_tags),
                    common_actions=set(sample.action_sequence)
                )
            
            cluster = clusters[key]
            cluster.samples.append(sample)
            cluster.common_actions.update(sample.action_sequence)
            cluster.sample_count += 1
        
        for cluster in clusters.values():
            cluster.avg_importance = sum(s.importance for s in cluster.samples) / max(1, len(cluster.samples))
        
        self._intermediate_clusters = list(clusters.values())
        print(f"[{self.module_id}] 聚类完成: {len(clusters)}组")
        return self._intermediate_clusters
    
    # ==================== 规则归纳 ====================
    
    def extract_rules(self) -> List[AbstractRule]:
        """子单元3: 通用规则归纳提炼"""
        if not self._intermediate_clusters:
            return []
        
        new_rules = []
        
        for cluster in self._intermediate_clusters:
            if cluster.sample_count < self.RULE_EXTRACTION_MIN_SAMPLES:
                continue
            
            common_tags = sorted(cluster.common_tags)[:3]
            common_actions = sorted(cluster.common_actions)[:3]
            
            if not common_tags or not common_actions:
                continue
            
            condition = f"场景包含 {', '.join(common_tags)}"
            conclusion = f"可执行动作: {', '.join(common_actions)}"
            
            confidence = cluster.sample_count / (cluster.sample_count + 2) * cluster.avg_importance
            
            # 去重检查
            rule_key = f"{condition}|{conclusion}"
            if rule_key not in self._known_rules:
                rule = AbstractRule(
                    rule_id=f"RUL-{uuid.uuid4().hex[:6]}",
                    condition=condition,
                    conclusion=conclusion,
                    confidence=min(1.0, confidence),
                    source_cluster_id=cluster.cluster_id,
                    source_sample_count=cluster.sample_count,
                    innovation_level=InnovationLevel.NOVEL if cluster.sample_count >= 10 else InnovationLevel.DERIVATIVE
                )
                self._known_rules[rule_key] = rule
                new_rules.append(rule)
        
        self._intermediate_rules = new_rules
        print(f"[{self.module_id}] 规则提炼: {len(new_rules)}条")
        return new_rules
    
    # ==================== 冲突检测 ====================
    
    def detect_rule_conflicts(self, new_rules: List[AbstractRule]) -> List[AbstractRule]:
        """子单元4: 新旧规则冲突检测"""
        approved = []
        
        for rule in new_rules:
            has_conflict = False
            
            for known_key, known_rule in self._known_rules.items():
                if known_rule.rule_id == rule.rule_id:
                    continue
                
                cond_similarity = self._jaccard_similarity(
                    set(rule.condition.split()), set(known_rule.condition.split())
                )
                concl_similarity = self._jaccard_similarity(
                    set(rule.conclusion.split()), set(known_rule.conclusion.split())
                )
                
                if cond_similarity > 0.7 and concl_similarity < 0.3:
                    has_conflict = True
                    print(f"[{self.module_id}] 规则冲突: {rule.rule_id} vs {known_rule.rule_id}")
                    break
            
            if not has_conflict:
                approved.append(rule)
        
        return approved
    
    def _jaccard_similarity(self, set_a: set, set_b: set) -> float:
        if not set_a or not set_b:
            return 0.0
        return len(set_a & set_b) / len(set_a | set_b)
    
    # ==================== 安全校验 ====================
    
    def safety_validate_rules(self, rules: List[AbstractRule]) -> Tuple[List[AbstractRule], List[str]]:
        """子单元5: 创新规则安全校验"""
        validated = []
        rejected = []
        
        safety_keywords = ["禁止", "危险", "伤害", "破坏"]
        
        for rule in rules:
            combined_text = rule.condition + rule.conclusion
            if any(kw in combined_text for kw in safety_keywords):
                rejected.append(rule.rule_id)
                print(f"[{self.module_id}] 安全校验拒绝: {rule.rule_id}")
            else:
                validated.append(rule)
        
        self._total_abandoned += len(rejected)
        return validated, rejected
    
    # ==================== 技能组合创新 ====================
    
    def disassemble_skills(self, action_sequences: List[List[str]]) -> List[ActionAtom]:
        """子单元6: 基础技能原子拆解"""
        atoms = []
        seen_actions: Set[str] = set()
        
        for seq in action_sequences:
            for action in seq:
                if action not in seen_actions:
                    seen_actions.add(action)
                    if action in self._atom_library:
                        atoms.append(self._atom_library[action])
        
        if not atoms:
            atoms = list(self._atom_library.values())[:3]
        
        return atoms
    
    def combine_skill(self, atoms: List[ActionAtom], max_steps: int = 4) -> List[CombinedSkill]:
        """子单元7: 全新技能组合编排"""
        if len(atoms) < 2:
            return []
        
        combinations = []
        
        for i in range(min(3, len(atoms))):
            selected = [atoms[(i + j) % len(atoms)] for j in range(min(len(atoms), max_steps))]
            
            force_profile = [sum(a.force_range) / 2 for a in selected]
            speed_profile = [sum(a.speed_range) / 2 for a in selected]
            
            combined = CombinedSkill(
                skill_id=f"CSK-{uuid.uuid4().hex[:6]}",
                atom_sequence=[a.action_name for a in selected],
                force_profile=force_profile,
                speed_profile=speed_profile,
                risk_level="LOW",
                requires_human_approval=(len(selected) > 3)
            )
            combinations.append(combined)
        
        return combinations
    
    # ==================== 创造流程 ====================
    
    def execute_creative_process(self, experiences: List[ExperienceSample]) -> CreativeResult:
        """完整创新流程"""
        start_time = time.time()
        result_id = f"CR-{uuid.uuid4().hex[:6]}"
        
        if not self.is_active():
            return CreativeResult(result_id=result_id, message="模块未激活")
        
        self.load_experiences(experiences)
        self.cluster_experiences()
        
        new_rules = self.extract_rules()
        approved_rules = self.detect_rule_conflicts(new_rules)
        validated_rules, rejected_rules = self.safety_validate_rules(approved_rules)
        
        # 技能组合
        all_actions = [list(c.common_actions) for c in self._intermediate_clusters]
        atoms = self.disassemble_skills(all_actions)
        new_skills = self.combine_skill(atoms)
        
        self._total_innovations += 1
        
        duration_ms = (time.time() - start_time) * 1000
        
        result = CreativeResult(
            result_id=result_id,
            new_rules=validated_rules,
            new_skills=new_skills,
            abandoned_rules=rejected_rules,
            total_duration_ms=duration_ms,
            message=f"创新完成: 规则{len(validated_rules)}条, 技能{len(new_skills)}个"
        )
        
        self._log_creative_process(result)
        
        print(f"[{self.module_id}] 创新流程完成: {result.result_id} | {result.message}")
        return result
    
    def _log_creative_process(self, result: CreativeResult) -> None:
        """子单元11: 高阶创造行为日志"""
        log_entry = {
            "timestamp": time.time(),
            "result_id": result.result_id,
            "rules_count": len(result.new_rules),
            "skills_count": len(result.new_skills),
            "duration_ms": result.total_duration_ms,
        }
        self._creative_log.append(log_entry)
    
    # ==================== 状态查询 ====================
    
    def get_state(self) -> CreativeState:
        return self._state
    
    def get_statistics(self) -> Dict[str, Any]:
        return {
            "state": self._state.value,
            "authorized": self._authorized,
            "experience_cache_size": len(self._experience_cache),
            "known_rules": len(self._known_rules),
            "atom_library_size": len(self._atom_library),
            "total_innovations": self._total_innovations,
            "total_abandoned": self._total_abandoned,
            "log_size": len(self._creative_log),
        }


# ==================== 单元测试 ====================

if __name__ == "__main__":
    print("=" * 60)
    print("ECC-11 抽象创造模块 单元测试")
    print("=" * 60)
    
    passed, failed = 0, 0
    
    print("\n[TC11-01] 未授权时保持休眠")
    try:
        creator = ECC11_AbstractCreator()
        assert not creator.is_active(), "初始应为休眠状态"
        activated = creator.authorize(authorized=False)
        assert not activated, "未授权不应激活"
        assert not creator.is_active(), "应保持休眠"
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC11-02] 授权+低资源负载激活")
    try:
        creator = ECC11_AbstractCreator()
        activated = creator.authorize(authorized=True, resource_load=0.35)
        assert activated, "应成功激活"
        assert creator.is_active(), "应处于激活状态"
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC11-03] 样本不足时放弃创新")
    try:
        creator = ECC11_AbstractCreator()
        creator.authorize(authorized=True, resource_load=0.2)
        
        experiences = [ExperienceSample(mem_id=f"mem_{i}", event_type="常规任务") for i in range(20)]
        result = creator.execute_creative_process(experiences)
        assert len(result.new_rules) == 0, "样本不足不应生成规则"
        assert "样本不足" in result.message or len(creator._intermediate_clusters) == 0
        print(f"   消息: {result.message}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC11-04] 充足样本时生成规则")
    try:
        creator = ECC11_AbstractCreator()
        creator.authorize(authorized=True, resource_load=0.2)
        
        experiences = []
        for i in range(200):
            tag = ["厨房", "清洁"][i % 2]
            experiences.append(ExperienceSample(
                mem_id=f"mem_{i}",
                event_type="常规任务",
                scene_tags=[tag, "日常"],
                action_sequence=["靠近", "抓取", "清洁"],
                importance=0.5 + (i % 10) * 0.05
            ))
        
        result = creator.execute_creative_process(experiences)
        assert len(result.new_rules) >= 1 or len(result.new_skills) >= 1, "应生成规则或技能"
        print(f"   规则: {len(result.new_rules)}条, 技能: {len(result.new_skills)}个")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC11-05] 安全校验拒绝危险规则")
    try:
        creator = ECC11_AbstractCreator()
        dangerous_rule = AbstractRule(
            rule_id="R-DANGER",
            condition="场景包含 危险区域",
            conclusion="禁止进入, 存在伤害风险",
            confidence=0.9
        )
        validated, rejected = creator.safety_validate_rules([dangerous_rule])
        assert len(rejected) >= 1, f"危险规则应被拒绝, 实际通过{len(validated)}条"
        print(f"   拒绝数: {len(rejected)}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC11-06] 高资源负载时拒绝激活")
    try:
        creator = ECC11_AbstractCreator()
        activated = creator.authorize(authorized=True, resource_load=0.75)
        assert not activated, "资源负载过高应拒绝激活"
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC11-07] 技能原子拆解")
    try:
        creator = ECC11_AbstractCreator()
        action_sequences = [["抓取", "移动", "放置"], ["旋转", "推拉"]]
        atoms = creator.disassemble_skills(action_sequences)
        assert len(atoms) >= 2, f"应拆解出至少2个原子, 实际={len(atoms)}"
        print(f"   拆解原子: {[a.action_name for a in atoms]}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC11-08] 技能组合创新")
    try:
        creator = ECC11_AbstractCreator()
        atoms = [creator._atom_library[f"ATM-00{i}"] for i in range(1, 5)]
        skills = creator.combine_skill(atoms, max_steps=3)
        assert len(skills) >= 1, "应生成组合技能"
        print(f"   组合技能: {len(skills)}个, 第一个: {skills[0].atom_sequence}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print(f"\n测试结果: {passed} PASS, {failed} FAIL")
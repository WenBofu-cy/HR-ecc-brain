#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
模块编号: ECC-06
模块名称: 类比迁移模块
核心定位: 跨场景能力泛化、经验复用、规则迁移适配，提升陌生环境与新任务适配能力
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
import time
import math
import uuid


# ==================== 枚举定义 ====================

class SimilarityLevel(Enum):
    HIGH = "high"           # ≥0.7 可直接迁移
    MEDIUM = "medium"       # 0.4-0.7 需验证
    LOW = "low"             # <0.4 需从零学习


class AdaptResult(Enum):
    SUCCESS = "success"
    CONSTRAINED = "constrained"       # 合规修正后可用
    REJECTED = "rejected"             # 违反安全边界


# ==================== 数据结构 ====================

@dataclass
class SceneFeature:
    """场景特征向量"""
    scene_id: str
    object_categories: Dict[str, int] = field(default_factory=dict)
    spatial_pattern: str = ""
    task_type: str = ""
    scene_tags: List[str] = field(default_factory=list)


@dataclass
class HistorySkill:
    """历史技能记录"""
    skill_id: str
    action_sequence: List[str] = field(default_factory=list)
    scene_feature: Optional[SceneFeature] = None
    success_rate: float = 0.0
    usage_count: int = 0
    force_params: Dict[str, float] = field(default_factory=dict)
    speed_params: Dict[str, float] = field(default_factory=dict)


@dataclass
class AdaptRule:
    """迁移适配规则"""
    rule_id: str
    source_skill_id: str
    target_scene_id: str
    adapted_force: float = 0.0
    adapted_speed: float = 0.0
    adapted_angle: float = 0.0
    confidence: float = 0.5
    similarity_score: float = 0.0


@dataclass
class TransferResult:
    """迁移结果"""
    result_id: str
    adapt_rules: List[AdaptRule] = field(default_factory=list)
    similarity_level: SimilarityLevel = SimilarityLevel.LOW
    overall_confidence: float = 0.0
    recommend_explore: bool = False
    motion_template: Optional[Dict[str, Any]] = None
    message: str = ""


@dataclass
class MotionAdaptParams:
    """个性化运动适配参数"""
    style_force_scale: float = 1.0
    style_speed_scale: float = 1.0
    posture_offset: Tuple[float, float, float] = (0.0, 0.0, 0.0)


# ==================== 主类定义 ====================

class ECC06_AnalogyTransfer:
    """
    ECC-06 类比迁移模块
    
    负责:
    1. 场景特征向量提取
    2. 三层级相似度匹配（表层属性/中层动作/高层功能）
    3. 历史相似案例检索
    4. 规则参数迁移适配
    5. 迁移置信度评估
    6. 适配规则合规验证
    7. 泛化参数模板生成
    8. 迁移结果封装分发
    9. 待验证技能注册入库
    """
    
    # 三层相似度权重
    SURFACE_WEIGHT = 0.3
    MIDDLE_WEIGHT = 0.4
    HIGH_WEIGHT = 0.3
    
    # 置信度阈值
    HIGH_CONFIDENCE = 0.7
    MEDIUM_CONFIDENCE = 0.4
    MIN_SIMILARITY_FOR_TRANSFER = 0.3
    
    def __init__(self):
        self.module_id = "ECC-06"
        self._skill_library: Dict[str, HistorySkill] = {}
        self._transfer_cache: Dict[str, TransferResult] = {}
        self._total_transfers = 0
        self._load_demo_skills()
        print(f"[{self.module_id}] 类比迁移模块初始化完成, 技能库={len(self._skill_library)}条")
    
    def _load_demo_skills(self):
        """加载演示技能"""
        demo = HistorySkill(
            skill_id="SKILL-001",
            action_sequence=["靠近", "抓取", "旋转", "拉回"],
            scene_feature=SceneFeature(
                scene_id="SCENE-bedroom",
                object_categories={"门": 1, "把手": 1},
                spatial_pattern="hinge_door",
                task_type="open_door",
                scene_tags=["卧室", "门"]
            ),
            success_rate=0.95,
            usage_count=12,
            force_params={"grasp": 0.5, "rotate": 0.3, "pull": 0.7},
            speed_params={"grasp": 0.4, "rotate": 0.6, "pull": 0.5}
        )
        self._skill_library[demo.skill_id] = demo
    
    # ==================== 场景特征提取 ====================
    
    def extract_features(self, objects: List[Dict[str, Any]], task_type: str, scene_tags: List[str]) -> SceneFeature:
        """子单元1: 场景特征向量提取"""
        categories = {}
        for obj in objects:
            cat = obj.get("category", "unknown")
            categories[cat] = categories.get(cat, 0) + 1
        
        spatial = "unknown"
        if scene_tags:
            spatial = "hinge_door" if "门" in scene_tags else "open_space"
        
        return SceneFeature(
            scene_id=f"SCENE-{uuid.uuid4().hex[:6]}",
            object_categories=categories,
            spatial_pattern=spatial,
            task_type=task_type,
            scene_tags=scene_tags
        )
    
    # ==================== 三层相似度匹配 ====================
    
    def calculate_similarity(self, source: SceneFeature, target: SceneFeature) -> Tuple[float, Dict[str, float]]:
        """子单元2: 多层级相似度匹配"""
        
        # 表层: 物体类别Jaccard相似度
        surface_sim = self._jaccard_similarity(
            set(source.object_categories.keys()),
            set(target.object_categories.keys())
        )
        
        # 中层: 空间模式匹配
        middle_sim = 1.0 if source.spatial_pattern == target.spatial_pattern else 0.3
        
        # 高层: 任务类型匹配
        high_sim = 1.0 if source.task_type == target.task_type else 0.2
        
        # 综合相似度
        overall = surface_sim * self.SURFACE_WEIGHT + middle_sim * self.MIDDLE_WEIGHT + high_sim * self.HIGH_WEIGHT
        
        return overall, {
            "surface": surface_sim, "middle": middle_sim, "high": high_sim
        }
    
    def _jaccard_similarity(self, set_a: set, set_b: set) -> float:
        if not set_a or not set_b:
            return 0.0
        intersection = set_a & set_b
        union = set_a | set_b
        return len(intersection) / len(union) if union else 0.0
    
    # ==================== 历史案例检索 ====================
    
    def retrieve_similar_skills(self, target_feature: SceneFeature, top_n: int = 5) -> List[Tuple[HistorySkill, float]]:
        """子单元3: 历史相似案例检索"""
        scored = []
        
        for skill in self._skill_library.values():
            if skill.scene_feature is None:
                continue
            
            similarity, _ = self.calculate_similarity(skill.scene_feature, target_feature)
            if similarity >= self.MIN_SIMILARITY_FOR_TRANSFER:
                scored.append((skill, similarity))
        
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_n]
    
    # ==================== 参数迁移适配 ====================
    
    def adapt_parameters(self, skill: HistorySkill, source_feature: SceneFeature,
                         target_feature: SceneFeature, target_props: Dict[str, float]) -> AdaptRule:
        """子单元4: 规则参数迁移适配"""
        
        # 质量比例缩放力度
        source_mass = 2.0  # 默认
        target_mass = target_props.get("质量", source_mass)
        mass_ratio = target_mass / max(0.1, source_mass)
        
        adapted_force = skill.force_params.get("grasp", 0.5) * mass_ratio
        adapted_speed = skill.speed_params.get("grasp", 0.5) * (1.0 / max(0.5, mass_ratio))
        
        # 脆性偏移
        brittleness = target_props.get("脆性", 0)
        if brittleness >= 4:
            adapted_force *= 0.6
            adapted_speed *= 0.4
        
        # 摩擦系数偏移
        friction = target_props.get("摩擦系数", 3)
        adapted_angle = 30.0 * (friction / 3.0)
        
        similarity, _ = self.calculate_similarity(source_feature, target_feature)
        confidence = similarity * skill.success_rate
        
        rule = AdaptRule(
            rule_id=f"AR-{uuid.uuid4().hex[:6]}",
            source_skill_id=skill.skill_id,
            target_scene_id=target_feature.scene_id,
            adapted_force=min(5.0, max(0.1, adapted_force)),
            adapted_speed=min(1.0, max(0.05, adapted_speed)),
            adapted_angle=min(90.0, max(5.0, adapted_angle)),
            confidence=min(1.0, confidence),
            similarity_score=similarity
        )
        
        return rule
    
    # ==================== 合规验证 ====================
    
    def validate_rule(self, rule: AdaptRule, physical_limits: Dict[str, float]) -> AdaptResult:
        """子单元6: 适配规则合规验证"""
        
        if "max_force" in physical_limits and rule.adapted_force > physical_limits["max_force"]:
            rule.adapted_force = physical_limits["max_force"]
            return AdaptResult.CONSTRAINED
        
        if "max_speed" in physical_limits and rule.adapted_speed > physical_limits["max_speed"]:
            rule.adapted_speed = physical_limits["max_speed"]
            return AdaptResult.CONSTRAINED
        
        brittle_limit = physical_limits.get("brittle_force_limit")
        if brittle_limit and rule.adapted_force > brittle_limit:
            return AdaptResult.REJECTED
        
        return AdaptResult.SUCCESS
    
    # ==================== 主迁移流程 ====================
    
    def transfer(self, target_objects: List[Dict[str, Any]], task_type: str,
                 scene_tags: List[str], target_props: Dict[str, float]) -> TransferResult:
        """执行类比迁移"""
        self._total_transfers += 1
        result_id = f"TR-{uuid.uuid4().hex[:8]}"
        
        # 提取目标场景特征
        target_feature = self.extract_features(target_objects, task_type, scene_tags)
        
        # 检索相似历史技能
        similar_skills = self.retrieve_similar_skills(target_feature)
        
        if not similar_skills:
            result = TransferResult(
                result_id=result_id,
                similarity_level=SimilarityLevel.LOW,
                recommend_explore=True,
                message="无相似历史经验, 建议从零学习"
            )
            self._transfer_cache[result_id] = result
            return result
        
        # 对最相似技能执行参数迁移
        best_skill, best_similarity = similar_skills[0]
        
        if best_skill.scene_feature is None:
            result = TransferResult(result_id=result_id, recommend_explore=True, message="最佳技能缺少场景特征")
            self._transfer_cache[result_id] = result
            return result
        
        rule = self.adapt_parameters(best_skill, best_skill.scene_feature, target_feature, target_props)
        
        # 合规验证
        physical_limits = {"max_force": 5.0, "max_speed": 1.0}
        if target_props.get("脆性", 0) >= 4:
            physical_limits["brittle_force_limit"] = 1.5
        
        validation = self.validate_rule(rule, physical_limits)
        
        if validation == AdaptResult.REJECTED:
            result = TransferResult(
                result_id=result_id,
                similarity_level=SimilarityLevel.MEDIUM,
                overall_confidence=rule.confidence,
                recommend_explore=True,
                message="迁移规则违反安全边界, 已被拒绝"
            )
        else:
            # 判定置信度级别
            if rule.confidence >= self.HIGH_CONFIDENCE:
                level = SimilarityLevel.HIGH
            elif rule.confidence >= self.MEDIUM_CONFIDENCE:
                level = SimilarityLevel.MEDIUM
            else:
                level = SimilarityLevel.LOW
            
            motion_template = {
                "force_scale": rule.adapted_force,
                "speed_scale": rule.adapted_speed,
                "angle_offset": rule.adapted_angle,
                "source_skill": best_skill.skill_id
            } if level != SimilarityLevel.LOW else None
            
            result = TransferResult(
                result_id=result_id,
                adapt_rules=[rule],
                similarity_level=level,
                overall_confidence=rule.confidence,
                recommend_explore=(level == SimilarityLevel.LOW),
                motion_template=motion_template,
                message=f"迁移完成: 相似度={best_similarity:.2f}, 置信度={rule.confidence:.2f}"
            )
        
        self._transfer_cache[result_id] = result
        
        print(f"[{self.module_id}] 迁移完成: {result_id} | "
              f"级别={result.similarity_level.value} | 置信度={result.overall_confidence:.2f}")
        
        return result
    
    # ==================== 状态查询 ====================
    
    def get_transfer_result(self, result_id: str) -> Optional[TransferResult]:
        return self._transfer_cache.get(result_id)
    
    def add_skill(self, skill: HistorySkill) -> None:
        self._skill_library[skill.skill_id] = skill
    
    def get_statistics(self) -> Dict[str, Any]:
        return {
            "total_transfers": self._total_transfers,
            "skill_library_size": len(self._skill_library),
            "cache_size": len(self._transfer_cache),
        }


# ==================== 单元测试 ====================

if __name__ == "__main__":
    print("=" * 60)
    print("ECC-06 类比迁移模块 单元测试")
    print("=" * 60)
    
    passed, failed = 0, 0
    
    print("\n[TC06-01] 相似场景迁移成功")
    try:
        transfer = ECC06_AnalogyTransfer()
        target_objects = [{"category": "门"}, {"category": "把手"}]
        result = transfer.transfer(
            target_objects=target_objects,
            task_type="open_door",
            scene_tags=["客厅", "门"],
            target_props={"质量": 2.5, "脆性": 1, "摩擦系数": 3}
        )
        assert result.similarity_level != SimilarityLevel.LOW, f"不应为LOW, 实际={result.similarity_level.value}"
        assert result.overall_confidence > 0.0, "置信度应>0"
        print(f"   级别: {result.similarity_level.value}, 置信度: {result.overall_confidence:.2f}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC06-02] 无相似历史建议探索")
    try:
        transfer = ECC06_AnalogyTransfer()
        target_objects = [{"category": "气球"}, {"category": "绳子"}]
        result = transfer.transfer(
            target_objects=target_objects,
            task_type="inflate",
            scene_tags=["派对"],
            target_props={"质量": 0.1, "脆性": 5, "摩擦系数": 1}
        )
        assert result.recommend_explore, "应建议探索学习"
        print(f"   建议: {result.message}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC06-03] 场景特征提取")
    try:
        transfer = ECC06_AnalogyTransfer()
        feature = transfer.extract_features(
            objects=[{"category": "桌子"}, {"category": "椅子"}, {"category": "椅子"}],
            task_type="arrange",
            scene_tags=["餐厅"]
        )
        assert feature.object_categories["桌子"] == 1
        assert feature.object_categories["椅子"] == 2
        print(f"   物体分布: {feature.object_categories}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC06-04] 高脆性物体自动降低力度")
    try:
        transfer = ECC06_AnalogyTransfer()
        target_objects = [{"category": "门"}, {"category": "把手"}]
        result = transfer.transfer(
            target_objects=target_objects,
            task_type="open_door",
            scene_tags=["厨房", "门"],
            target_props={"质量": 1.0, "脆性": 4, "摩擦系数": 2}
        )
        if result.adapt_rules:
            rule = result.adapt_rules[0]
            assert rule.adapted_force < 2.0, f"脆性物体应降低力度, 实际力度={rule.adapted_force:.2f}"
            print(f"   力度: {rule.adapted_force:.2f}, 速度: {rule.adapted_speed:.2f}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print(f"\n测试结果: {passed} PASS, {failed} FAIL")
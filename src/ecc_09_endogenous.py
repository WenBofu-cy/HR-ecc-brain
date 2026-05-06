#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
模块编号: ECC-09
模块名称: 内生动机模块
核心定位: 自主意向生成单元，基于环境异常、能力缺口、探索诉求，自主生成学习与探索类目标
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
import time
import uuid


# ==================== 枚举定义 ====================

class GoalType(Enum):
    OBSERVE = "observe"         # 观察（低风险，低资源）
    EXPLORE = "explore"         # 探索（中风险，中资源）
    LEARN = "learn"             # 学习（高风险，高资源）


class GoalStatus(Enum):
    QUEUED = "queued"
    EXECUTING = "executing"
    COMPLETED = "completed"
    ABANDONED = "abandoned"
    BLOCKED = "blocked"


class GoalPriority(Enum):
    CRITICAL = 0    # 致命缺口
    HIGH = 1        # 改进空间
    MEDIUM = 2      # 完全空白
    LOW = 3         # 好奇心驱动


# ==================== 数据结构 ====================

@dataclass
class EnvironmentAnomaly:
    """环境异常数据"""
    novelty_score: float = 0.0
    unknown_objects: List[str] = field(default_factory=list)
    change_magnitude: float = 0.0
    uncertainty: float = 0.0


@dataclass
class CapabilityGap:
    """能力缺口"""
    gap_type: str
    domain: str
    current_success_rate: float = 0.0
    severity: str = "medium"
    suggested_direction: str = ""


@dataclass
class EndogenousGoal:
    """内生目标"""
    goal_id: str
    goal_type: GoalType
    description: str
    priority: GoalPriority
    target_object: str = ""
    explore_range: str = ""
    safety_boundary: Dict[str, Any] = field(default_factory=dict)
    resource_estimate: Dict[str, Any] = field(default_factory=dict)
    status: GoalStatus = GoalStatus.QUEUED
    created_at: float = field(default_factory=time.time)
    abandon_reason: str = ""


@dataclass
class LearningTask:
    """学习任务编排方案"""
    task_id: str
    goal_id: str
    learning_type: str           # observe / imitate / trial_error
    steps: List[str] = field(default_factory=list)
    demonstration_required: bool = False
    validation_criteria: str = ""


# ==================== 主类定义 ====================

class ECC09_EndogenousMotivation:
    """
    ECC-09 内生动机模块
    
    负责:
    1. 环境异常状态检测
    2. 自身能力缺口评估
    3. 高价值自主任务挖掘
    4. 探索类目标生成
    5. 自主任务优先级排序
    6. 学习任务转化编排
    7. 探索行为安全预演
    8. 内生目标队列管控
    9. 自主目标封装下发
    """
    
    NOVELTY_THRESHOLD = 0.6
    UNCERTAINTY_THRESHOLD = 0.5
    CHANGE_THRESHOLD = 0.3
    MAX_REPEATED_FAILURES = 3
    EXPLORE_COOLDOWN_DAYS = 30
    
    def __init__(self):
        self.module_id = "ECC-09"
        
        # 目标队列: goal_id -> EndogenousGoal
        self._goal_queue: Dict[str, EndogenousGoal] = []
        
        # 历史探索记录: explore_key -> (timestamp, goal_id)
        self._explore_history: Dict[str, Tuple[float, str]] = {}
        
        # 禁区列表: goal_id -> reject_reason
        self._forbidden_zones: Dict[str, str] = {}
        
        # 统计
        self._total_generated = 0
        
        print(f"[{self.module_id}] 内生动机模块初始化完成")
    
    # ==================== 环境异常检测 ====================
    
    def detect_environment_anomalies(self, anomaly: EnvironmentAnomaly) -> List[str]:
        """子单元1: 环境异常状态检测"""
        triggers = []
        
        if anomaly.novelty_score >= self.NOVELTY_THRESHOLD:
            triggers.append(f"环境新奇度={anomaly.novelty_score:.2f} > {self.NOVELTY_THRESHOLD}")
        
        if anomaly.uncertainty >= self.UNCERTAINTY_THRESHOLD:
            triggers.append(f"环境不确定性={anomaly.uncertainty:.2f} > {self.UNCERTAINTY_THRESHOLD}")
        
        if anomaly.change_magnitude >= self.CHANGE_THRESHOLD:
            triggers.append(f"环境变化幅度={anomaly.change_magnitude:.0%} > {self.CHANGE_THRESHOLD:.0%}")
        
        if anomaly.unknown_objects:
            triggers.append(f"发现{len(anomaly.unknown_objects)}个未知物体")
        
        return triggers
    
    # ==================== 能力缺口评估 ====================
    
    def assess_capability_gaps(self, gaps: List[CapabilityGap]) -> List[CapabilityGap]:
        """子单元2: 自身能力缺口评估"""
        prioritized = sorted(gaps, key=lambda g: g.current_success_rate)
        
        for gap in prioritized:
            if gap.current_success_rate <= 0.30:
                gap.severity = "critical"
            elif gap.current_success_rate <= 0.70:
                gap.severity = "improvement"
            else:
                gap.severity = "adequate"
        
        return prioritized
    
    # ==================== 目标生成 ====================
    
    def generate_goals(self, anomaly: EnvironmentAnomaly, gaps: List[CapabilityGap]) -> List[EndogenousGoal]:
        """子单元3+4: 挖掘高价值任务 + 生成探索类目标"""
        goals = []
        anomaly_triggers = self.detect_environment_anomalies(anomaly)
        prioritized_gaps = self.assess_capability_gaps(gaps)
        
        # 从能力缺口生成学习目标
        for gap in prioritized_gaps:
            if gap.severity == "critical":
                priority = GoalPriority.CRITICAL
                goal_type = GoalType.LEARN
            elif gap.severity == "improvement":
                priority = GoalPriority.HIGH
                goal_type = GoalType.LEARN
            else:
                continue
            
            goal = EndogenousGoal(
                goal_id=f"EG-{uuid.uuid4().hex[:6]}",
                goal_type=goal_type,
                description=f"学习{gap.domain} ({gap.gap_type})",
                priority=priority,
                target_object=gap.domain,
                resource_estimate={"steps": 5, "time_estimate": 120}
            )
            goals.append(goal)
        
        # 从环境异常生成观察/探索目标
        if anomaly_triggers:
            if anomaly.unknown_objects:
                for obj in anomaly.unknown_objects[:3]:
                    goal = EndogenousGoal(
                        goal_id=f"EG-{uuid.uuid4().hex[:6]}",
                        goal_type=GoalType.OBSERVE,
                        description=f"观察未知物体: {obj}",
                        priority=GoalPriority.LOW,
                        target_object=obj,
                        resource_estimate={"steps": 3, "time_estimate": 60}
                    )
                    goals.append(goal)
            
            if anomaly.novelty_score >= self.NOVELTY_THRESHOLD and not anomaly.unknown_objects:
                goal = EndogenousGoal(
                    goal_id=f"EG-{uuid.uuid4().hex[:6]}",
                    goal_type=GoalType.EXPLORE,
                    description=f"探索新场景 (新奇度={anomaly.novelty_score:.2f})",
                    priority=GoalPriority.MEDIUM,
                    resource_estimate={"steps": 8, "time_estimate": 180}
                )
                goals.append(goal)
        
        self._total_generated += len(goals)
        
        if goals:
            print(f"[{self.module_id}] 生成内生目标: {len(goals)}个")
        
        return goals
    
    # ==================== 优先级排序 ====================
    
    def prioritize_goals(self, goals: List[EndogenousGoal]) -> List[EndogenousGoal]:
        """子单元5: 自主任务优先级排序"""
        # 过滤已完成和放弃的
        active = [g for g in goals if g.status in (GoalStatus.QUEUED,)]
        
        # 按优先级值升序（CRITICAL=0最高）
        active.sort(key=lambda g: g.priority.value)
        
        # 检查重复探索（30天内同一目标）
        unique = []
        for goal in active:
            key = f"{goal.goal_type.value}_{goal.target_object}"
            if key in self._explore_history:
                last_time, _ = self._explore_history[key]
                if time.time() - last_time < self.EXPLORE_COOLDOWN_DAYS * 86400:
                    goal.status = GoalStatus.BLOCKED
                    continue
            unique.append(goal)
        
        return unique
    
    # ==================== 安全预演 ====================
    
    def safety_precheck(self, goal: EndogenousGoal, forbidden_areas: List[str] = None) -> Tuple[bool, str]:
        """子单元7: 探索行为安全预演"""
        if forbidden_areas is None:
            forbidden_areas = []
        
        if goal.target_object in forbidden_areas:
            self._forbidden_zones[goal.goal_id] = "目标区域被列为禁区"
            return False, "目标区域被列为禁区"
        
        if goal.goal_type == GoalType.EXPLORE and goal.explore_range == "unknown":
            return False, "探索范围未定义，需先划定安全边界"
        
        return True, "安全预演通过"
    
    # ==================== 学习任务编排 ====================
    
    def orchestrate_learning(self, goal: EndogenousGoal) -> LearningTask:
        """子单元6: 学习任务转化编排"""
        task = LearningTask(
            task_id=f"LT-{uuid.uuid4().hex[:6]}",
            goal_id=goal.goal_id,
            learning_type="observe" if goal.goal_type == GoalType.OBSERVE else "trial_error"
        )
        
        if goal.goal_type == GoalType.OBSERVE:
            task.steps = ["接近目标", "多角度观察", "记录属性", "回传分析"]
            task.demonstration_required = False
        elif goal.goal_type == GoalType.EXPLORE:
            task.steps = ["标记起点", "逐步前进", "扫描环境", "识别新物体", "更新地图"]
            task.demonstration_required = False
        elif goal.goal_type == GoalType.LEARN:
            task.steps = ["请求示教", "观察示范", "提取关键动作", "自行试错", "验证掌握"]
            task.demonstration_required = True
            task.validation_criteria = "连续3次成功执行"
        
        return task
    
    # ==================== 目标队列管理 ====================
    
    def update_goal_status(self, goal_id: str, new_status: GoalStatus, reason: str = "") -> bool:
        """子单元8: 内生目标队列管控"""
        for i, goal in enumerate(self._goal_queue):
            if goal.goal_id == goal_id:
                old_status = goal.status
                goal.status = new_status
                
                if new_status == GoalStatus.ABANDONED:
                    goal.abandon_reason = reason
                
                if new_status in (GoalStatus.COMPLETED, GoalStatus.ABANDONED):
                    key = f"{goal.goal_type.value}_{goal.target_object}"
                    self._explore_history[key] = (time.time(), goal_id)
                
                print(f"[{self.module_id}] 目标状态: {goal_id} | {old_status.value} → {new_status.value}")
                return True
        
        return False
    
    # ==================== 目标下发 ====================
    
    def dispatch_goals(self, max_count: int = 3) -> List[EndogenousGoal]:
        """子单元9: 自主目标封装下发（返回给ECC-02）"""
        dispatchable = [
            g for g in self._goal_queue
            if g.status == GoalStatus.QUEUED
        ]
        
        dispatchable.sort(key=lambda g: g.priority.value)
        selected = dispatchable[:max_count]
        
        for goal in selected:
            goal.status = GoalStatus.EXECUTING
        
        print(f"[{self.module_id}] 下发内生目标: {len(selected)}/{len(dispatchable)}")
        return selected
    
    # ==================== 状态查询 ====================
    
    def get_queued_count(self) -> int:
        return sum(1 for g in self._goal_queue if g.status == GoalStatus.QUEUED)
    
    def get_statistics(self) -> Dict[str, Any]:
        return {
            "total_generated": self._total_generated,
            "queued_goals": self.get_queued_count(),
            "total_goals": len(self._goal_queue),
            "forbidden_zones": len(self._forbidden_zones),
            "explore_history_size": len(self._explore_history),
        }


# ==================== 单元测试 ====================

if __name__ == "__main__":
    print("=" * 60)
    print("ECC-09 内生动机模块 单元测试")
    print("=" * 60)
    
    passed, failed = 0, 0
    
    print("\n[TC09-01] 高新奇度触发探索目标")
    try:
        motiv = ECC09_EndogenousMotivation()
        anomaly = EnvironmentAnomaly(novelty_score=0.8, unknown_objects=[], change_magnitude=0.1, uncertainty=0.3)
        gaps = []
        goals = motiv.generate_goals(anomaly, gaps)
        assert len(goals) >= 1, f"应生成探索目标, 实际={len(goals)}"
        assert goals[0].goal_type == GoalType.EXPLORE, f"应为EXPLORE, 实际={goals[0].goal_type.value}"
        print(f"   生成 {len(goals)} 个目标, 类型: {goals[0].goal_type.value}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC09-02] 未知物体触发观察目标")
    try:
        motiv = ECC09_EndogenousMotivation()
        anomaly = EnvironmentAnomaly(novelty_score=0.3, unknown_objects=["新物体A", "新物体B"], change_magnitude=0.1, uncertainty=0.7)
        gaps = []
        goals = motiv.generate_goals(anomaly, gaps)
        assert len(goals) >= 1, f"应生成观察目标, 实际={len(goals)}"
        observe_goals = [g for g in goals if g.goal_type == GoalType.OBSERVE]
        assert len(observe_goals) >= 1, "应有观察类目标"
        print(f"   观察目标: {len(observe_goals)}个")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC09-03] 无异常无缺口保持空闲")
    try:
        motiv = ECC09_EndogenousMotivation()
        anomaly = EnvironmentAnomaly(novelty_score=0.1, unknown_objects=[], change_magnitude=0.05, uncertainty=0.1)
        gaps = []
        goals = motiv.generate_goals(anomaly, gaps)
        assert len(goals) == 0, "无异常无缺口不应生成目标"
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC09-04] 优先级排序")
    try:
        motiv = ECC09_EndogenousMotivation()
        goals = [
            EndogenousGoal(goal_id="G1", goal_type=GoalType.LEARN, description="致命缺口学习", priority=GoalPriority.CRITICAL, target_object="task_a"),
            EndogenousGoal(goal_id="G2", goal_type=GoalType.OBSERVE, description="观察物体", priority=GoalPriority.LOW, target_object="obj_x"),
            EndogenousGoal(goal_id="G3", goal_type=GoalType.LEARN, description="改进技能", priority=GoalPriority.HIGH, target_object="task_b"),
        ]
        sorted_goals = motiv.prioritize_goals(goals)
        assert sorted_goals[0].priority == GoalPriority.CRITICAL, "CRITICAL应排第一"
        print(f"   排序结果: {[g.goal_id for g in sorted_goals]}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC09-05] 学习任务编排")
    try:
        motiv = ECC09_EndogenousMotivation()
        goal = EndogenousGoal(
            goal_id="EG-LEARN",
            goal_type=GoalType.LEARN,
            description="学习抓取易碎物体",
            priority=GoalPriority.CRITICAL,
            target_object="易碎物体"
        )
        task = motiv.orchestrate_learning(goal)
        assert task is not None, "应生成学习任务"
        assert task.demonstration_required, "学习任务通常需要示教"
        assert len(task.steps) > 0, "应有学习步骤"
        print(f"   学习类型: {task.learning_type}, 步骤: {len(task.steps)}步")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC09-06] 安全预演拒绝禁区")
    try:
        motiv = ECC09_EndogenousMotivation()
        goal = EndogenousGoal(
            goal_id="EG-ZONE",
            goal_type=GoalType.EXPLORE,
            description="探索未知区域",
            priority=GoalPriority.MEDIUM,
            target_object="高危区域"
        )
        passed_check, reason = motiv.safety_precheck(goal, forbidden_areas=["高危区域"])
        assert not passed_check, "禁区应被拒绝"
        assert "禁区" in reason
        print(f"   拒绝原因: {reason}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print(f"\n测试结果: {passed} PASS, {failed} FAIL")
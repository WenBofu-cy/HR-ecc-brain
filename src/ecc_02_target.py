#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
模块编号: ECC-02
模块名称: 目标管理模块
核心定位: 任务统筹中枢，负责指令解析、目标拆解、多任务调度、全生命周期管控
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
import time
import uuid


# ==================== 枚举定义 ====================

class TaskStatus(Enum):
    WAITING = "waiting"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    TIMEOUT = "timeout"


class TaskPriority(Enum):
    SAFETY = 0
    USER = 1
    ENDOGENOUS = 2
    BACKGROUND = 3


# ==================== 数据结构 ====================

@dataclass
class UserCommand:
    """用户指令"""
    raw_text: str = ""
    intent: str = ""
    target_object: str = ""
    action: str = ""
    constraints: Dict[str, Any] = field(default_factory=dict)
    priority: TaskPriority = TaskPriority.USER


@dataclass
class SubGoal:
    """子目标"""
    goal_id: str
    description: str
    action: str
    target: str
    preconditions: List[str] = field(default_factory=list)
    expected_result: str = ""
    status: TaskStatus = TaskStatus.WAITING


@dataclass
class TaskPlan:
    """任务方案"""
    task_id: str
    source: str                         # user / endogenous / social
    priority: TaskPriority
    sub_goals: List[SubGoal] = field(default_factory=list)
    resource_estimate: Dict[str, Any] = field(default_factory=dict)
    deadline: float = 0.0
    created_at: float = field(default_factory=time.time)
    status: TaskStatus = TaskStatus.WAITING


@dataclass
class ResourceRequest:
    """资源申请"""
    task_id: str
    cpu_cores: int = 0
    memory_mb: int = 0
    storage_mb: int = 0
    external_api: Optional[str] = None


# ==================== 主类定义 ====================

class ECC02_TargetManager:
    """
    ECC-02 目标管理模块
    
    负责:
    1. 用户指令意图解析
    2. 多任务冲突优先级管控
    3. 高层目标分层拆解
    4. 长链路任务路径规划
    5. 资源依赖预判分析
    6. 任务队列状态调度
    7. 无解任务上报
    8. 任务闭环回执校验
    """
    
    MAX_SUBGOAL_DEPTH = 5
    MAX_TASK_QUEUE_SIZE = 100
    TASK_TIMEOUT_SECONDS = 300
    
    def __init__(self):
        self.module_id = "ECC-02"
        self._task_queue: Dict[str, TaskPlan] = {}
        self._completed_tasks: List[TaskPlan] = []
        self._total_parsed = 0
        print(f"[{self.module_id}] 目标管理模块初始化完成")
    
    # ==================== 指令解析 ====================
    
    def parse_user_command(self, command: UserCommand) -> TaskPlan:
        """子单元1: 用户指令意图解析"""
        self._total_parsed += 1
        task_id = f"TASK-{uuid.uuid4().hex[:8]}"
        
        sub_goals = self._decompose(command)
        
        plan = TaskPlan(
            task_id=task_id,
            source="user",
            priority=command.priority,
            sub_goals=sub_goals,
            resource_estimate=self._estimate_resources(sub_goals)
        )
        
        self._task_queue[task_id] = plan
        print(f"[{self.module_id}] 解析指令: {command.raw_text} → {task_id}")
        return plan
    
    def _decompose(self, command: UserCommand) -> List[SubGoal]:
        """子单元3: 高层目标分层拆解"""
        sub_goals = []
        depth = min(command.constraints.get("depth", 3), self.MAX_SUBGOAL_DEPTH)
        
        for i in range(depth):
            sub_goals.append(SubGoal(
                goal_id=f"SG-{i+1}",
                description=f"步骤{i+1}: {command.action}",
                action=command.action if i == depth-1 else "navigate",
                target=command.target_object if i == depth-1 else f"waypoint_{i}"
            ))
        
        return sub_goals
    
    # ==================== 优先级管控 ====================
    
    def resolve_conflicts(self) -> List[TaskPlan]:
        """子单元2: 多任务冲突优先级管控"""
        if len(self._task_queue) <= 1:
            return list(self._task_queue.values())
        
        sorted_tasks = sorted(
            self._task_queue.values(),
            key=lambda t: (t.priority.value, t.created_at)
        )
        return sorted_tasks
    
    # ==================== 路径规划 ====================
    
    def plan_path(self, task: TaskPlan) -> List[str]:
        """子单元4: 长链路任务路径规划"""
        path = []
        for sub_goal in task.sub_goals:
            if sub_goal.preconditions:
                path.extend(sub_goal.preconditions)
            path.append(sub_goal.description)
        return path
    
    # ==================== 资源预估 ====================
    
    def _estimate_resources(self, sub_goals: List[SubGoal]) -> Dict[str, Any]:
        """子单元5: 资源依赖预判分析"""
        return {
            "steps": len(sub_goals),
            "cpu_estimate": len(sub_goals) * 10,
            "memory_estimate": len(sub_goals) * 50,
            "storage_estimate": len(sub_goals) * 5,
        }
    
    # ==================== 任务调度 ====================
    
    def update_task_status(self, task_id: str, new_status: TaskStatus) -> bool:
        """子单元6: 任务队列状态调度"""
        task = self._task_queue.get(task_id)
        if task is None:
            return False
        
        old_status = task.status
        task.status = new_status
        
        if new_status in (TaskStatus.COMPLETED, TaskStatus.FAILED):
            self._completed_tasks.append(task)
            if task_id in self._task_queue:
                del self._task_queue[task_id]
        
        print(f"[{self.module_id}] 任务状态变更: {task_id} | {old_status.value} → {new_status.value}")
        return True
    
    # ==================== 无解任务上报 ====================
    
    def report_unsolvable(self, task_id: str, reason: str) -> Dict[str, Any]:
        """子单元7: 无解任务上报网关"""
        task = self._task_queue.get(task_id)
        if task:
            task.status = TaskStatus.FAILED
        
        return {
            "task_id": task_id,
            "reason": reason,
            "action": "report_to_ECC12",
            "timestamp": time.time()
        }
    
    # ==================== 闭环校验 ====================
    
    def verify_completion(self, task_id: str, result: Dict[str, Any]) -> Tuple[bool, str]:
        """子单元8: 任务闭环回执校验器"""
        task = self._completed_tasks[-1] if self._completed_tasks else None
        if task is None:
            return False, "任务未找到"
        
        success = result.get("status") == "success"
        if success:
            task.status = TaskStatus.COMPLETED
            return True, "闭环校验通过"
        else:
            task.status = TaskStatus.FAILED
            return False, result.get("error", "执行失败")
    
    # ==================== 状态查询 ====================
    
    def get_queue_size(self) -> int:
        return len(self._task_queue)
    
    def get_task(self, task_id: str) -> Optional[TaskPlan]:
        return self._task_queue.get(task_id)
    
    def get_statistics(self) -> Dict[str, Any]:
        return {
            "total_parsed": self._total_parsed,
            "queue_size": len(self._task_queue),
            "completed": len(self._completed_tasks),
        }


# ==================== 单元测试 ====================

if __name__ == "__main__":
    print("=" * 60)
    print("ECC-02 目标管理模块 单元测试")
    print("=" * 60)
    
    passed, failed = 0, 0
    
    print("\n[TC02-01] 解析用户指令")
    try:
        mgr = ECC02_TargetManager()
        cmd = UserCommand(raw_text="去厨房拿一个杯子", intent="fetch", target_object="杯子", action="拿取")
        plan = mgr.parse_user_command(cmd)
        assert plan.task_id.startswith("TASK-"), "任务ID格式错误"
        assert len(plan.sub_goals) > 0, "应有子目标"
        assert plan.source == "user", "来源应为user"
        print(f"   任务ID: {plan.task_id}, 子目标数: {len(plan.sub_goals)}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC02-02] 多任务优先级排序")
    try:
        mgr = ECC02_TargetManager()
        cmd1 = UserCommand(raw_text="用户指令", priority=TaskPriority.USER)
        cmd2 = UserCommand(raw_text="内生目标", priority=TaskPriority.ENDOGENOUS)
        mgr.parse_user_command(cmd1)
        mgr.parse_user_command(cmd2)
        
        sorted_tasks = mgr.resolve_conflicts()
        assert len(sorted_tasks) == 2, "应有2个任务"
        assert sorted_tasks[0].priority == TaskPriority.USER, "用户指令应优先"
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC02-03] 任务状态更新")
    try:
        mgr = ECC02_TargetManager()
        plan = mgr.parse_user_command(UserCommand(raw_text="测试任务"))
        task_id = plan.task_id
        
        assert mgr.update_task_status(task_id, TaskStatus.RUNNING), "状态更新应成功"
        assert mgr.get_task(task_id).status == TaskStatus.RUNNING, "状态应为RUNNING"
        
        mgr.update_task_status(task_id, TaskStatus.COMPLETED)
        assert mgr.get_task(task_id) is None, "完成任务应从队列移除"
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC02-04] 无解任务上报")
    try:
        mgr = ECC02_TargetManager()
        plan = mgr.parse_user_command(UserCommand(raw_text="无法完成的任务"))
        report = mgr.report_unsolvable(plan.task_id, "目标对象不存在")
        assert report["action"] == "report_to_ECC12", "应上报至ECC-12"
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC02-05] 闭环校验")
    try:
        mgr = ECC02_TargetManager()
        plan = mgr.parse_user_command(UserCommand(raw_text="测试闭环"))
        mgr.update_task_status(plan.task_id, TaskStatus.COMPLETED)
        
        success, msg = mgr.verify_completion(plan.task_id, {"status": "success"})
        assert success, f"校验应通过: {msg}"
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print(f"\n测试结果: {passed} PASS, {failed} FAIL")
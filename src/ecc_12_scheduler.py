#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
模块编号: ECC-12
模块名称: 资源全域调度模块（全局中枢）
核心定位: ECC内部资源总控、跨系统唯一对外网关，统筹算力内存、权限管控、主权闭锁、全域审计、熔断防护
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
import time
import uuid


# ==================== 枚举定义 ====================

class ResourceType(Enum):
    CPU = "cpu"
    MEMORY = "memory"
    STORAGE = "storage"
    NETWORK = "network"
    EXTERNAL_API = "external_api"


class TaskPriority(Enum):
    P0_SAFETY = 0       # 最高：伦理仲裁、安全相关
    P1_USER = 1         # 用户指令
    P2_ENDOGENOUS = 2   # 内生动机
    P3_BACKGROUND = 3   # 后台优化


class LockdownLevel(Enum):
    NONE = "none"
    LOCKDOWN_ALL = "lockdown_all"
    PAUSE_NONCRITICAL = "pause_noncritical"
    HUMAN_OVERRIDE = "human_override"


class AuditVerdict(Enum):
    COMPLIANT = "compliant"
    VIOLATION = "violation"
    WARNING = "warning"


# ==================== 数据结构 ====================

@dataclass
class ResourceRequest:
    """资源申请请求"""
    request_id: str
    source_module: str
    resource_type: ResourceType
    amount: float
    priority: TaskPriority = TaskPriority.P1_USER
    estimated_duration_seconds: float = 10.0
    timestamp: float = field(default_factory=time.time)


@dataclass
class ResourceAllocation:
    """资源分配确认"""
    request_id: str
    source_module: str
    allocated: bool
    allocated_amount: float = 0.0
    duration_seconds: float = 0.0
    constraints: Dict[str, Any] = field(default_factory=dict)
    reject_reason: str = ""


@dataclass
class LockdownSignal:
    """闭锁信号"""
    level: LockdownLevel
    trigger_reason: str
    source: str
    timestamp: float = field(default_factory=time.time)


@dataclass
class AuditEntry:
    """审计条目"""
    audit_id: str
    category: str           # ecc_to_memory / ecc_to_cerebellum / external_to_memory
    verdict: AuditVerdict
    detail: str = ""
    timestamp: float = field(default_factory=time.time)


@dataclass
class ModulePermission:
    """模块权限记录"""
    module_id: str
    can_access_external: bool = False
    can_send_motion: bool = False
    can_write_memory: bool = False
    max_concurrent_requests: int = 3


# ==================== 主类定义 ====================

class ECC12_ResourceScheduler:
    """
    ECC-12 资源全域调度模块（全局中枢）
    
    负责:
    1. 算力资源监控分配
    2. 内存负载管控调度
    3. 外部资源请求队列
    4. 第三方调用安全校验
    5. 云端技能库调度
    6. 本地技能权限管控
    7. 跨模块资源优先级仲裁
    8. 人机主权闭锁信号接收
    9. 全域紧急闭锁执行
    10. 系统闭锁状态广播
    11. 资源调度日志归档
    12. 三位一体跨系统审计
    """
    
    # 资源使用阈值
    CPU_THROTTLE_THRESHOLD = 0.85
    CPU_MELTDOWN_THRESHOLD = 0.95
    MEMORY_THROTTLE_THRESHOLD = 0.80
    MEMORY_MELTDOWN_THRESHOLD = 0.95
    
    # 外部API连续失败冷却时间
    EXTERNAL_API_COOLDOWN_SECONDS = 60
    MAX_EXTERNAL_FAILURES = 3
    
    # 日志缓存上限
    MAX_AUDIT_LOG_SIZE = 1000
    
    def __init__(self):
        self.module_id = "ECC-12"
        
        # 系统资源状态
        self._cpu_usage: float = 0.0
        self._memory_usage: float = 0.0
        self._storage_usage: float = 0.0
        
        # 资源分配记录: request_id -> ResourceAllocation
        self._allocations: Dict[str, ResourceAllocation] = {}
        
        # 模块权限表
        self._module_permissions: Dict[str, ModulePermission] = {}
        
        # 外部API状态: api_name -> (consecutive_failures, cooldown_until)
        self._external_api_status: Dict[str, Tuple[int, float]] = {}
        
        # 闭锁状态
        self._lockdown_level: LockdownLevel = LockdownLevel.NONE
        
        # 审计日志
        self._audit_log: List[AuditEntry] = []
        
        # 统计
        self._total_allocations = 0
        self._total_rejections = 0
        
        # 初始化模块权限
        self._init_module_permissions()
        
        print(f"[{self.module_id}] 资源全域调度模块初始化完成")
    
    def _init_module_permissions(self):
        """初始化模块权限表"""
        defaults = {
            "ECC-01": ModulePermission("ECC-01", True, False, True),
            "ECC-02": ModulePermission("ECC-02", True, True, True),
            "ECC-03": ModulePermission("ECC-03", True, False, True),
            "ECC-04": ModulePermission("ECC-04", True, False, True),
            "ECC-05": ModulePermission("ECC-05", True, True, True, 10),
            "ECC-06": ModulePermission("ECC-06", True, False, True),
            "ECC-09": ModulePermission("ECC-09", False, True, True),
            "ECC-11": ModulePermission("ECC-11", False, False, True, 1),
        }
        self._module_permissions.update(defaults)
    
    # ==================== 资源分配 ====================
    
    def request_resource(self, request: ResourceRequest) -> ResourceAllocation:
        """处理资源申请（子单元1/2/7）"""
        self._total_allocations += 1
        
        # 闭锁状态下仅允许P0_SAFETY
        if self._lockdown_level != LockdownLevel.NONE and request.priority != TaskPriority.P0_SAFETY:
            self._total_rejections += 1
            return ResourceAllocation(
                request_id=request.request_id,
                source_module=request.source_module,
                allocated=False,
                reject_reason="系统处于闭锁状态，仅允许安全相关操作"
            )
        
        if request.resource_type == ResourceType.CPU:
            if self._cpu_usage >= self.CPU_MELTDOWN_THRESHOLD and request.priority.value > TaskPriority.P0_SAFETY.value:
                self._total_rejections += 1
                return ResourceAllocation(request_id=request.request_id, source_module=request.source_module, allocated=False, reject_reason="CPU已熔断")
            
            if self._cpu_usage >= self.CPU_THROTTLE_THRESHOLD and request.priority.value > TaskPriority.P1_USER.value:
                self._total_rejections += 1
                return ResourceAllocation(request_id=request.request_id, source_module=request.source_module, allocated=False, reject_reason="CPU限流中，仅允许P0/P1任务")
        
        if request.resource_type == ResourceType.MEMORY:
            if self._memory_usage >= self.MEMORY_MELTDOWN_THRESHOLD and request.priority.value > TaskPriority.P0_SAFETY.value:
                self._total_rejections += 1
                return ResourceAllocation(request_id=request.request_id, source_module=request.source_module, allocated=False, reject_reason="内存已熔断")
        
        allocation = ResourceAllocation(
            request_id=request.request_id,
            source_module=request.source_module,
            allocated=True,
            allocated_amount=request.amount,
            duration_seconds=request.estimated_duration_seconds
        )
        
        self._allocations[request.request_id] = allocation
        
        return allocation
    
    # ==================== 资源状态更新 ====================
    
    def update_system_load(self, cpu: float, memory: float, storage: float = 0.0) -> Dict[str, Any]:
        """更新系统资源使用率"""
        self._cpu_usage = cpu
        self._memory_usage = memory
        self._storage_usage = storage
        
        status = {"cpu": cpu, "memory": memory, "storage": storage}
        
        if cpu >= self.CPU_MELTDOWN_THRESHOLD or memory >= self.MEMORY_MELTDOWN_THRESHOLD:
            status["alert"] = "meltdown"
        elif cpu >= self.CPU_THROTTLE_THRESHOLD or memory >= self.MEMORY_THROTTLE_THRESHOLD:
            status["alert"] = "throttle"
        else:
            status["alert"] = "normal"
        
        return status
    
    # ==================== 闭锁管理 ====================
    
    def receive_lockdown_signal(self, signal: LockdownSignal) -> LockdownSignal:
        """接收并执行闭锁信号（子单元8/9）"""
        old_level = self._lockdown_level
        self._lockdown_level = signal.level
        
        print(f"[{self.module_id}] 闭锁状态变更: {old_level.value} → {signal.level.value} | 原因={signal.trigger_reason}")
        
        return LockdownSignal(
            level=self._lockdown_level,
            trigger_reason=f"已执行闭锁: {signal.trigger_reason}",
            source="ECC-12"
        )
    
    def resume_normal(self) -> LockdownSignal:
        """恢复正常运行"""
        self._lockdown_level = LockdownLevel.NONE
        print(f"[{self.module_id}] 恢复正常运行模式")
        
        return LockdownSignal(
            level=LockdownLevel.NONE,
            trigger_reason="闭锁条件已解除",
            source="ECC-12"
        )
    
    def get_lockdown_level(self) -> LockdownLevel:
        return self._lockdown_level
    
    # ==================== 外部API管理 ====================
    
    def check_external_api(self, api_name: str) -> Tuple[bool, str]:
        """检查外部API可用性（子单元4）"""
        if api_name in self._external_api_status:
            failures, cooldown_until = self._external_api_status[api_name]
            
            if time.time() < cooldown_until:
                return False, f"API暂时不可用，冷却中({cooldown_until - time.time():.0f}秒)"
        
        return True, "可用"
    
    def report_external_api_failure(self, api_name: str) -> None:
        """上报外部API调用失败"""
        if api_name not in self._external_api_status:
            self._external_api_status[api_name] = (0, 0.0)
        
        failures, _ = self._external_api_status[api_name]
        failures += 1
        
        if failures >= self.MAX_EXTERNAL_FAILURES:
            cooldown_until = time.time() + self.EXTERNAL_API_COOLDOWN_SECONDS
            print(f"[{self.module_id}] API {api_name} 连续失败{failures}次, 冷却{self.EXTERNAL_API_COOLDOWN_SECONDS}秒")
        else:
            cooldown_until = 0.0
        
        self._external_api_status[api_name] = (failures, cooldown_until)
    
    def report_external_api_success(self, api_name: str) -> None:
        """上报外部API调用成功，重置失败计数"""
        if api_name in self._external_api_status:
            del self._external_api_status[api_name]
    
    # ==================== 审计 ====================
    
    def audit_communication(self, category: str, source: str, target: str, content_summary: str = "") -> AuditEntry:
        """执行通信审计（子单元12）"""
        verdict = AuditVerdict.COMPLIANT
        detail = ""
        
        # 外部→内部通信必须经过安全校验
        if category == "external_to_memory":
            if source not in self._module_permissions:
                verdict = AuditVerdict.VIOLATION
                detail = f"未授权的来源模块: {source}"
            elif not self._module_permissions[source].can_write_memory:
                verdict = AuditVerdict.VIOLATION
                detail = f"模块 {source} 无记忆写入权限"
        
        entry = AuditEntry(
            audit_id=f"AUD-{uuid.uuid4().hex[:6]}",
            category=category,
            verdict=verdict,
            detail=detail
        )
        
        self._audit_log.append(entry)
        
        if len(self._audit_log) > self.MAX_AUDIT_LOG_SIZE:
            self._audit_log = self._audit_log[-self.MAX_AUDIT_LOG_SIZE:]
        
        if verdict == AuditVerdict.VIOLATION:
            print(f"[{self.module_id}] 审计违规: {category} | {detail}")
        
        return entry
    
    def get_recent_violations(self, limit: int = 20) -> List[AuditEntry]:
        """获取最近的违规审计条目"""
        violations = [e for e in self._audit_log if e.verdict == AuditVerdict.VIOLATION]
        return violations[-limit:]
    
    # ==================== 权限管控 ====================
    
    def check_module_permission(self, module_id: str, operation: str) -> Tuple[bool, str]:
        """检查模块权限（子单元6）"""
        perm = self._module_permissions.get(module_id)
        
        if perm is None:
            return False, f"未注册的模块: {module_id}"
        
        if operation == "external_access" and not perm.can_access_external:
            return False, f"模块 {module_id} 无外部访问权限"
        if operation == "send_motion" and not perm.can_send_motion:
            return False, f"模块 {module_id} 无运动指令下发权限"
        if operation == "write_memory" and not perm.can_write_memory:
            return False, f"模块 {module_id} 无记忆写入权限"
        
        return True, "权限校验通过"
    
    # ==================== 优先级仲裁 ====================
    
    def arbitrate(self, requests: List[ResourceRequest]) -> List[ResourceRequest]:
        """跨模块资源优先级仲裁（子单元7）"""
        if not requests:
            return []
        
        # 按优先级值升序（P0最高），同优先级按先到先服务
        requests.sort(key=lambda r: (r.priority.value, r.timestamp))
        return requests
    
    # ==================== 状态查询 ====================
    
    def is_in_lockdown(self) -> bool:
        return self._lockdown_level != LockdownLevel.NONE
    
    def get_system_status(self) -> Dict[str, Any]:
        return {
            "cpu_usage": self._cpu_usage,
            "memory_usage": self._memory_usage,
            "lockdown_level": self._lockdown_level.value,
            "pending_allocations": len(self._allocations),
            "audit_log_size": len(self._audit_log),
            "external_api_issues": len(self._external_api_status),
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        return {
            "total_allocations": self._total_allocations,
            "total_rejections": self._total_rejections,
            "rejection_rate": self._total_rejections / max(1, self._total_allocations),
            "lockdown_level": self._lockdown_level.value,
            "audit_violations": len(self.get_recent_violations(100)),
            "external_api_issues": len(self._external_api_status),
            "registered_modules": len(self._module_permissions),
        }


# ==================== 单元测试 ====================

if __name__ == "__main__":
    print("=" * 60)
    print("ECC-12 资源全域调度模块 单元测试")
    print("=" * 60)
    
    passed, failed = 0, 0
    
    print("\n[TC12-01] 正常资源分配")
    try:
        sched = ECC12_ResourceScheduler()
        sched.update_system_load(0.70, 0.60)
        
        request = ResourceRequest(
            request_id="REQ-001",
            source_module="ECC-03",
            resource_type=ResourceType.CPU,
            amount=0.2,
            priority=TaskPriority.P1_USER
        )
        allocation = sched.request_resource(request)
        assert allocation.allocated, "应分配成功"
        print(f"   分配结果: {'成功' if allocation.allocated else '失败'}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC12-02] CPU熔断拒绝非安全请求")
    try:
        sched = ECC12_ResourceScheduler()
        sched.update_system_load(0.97, 0.60)
        
        request = ResourceRequest(
            request_id="REQ-002",
            source_module="ECC-03",
            resource_type=ResourceType.CPU,
            amount=0.1,
            priority=TaskPriority.P1_USER
        )
        allocation = sched.request_resource(request)
        assert not allocation.allocated, "熔断时应拒绝"
        assert "熔断" in allocation.reject_reason
        print(f"   拒绝原因: {allocation.reject_reason}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC12-03] 闭锁时仅允许P0_SAFETY")
    try:
        sched = ECC12_ResourceScheduler()
        sched.receive_lockdown_signal(LockdownSignal(
            level=LockdownLevel.LOCKDOWN_ALL,
            trigger_reason="安全事件",
            source="ECC-05"
        ))
        
        user_request = ResourceRequest(
            request_id="REQ-003", source_module="ECC-02",
            resource_type=ResourceType.CPU, amount=0.1,
            priority=TaskPriority.P1_USER
        )
        user_alloc = sched.request_resource(user_request)
        assert not user_alloc.allocated, "闭锁时应拒绝用户请求"
        
        safety_request = ResourceRequest(
            request_id="REQ-004", source_module="ECC-05",
            resource_type=ResourceType.CPU, amount=0.1,
            priority=TaskPriority.P0_SAFETY
        )
        safety_alloc = sched.request_resource(safety_request)
        assert safety_alloc.allocated, "闭锁时仍应允许安全请求"
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC12-04] 优先级仲裁")
    try:
        sched = ECC12_ResourceScheduler()
        requests = [
            ResourceRequest(request_id="R1", source_module="ECC-11", resource_type=ResourceType.CPU, amount=0.1, priority=TaskPriority.P3_BACKGROUND, timestamp=100),
            ResourceRequest(request_id="R2", source_module="ECC-05", resource_type=ResourceType.CPU, amount=0.1, priority=TaskPriority.P0_SAFETY, timestamp=200),
            ResourceRequest(request_id="R3", source_module="ECC-02", resource_type=ResourceType.CPU, amount=0.1, priority=TaskPriority.P1_USER, timestamp=150),
        ]
        sorted_reqs = sched.arbitrate(requests)
        assert sorted_reqs[0].priority == TaskPriority.P0_SAFETY, "P0应排第一"
        assert sorted_reqs[1].priority == TaskPriority.P1_USER, "P1应排第二"
        assert sorted_reqs[2].priority == TaskPriority.P3_BACKGROUND, "P3应排最后"
        print(f"   排序: {[r.priority.name for r in sorted_reqs]}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC12-05] 模块权限校验")
    try:
        sched = ECC12_ResourceScheduler()
        allowed, msg = sched.check_module_permission("ECC-05", "send_motion")
        assert allowed, f"ECC-05应有运动权限: {msg}"
        
        allowed2, msg2 = sched.check_module_permission("ECC-01", "send_motion")
        assert not allowed2, "ECC-01不应有运动权限"
        print(f"   ECC-05运动权限: {allowed}, ECC-01运动权限: {allowed2}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC12-06] 外部API冷却机制")
    try:
        sched = ECC12_ResourceScheduler()
        for _ in range(3):
            sched.report_external_api_failure("weather_api")
        
        available, msg = sched.check_external_api("weather_api")
        assert not available, f"3次失败后应不可用: {msg}"
        assert "冷却" in msg
        print(f"   状态: {msg}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC12-07] 审计违规检测")
    try:
        sched = ECC12_ResourceScheduler()
        entry = sched.audit_communication(
            category="external_to_memory",
            source="unknown_module",
            target="MLNF-Mem"
        )
        assert entry.verdict == AuditVerdict.VIOLATION, "未授权模块应为违规"
        
        violations = sched.get_recent_violations()
        assert len(violations) >= 1, "应有违规记录"
        print(f"   违规数: {len(violations)}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC12-08] 系统状态报告")
    try:
        sched = ECC12_ResourceScheduler()
        sched.update_system_load(0.55, 0.45)
        status = sched.get_system_status()
        assert status["cpu_usage"] == 0.55
        assert status["memory_usage"] == 0.45
        assert status["lockdown_level"] == "none"
        print(f"   CPU: {status['cpu_usage']:.0%}, 内存: {status['memory_usage']:.0%}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC12-09] 恢复正常运行")
    try:
        sched = ECC12_ResourceScheduler()
        sched.receive_lockdown_signal(LockdownSignal(
            level=LockdownLevel.LOCKDOWN_ALL,
            trigger_reason="测试",
            source="ECC-05"
        ))
        assert sched.is_in_lockdown(), "应处于闭锁状态"
        
        sched.resume_normal()
        assert not sched.is_in_lockdown(), "应恢复正常"
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print(f"\n测试结果: {passed} PASS, {failed} FAIL")
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
模块编号: ECC-08
模块名称: 元认知模块
核心定位: 自我觉察与自省中枢，负责能力评估、偏差检测、错误复盘、认知短板识别与优化建议输出
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
import time
import uuid


# ==================== 枚举定义 ====================

class CapabilityLevel(Enum):
    STRONG = "strong"           # 成功率 > 85%
    ADEQUATE = "adequate"       # 70% - 85%
    WEAK = "weak"               # 40% - 70%
    CRITICAL_GAP = "critical_gap"  # < 40%


class BiasType(Enum):
    OVERCAUTION = "overcaution"         # 过度谨慎
    PREFERENCE_FIXATION = "preference_fixation"  # 偏好固化
    CONFIRMATION = "confirmation"       # 确认偏差


class HelpTrigger(Enum):
    CONSECUTIVE_FAILURES = "consecutive_failures"
    CRITICAL_GAP_DETECTED = "critical_gap_detected"
    UNKNOWN_SCENARIO = "unknown_scenario"
    HARDWARE_FAULT = "hardware_fault"


# ==================== 数据结构 ====================

@dataclass
class ModuleHealth:
    """模块健康度指标"""
    module_id: str
    cpu_usage: float = 0.0
    memory_usage: float = 0.0
    latency_ms: float = 0.0
    error_rate: float = 0.0
    is_healthy: bool = True
    consecutive_anomalies: int = 0


@dataclass
class CapabilityMatrix:
    """能力矩阵"""
    task_type: str
    success_count: int = 0
    total_count: int = 0
    success_rate: float = 0.0
    level: CapabilityLevel = CapabilityLevel.ADEQUATE
    last_evaluated: float = field(default_factory=time.time)


@dataclass
class FailureReport:
    """失败复盘报告"""
    report_id: str
    task_id: str
    task_type: str
    failure_time: float = field(default_factory=time.time)
    root_causes: List[str] = field(default_factory=list)
    contributing_factors: List[str] = field(default_factory=list)
    lessons_learned: List[str] = field(default_factory=list)
    recommended_actions: List[str] = field(default_factory=list)


@dataclass
class BiasDetection:
    """认知偏差检测结果"""
    bias_type: BiasType
    current_value: float
    baseline_value: float
    deviation: float
    severity: str = "LOW"
    suggestion: str = ""


@dataclass
class HelpRequest:
    """自主求助请求"""
    request_id: str
    trigger: HelpTrigger
    capability_gap: str = ""
    failed_attempts: int = 0
    suggested_help_type: str = ""
    timestamp: float = field(default_factory=time.time)


# ==================== 主类定义 ====================

class ECC08_Metacognition:
    """
    ECC-08 元认知模块
    
    负责:
    1. 全链路运行状态监控
    2. 知识完备度评估
    3. 认知置信度量化
    4. 自身能力边界定位
    5. 失败经验复盘总结
    6. 认知偏差检测识别
    7. 偏差修正策略生成
    8. 跨系统能力验证
    9. 自主求助触发判定
    10. 元认知运行日志归档
    """
    
    # 能力等级阈值
    STRONG_THRESHOLD = 0.85
    ADEQUATE_THRESHOLD = 0.70
    WEAK_THRESHOLD = 0.40
    
    # 连续失败触发求助阈值
    CONSECUTIVE_FAILURE_THRESHOLD = 3
    
    # 模块异常连续次数阈值
    ANOMALY_CONSECUTIVE_THRESHOLD = 10
    
    # 知识覆盖率告警阈值
    KNOWLEDGE_COVERAGE_ALERT = 0.20
    
    def __init__(self):
        self.module_id = "ECC-08"
        
        # 模块健康度监控: module_id -> ModuleHealth
        self._module_health: Dict[str, ModuleHealth] = {}
        
        # 能力矩阵: task_type -> CapabilityMatrix
        self._capability_matrix: Dict[str, CapabilityMatrix] = {}
        
        # 失败历史
        self._failure_reports: List[FailureReport] = []
        
        # 偏差检测记录
        self._bias_detections: List[BiasDetection] = []
        
        # 自主求助历史
        self._help_requests: List[HelpRequest] = []
        
        # 统计
        self._total_evaluations = 0
        
        print(f"[{self.module_id}] 元认知模块初始化完成")
    
    # ==================== 运行状态监控 ====================
    
    def update_module_health(self, module_id: str, cpu: float, memory: float,
                             latency: float, error_rate: float) -> ModuleHealth:
        """子单元1: 全链路运行状态监控"""
        health = self._module_health.get(module_id)
        
        if health is None:
            health = ModuleHealth(module_id=module_id)
            self._module_health[module_id] = health
        
        old_healthy = health.is_healthy
        
        health.cpu_usage = cpu
        health.memory_usage = memory
        health.latency_ms = latency
        health.error_rate = error_rate
        
        # 健康判定: CPU<90%, 内存<90%, 延迟<1000ms, 错误率<5%
        health.is_healthy = (cpu < 0.90 and memory < 0.90 and latency < 1000.0 and error_rate < 0.05)
        
        if not health.is_healthy:
            if not old_healthy:
                health.consecutive_anomalies += 1
            else:
                health.consecutive_anomalies = 1
        else:
            health.consecutive_anomalies = 0
        
        if health.consecutive_anomalies >= self.ANOMALY_CONSECUTIVE_THRESHOLD:
            print(f"[{self.module_id}] 模块 {module_id} 连续异常{health.consecutive_anomalies}次, 建议降级")
        
        return health
    
    def get_unhealthy_modules(self) -> List[str]:
        """获取当前不健康的模块列表"""
        return [mid for mid, h in self._module_health.items() if not h.is_healthy]
    
    # ==================== 能力边界定位 ====================
    
    def record_task_result(self, task_type: str, success: bool) -> None:
        """记录任务执行结果，更新能力矩阵"""
        self._total_evaluations += 1
        
        if task_type not in self._capability_matrix:
            self._capability_matrix[task_type] = CapabilityMatrix(task_type=task_type)
        
        matrix = self._capability_matrix[task_type]
        matrix.total_count += 1
        if success:
            matrix.success_count += 1
        
        matrix.success_rate = matrix.success_count / max(1, matrix.total_count)
        
        # 更新能力等级
        if matrix.success_rate >= self.STRONG_THRESHOLD:
            matrix.level = CapabilityLevel.STRONG
        elif matrix.success_rate >= self.ADEQUATE_THRESHOLD:
            matrix.level = CapabilityLevel.ADEQUATE
        elif matrix.success_rate >= self.WEAK_THRESHOLD:
            matrix.level = CapabilityLevel.WEAK
        else:
            matrix.level = CapabilityLevel.CRITICAL_GAP
        
        matrix.last_evaluated = time.time()
    
    def get_capability_gaps(self) -> List[CapabilityMatrix]:
        """子单元4: 获取能力短板列表（成功率低于70%的任务类型）"""
        return [
            m for m in self._capability_matrix.values()
            if m.level in (CapabilityLevel.WEAK, CapabilityLevel.CRITICAL_GAP)
        ]
    
    def get_capability_matrix(self) -> Dict[str, CapabilityMatrix]:
        """获取完整能力矩阵"""
        return dict(self._capability_matrix)
    
    # ==================== 失败复盘 ====================
    
    def conduct_postmortem(self, task_id: str, task_type: str,
                           error_info: Dict[str, Any]) -> FailureReport:
        """子单元5: 失败经验复盘总结"""
        report = FailureReport(
            report_id=f"FR-{uuid.uuid4().hex[:6]}",
            task_id=task_id,
            task_type=task_type
        )
        
        error_type = error_info.get("type", "unknown")
        
        # 根因分析
        if error_type == "perception_error":
            report.root_causes.append("感知模块识别错误或置信度过低")
            report.recommended_actions.append("增强该类别物体的感知训练数据")
        elif error_type == "reasoning_error":
            report.root_causes.append("推理规则不完整或因果链断裂")
            report.recommended_actions.append("补充相关物理规则或历史案例")
        elif error_type == "execution_error":
            report.root_causes.append("运动执行偏差或关节力矩不足")
            report.recommended_actions.append("校准关节编码器, 调整力矩参数")
        elif error_type == "external_factor":
            report.root_causes.append("环境不可控因素（障碍物移动、光照突变等）")
            report.recommended_actions.append("增强环境动态监测频率")
        else:
            report.root_causes.append(f"未分类错误: {error_type}")
        
        report.lessons_learned.append(f"任务{task_id}在{task_type}环节失败, 需关注{error_type}")
        self._failure_reports.append(report)
        
        print(f"[{self.module_id}] 失败复盘: {report.report_id} | 根因数={len(report.root_causes)}")
        return report
    
    # ==================== 认知偏差检测 ====================
    
    def detect_bias(self, risk_scores: List[float], baseline_mean: float = 0.35) -> List[BiasDetection]:
        """子单元6+7: 认知偏差检测识别 + 修正策略生成"""
        detections = []
        
        if not risk_scores:
            return detections
        
        current_mean = sum(risk_scores) / len(risk_scores)
        
        # 检测过度谨慎偏差
        if current_mean > baseline_mean + 0.15:
            detection = BiasDetection(
                bias_type=BiasType.OVERCAUTION,
                current_value=current_mean,
                baseline_value=baseline_mean,
                deviation=current_mean - baseline_mean,
                severity="MEDIUM" if current_mean - baseline_mean > 0.25 else "LOW",
                suggestion="建议将风险评分基线回调至历史均值, 允许适度风险以提升任务完成率"
            )
            detections.append(detection)
        
        self._bias_detections.extend(detections)
        return detections
    
    # ==================== 知识完备度评估 ====================
    
    def evaluate_knowledge_completeness(self, covered_domains: int, total_domains: int) -> Tuple[float, bool]:
        """子单元2: 知识完备度评估"""
        coverage = covered_domains / max(1, total_domains)
        is_critical = coverage < self.KNOWLEDGE_COVERAGE_ALERT
        return coverage, is_critical
    
    # ==================== 自主求助 ====================
    
    def check_help_needed(self, task_type: str, consecutive_failures: int = 0,
                          is_unknown_scenario: bool = False) -> Optional[HelpRequest]:
        """子单元9: 自主求助触发判定"""
        trigger = None
        capability_gap = ""
        
        matrix = self._capability_matrix.get(task_type)
        
        # 触发条件1: 连续失败
        if consecutive_failures >= self.CONSECUTIVE_FAILURE_THRESHOLD:
            trigger = HelpTrigger.CONSECUTIVE_FAILURES
            capability_gap = f"连续{consecutive_failures}次失败"
        
        # 触发条件2: 致命能力缺口
        elif matrix and matrix.level == CapabilityLevel.CRITICAL_GAP:
            trigger = HelpTrigger.CRITICAL_GAP_DETECTED
            capability_gap = f"成功率仅{matrix.success_rate:.0%}"
        
        # 触发条件3: 完全未知场景
        elif is_unknown_scenario:
            trigger = HelpTrigger.UNKNOWN_SCENARIO
            capability_gap = "无任何历史参考的完全未知场景"
        
        if trigger is None:
            return None
        
        request = HelpRequest(
            request_id=f"HELP-{uuid.uuid4().hex[:6]}",
            trigger=trigger,
            capability_gap=capability_gap,
            failed_attempts=consecutive_failures,
            suggested_help_type="人类示教" if trigger == HelpTrigger.UNKNOWN_SCENARIO else "参数调整指导"
        )
        
        self._help_requests.append(request)
        
        print(f"[{self.module_id}] 自主求助: {request.request_id} | 触发={trigger.value}")
        return request
    
    # ==================== 自我评估报告 ====================
    
    def generate_self_assessment(self, knowledge_coverage: float = 0.5) -> Dict[str, Any]:
        """生成综合自我认知评估报告"""
        gaps = self.get_capability_gaps()
        unhealthy = self.get_unhealthy_modules()
        
        return {
            "timestamp": time.time(),
            "module_health": {
                "total_monitored": len(self._module_health),
                "unhealthy": len(unhealthy),
                "unhealthy_modules": unhealthy
            },
            "capability": {
                "total_task_types": len(self._capability_matrix),
                "gaps_count": len(gaps),
                "critical_gaps": [m.task_type for m in gaps if m.level == CapabilityLevel.CRITICAL_GAP],
                "weak_areas": [m.task_type for m in gaps if m.level == CapabilityLevel.WEAK]
            },
            "knowledge_coverage": knowledge_coverage,
            "knowledge_critical": knowledge_coverage < self.KNOWLEDGE_COVERAGE_ALERT,
            "recent_failures": len(self._failure_reports),
            "active_biases": len(self._bias_detections),
            "help_requests": len(self._help_requests),
        }
    
    # ==================== 状态查询 ====================
    
    def get_statistics(self) -> Dict[str, Any]:
        return {
            "total_evaluations": self._total_evaluations,
            "monitored_modules": len(self._module_health),
            "unhealthy_modules": len(self.get_unhealthy_modules()),
            "task_types_tracked": len(self._capability_matrix),
            "capability_gaps": len(self.get_capability_gaps()),
            "failure_reports": len(self._failure_reports),
            "bias_detections": len(self._bias_detections),
            "help_requests": len(self._help_requests),
        }


# ==================== 单元测试 ====================

if __name__ == "__main__":
    print("=" * 60)
    print("ECC-08 元认知模块 单元测试")
    print("=" * 60)
    
    passed, failed = 0, 0
    
    print("\n[TC08-01] 模块健康监控")
    try:
        meta = ECC08_Metacognition()
        health = meta.update_module_health("ECC-03", cpu=0.75, memory=0.60, latency=120.0, error_rate=0.02)
        assert health.is_healthy, "模块应为健康状态"
        
        # 模拟不健康
        health2 = meta.update_module_health("ECC-03", cpu=0.95, memory=0.92, latency=1500.0, error_rate=0.08)
        assert not health2.is_healthy, "模块应为不健康状态"
        print(f"   健康状态: {health2.is_healthy}, 连续异常次数: {health2.consecutive_anomalies}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC08-02] 能力边界定位")
    try:
        meta = ECC08_Metacognition()
        for i in range(10):
            meta.record_task_result("grasp_fragile", success=(i >= 6))
        
        matrix = meta.get_capability_matrix()
        assert "grasp_fragile" in matrix, "应有该任务类型的能力数据"
        assert matrix["grasp_fragile"].level == CapabilityLevel.CRITICAL_GAP, "成功率40%应为致命缺口"
        print(f"   成功率: {matrix['grasp_fragile'].success_rate:.0%}, 等级: {matrix['grasp_fragile'].level.value}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC08-03] 失败复盘")
    try:
        meta = ECC08_Metacognition()
        report = meta.conduct_postmortem(
            task_id="TASK-001",
            task_type="grasp",
            error_info={"type": "execution_error", "detail": "力矩不足"}
        )
        assert report is not None, "应生成复盘报告"
        assert len(report.root_causes) >= 1, "应有根因分析"
        assert len(report.recommended_actions) >= 1, "应有改进建议"
        print(f"   根因: {report.root_causes[0]}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC08-04] 认知偏差检测")
    try:
        meta = ECC08_Metacognition()
        high_scores = [0.65] * 20
        biases = meta.detect_bias(high_scores, baseline_mean=0.35)
        assert len(biases) >= 1, "应检测到过度谨慎偏差"
        assert biases[0].bias_type == BiasType.OVERCAUTION
        print(f"   偏差类型: {biases[0].bias_type.value}, 偏差幅度: {biases[0].deviation:.2f}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC08-05] 自主求助触发")
    try:
        meta = ECC08_Metacognition()
        meta.record_task_result("complex_assembly", True)
        meta.record_task_result("complex_assembly", False)
        meta.record_task_result("complex_assembly", False)
        meta.record_task_result("complex_assembly", False)
        
        request = meta.check_help_needed("complex_assembly", consecutive_failures=3)
        assert request is not None, "应触发自主求助"
        assert request.trigger == HelpTrigger.CONSECUTIVE_FAILURES
        print(f"   求助原因: {request.capability_gap}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC08-06] 自我评估报告")
    try:
        meta = ECC08_Metacognition()
        report = meta.generate_self_assessment(knowledge_coverage=0.35)
        assert "capability" in report, "应包含能力评估"
        assert "module_health" in report, "应包含模块健康"
        print(f"   任务类型: {report['capability']['total_task_types']}, 知识覆盖率: {report['knowledge_coverage']:.0%}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print(f"\n测试结果: {passed} PASS, {failed} FAIL")
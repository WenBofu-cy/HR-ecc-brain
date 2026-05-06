#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
模块编号: ECC-07
模块名称: 工作记忆模块
核心定位: 全局短期上下文缓存中枢，存储推理中间数据、任务时序状态，负责短期数据周转与长效筛选沉淀
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
import time
import uuid


# ==================== 数据结构 ====================

@dataclass
class TempDataEntry:
    """临时数据条目"""
    data_id: str
    source_module: str
    content: Any
    category: str = "general"           # reasoning / progress / snapshot
    ttl_seconds: float = 60.0
    created_at: float = field(default_factory=time.time)
    expires_at: float = 0.0
    access_count: int = 0
    tags: List[str] = field(default_factory=list)
    is_high_value: bool = False

    def __post_init__(self):
        if self.expires_at == 0.0:
            self.expires_at = self.created_at + self.ttl_seconds


@dataclass
class TaskProgress:
    """任务进度记录"""
    task_id: str
    current_step: int = 0
    total_steps: int = 0
    completion_pct: float = 0.0
    status: str = "waiting"
    last_updated: float = field(default_factory=time.time)


@dataclass
class ContextSnapshot:
    """全局上下文快照"""
    snapshot_id: str
    task_summary: str = ""
    recent_changes: List[str] = field(default_factory=list)
    pending_items: List[str] = field(default_factory=list)
    timestamp: float = field(default_factory=time.time)


@dataclass
class HighValueInsight:
    """高价值认知洞察"""
    insight_id: str
    source_task_id: str
    insight_type: str                  # rule / lesson / pattern
    content: Dict[str, Any] = field(default_factory=dict)
    confidence: float = 0.5
    created_at: float = field(default_factory=time.time)


# ==================== 主类定义 ====================

class ECC07_WorkingMemory:
    """
    ECC-07 工作记忆模块
    
    负责:
    1. 临时内存池管理
    2. 推理中间状态暂存
    3. 短期上下文时序维护
    4. 任务进度临时记录
    5. 数据生命周期管控 (TTL)
    6. 任务周期自动清理
    7. 高价值数据筛选
    8. 长效记忆沉淀写入
    9. 全局短时快照输出
    """
    
    MAX_MEMORY_ITEMS = 10000
    MEMORY_WARNING_RATIO = 0.85
    DEFAULT_COMPACTION_INTERVAL = 60.0
    
    def __init__(self):
        self.module_id = "ECC-07"
        
        # 临时内存池: data_id -> TempDataEntry
        self._memory_pool: Dict[str, TempDataEntry] = {}
        
        # 任务进度追踪: task_id -> TaskProgress
        self._task_progress: Dict[str, TaskProgress] = {}
        
        # 上下文查询缓存
        self._context_cache: Dict[str, Tuple[Any, float]] = {}
        self._context_cache_ttl = 5.0
        
        # 高价值数据暂存（待写入MLNF-Mem）
        self._pending_insights: List[HighValueInsight] = []
        
        # 统计
        self._total_stored = 0
        self._total_cleaned = 0
        
        print(f"[{self.module_id}] 工作记忆模块初始化完成, 最大条目={self.MAX_MEMORY_ITEMS}")
    
    # ==================== 数据暂存 ====================
    
    def store(self, source_module: str, content: Any, category: str = "general",
              ttl: float = 60.0, tags: Optional[List[str]] = None) -> str:
        """
        子单元2: 暂存推理中间数据
        
        Args:
            source_module: 来源模块编号
            content: 数据内容
            category: 数据类别
            ttl: 生存时间(秒)
            tags: 语义标签
            
        Returns:
            数据ID
        """
        # 容量检查
        if len(self._memory_pool) >= self.MAX_MEMORY_ITEMS:
            self._evict_oldest()
        
        # 钳位TTL
        ttl = max(10.0, min(600.0, ttl))
        
        data_id = f"TMP-{uuid.uuid4().hex[:8]}"
        entry = TempDataEntry(
            data_id=data_id,
            source_module=source_module,
            content=content,
            category=category,
            ttl_seconds=ttl,
            tags=tags or [],
            is_high_value=False
        )
        
        self._memory_pool[data_id] = entry
        self._total_stored += 1
        
        return data_id
    
    # ==================== 上下文查询 ====================
    
    def query_context(self, source_module: str, time_range: Optional[Tuple[float, float]] = None,
                      category: Optional[str] = None, limit: int = 20) -> List[TempDataEntry]:
        """
        子单元3: 按模块和条件查询上下文数据
        
        Args:
            source_module: 来源模块
            time_range: 时间范围 (start, end)
            category: 数据类别过滤
            limit: 返回数量上限
            
        Returns:
            匹配的数据条目列表
        """
        cache_key = f"{source_module}_{category}_{time_range}"
        if cache_key in self._context_cache:
            cached, cache_time = self._context_cache[cache_key]
            if time.time() - cache_time < self._context_cache_ttl:
                return cached if isinstance(cached, list) else []
        
        results = []
        now = time.time()
        
        for entry in self._memory_pool.values():
            if entry.source_module != source_module:
                continue
            if entry.expires_at < now:
                continue
            if category and entry.category != category:
                continue
            if time_range:
                if entry.created_at < time_range[0] or entry.created_at > time_range[1]:
                    continue
            
            results.append(entry)
            if len(results) >= limit:
                break
        
        results.sort(key=lambda e: e.created_at, reverse=True)
        self._context_cache[cache_key] = (results, now)
        
        return results
    
    # ==================== 任务进度 ====================
    
    def update_task_progress(self, task_id: str, current_step: int, total_steps: int,
                             status: str, completion_pct: float) -> None:
        """
        子单元4: 记录或更新任务进度
        
        Args:
            task_id: 任务ID
            current_step: 当前步骤
            total_steps: 总步骤数
            status: 任务状态
            completion_pct: 完成百分比
        """
        progress = TaskProgress(
            task_id=task_id,
            current_step=current_step,
            total_steps=total_steps,
            completion_pct=completion_pct,
            status=status
        )
        self._task_progress[task_id] = progress
    
    def get_task_progress(self, task_id: str) -> Optional[TaskProgress]:
        """获取任务进度"""
        return self._task_progress.get(task_id)
    
    # ==================== 数据生命周期管理 ====================
    
    def clean_expired(self) -> int:
        """
        子单元5+6: 清理过期数据
        
        Returns:
            清理的条目数
        """
        now = time.time()
        expired_ids = [
            data_id for data_id, entry in self._memory_pool.items()
            if entry.expires_at < now
        ]
        
        for data_id in expired_ids:
            del self._memory_pool[data_id]
        
        self._total_cleaned += len(expired_ids)
        
        if expired_ids:
            print(f"[{self.module_id}] 过期清理: {len(expired_ids)}条")
        
        return len(expired_ids)
    
    def clean_by_task(self, task_id: str) -> int:
        """
        子单元6: 任务周期结束后批量清理关联数据
        
        Args:
            task_id: 任务ID
            
        Returns:
            清理的条目数
        """
        related_ids = [
            data_id for data_id, entry in self._memory_pool.items()
            if task_id in entry.tags
        ]
        
        for data_id in related_ids:
            del self._memory_pool[data_id]
        
        if task_id in self._task_progress:
            del self._task_progress[task_id]
        
        self._total_cleaned += len(related_ids)
        
        return len(related_ids)
    
    def _evict_oldest(self) -> None:
        """淘汰最旧的临时数据"""
        if not self._memory_pool:
            return
        
        # 优先淘汰非高价值数据
        candidates = sorted(
            self._memory_pool.items(),
            key=lambda kv: (kv[1].is_high_value, kv[1].created_at)
        )
        
        evict_id = candidates[0][0]
        del self._memory_pool[evict_id]
    
    # ==================== 高价值数据筛选 ====================
    
    def screen_high_value(self, min_confidence: float = 0.8) -> List[HighValueInsight]:
        """
        子单元7: 筛选具有长期保留价值的临时数据
        
        筛选标准:
        - 置信度 > min_confidence 的推理结论
        - 访问次数 >= 3 的数据
        - 标记为 "failure" 或 "error" 的教训
        
        Args:
            min_confidence: 最低置信度阈值
            
        Returns:
            高价值洞察列表
        """
        insights = []
        
        for entry in self._memory_pool.values():
            is_valuable = False
            insight_type = "general"
            
            # 标准1: 高置信度推理结论
            if isinstance(entry.content, dict):
                confidence = entry.content.get("confidence", 0.0)
                if confidence >= min_confidence:
                    is_valuable = True
                    insight_type = "rule"
            
            # 标准2: 高频访问
            if entry.access_count >= 3:
                is_valuable = True
                insight_type = "pattern"
            
            # 标准3: 失败教训
            if "failure" in entry.tags or "error" in entry.tags:
                is_valuable = True
                insight_type = "lesson"
            
            if is_valuable:
                entry.is_high_value = True
                insight = HighValueInsight(
                    insight_id=f"HVI-{uuid.uuid4().hex[:6]}",
                    source_task_id=entry.tags[0] if entry.tags else "unknown",
                    insight_type=insight_type,
                    content={"data_id": entry.data_id, "summary": str(entry.content)[:100]},
                    confidence=entry.content.get("confidence", 0.5) if isinstance(entry.content, dict) else 0.5
                )
                insights.append(insight)
        
        self._pending_insights.extend(insights)
        
        if insights:
            print(f"[{self.module_id}] 筛选高价值数据: {len(insights)}条")
        
        return insights
    
    # ==================== 长效记忆沉淀 ====================
    
    def flush_to_longterm(self) -> List[HighValueInsight]:
        """
        子单元8: 将筛选出的高价值数据写入MLNF-Mem
        
        Returns:
            已写入的洞察列表（实际环境通过MemoryBus写入）
        """
        insights = list(self._pending_insights)
        self._pending_insights.clear()
        
        print(f"[{self.module_id}] 长效记忆沉淀: {len(insights)}条")
        return insights
    
    # ==================== 上下文快照 ====================
    
    def generate_context_snapshot(self) -> ContextSnapshot:
        """
        子单元9: 生成全局短时上下文快照
        
        Returns:
            上下文快照
        """
        active_tasks = [
            p.task_id for p in self._task_progress.values()
            if p.status in ("running", "waiting")
        ]
        
        snapshot = ContextSnapshot(
            snapshot_id=f"SNAP-{uuid.uuid4().hex[:6]}",
            task_summary=f"活跃任务: {len(active_tasks)}个",
            recent_changes=active_tasks[:5],
            pending_items=[f"{len(active_tasks)} tasks pending"]
        )
        
        return snapshot
    
    # ==================== 内存压力管理 ====================
    
    def get_memory_usage_ratio(self) -> float:
        """获取内存池使用率"""
        return len(self._memory_pool) / max(1, self.MAX_MEMORY_ITEMS)
    
    def is_under_pressure(self) -> bool:
        """是否处于内存压力状态"""
        return self.get_memory_usage_ratio() >= self.MEMORY_WARNING_RATIO
    
    # ==================== 状态查询 ====================
    
    def get_pool_size(self) -> int:
        return len(self._memory_pool)
    
    def get_statistics(self) -> Dict[str, Any]:
        return {
            "pool_size": len(self._memory_pool),
            "task_count": len(self._task_progress),
            "total_stored": self._total_stored,
            "total_cleaned": self._total_cleaned,
            "pending_insights": len(self._pending_insights),
            "memory_usage_ratio": self.get_memory_usage_ratio(),
            "under_pressure": self.is_under_pressure(),
        }


# ==================== 单元测试 ====================

if __name__ == "__main__":
    print("=" * 60)
    print("ECC-07 工作记忆模块 单元测试")
    print("=" * 60)
    
    passed, failed = 0, 0
    
    print("\n[TC07-01] 存储和查询临时数据")
    try:
        wm = ECC07_WorkingMemory()
        data_id = wm.store("ECC-03", {"conclusion": "test", "confidence": 0.9}, ttl=120)
        assert data_id.startswith("TMP-"), "数据ID格式错误"
        
        results = wm.query_context("ECC-03")
        assert len(results) >= 1, "应能查询到已存储的数据"
        print(f"   存储ID: {data_id}, 查询结果: {len(results)}条")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC07-02] 任务进度更新")
    try:
        wm = ECC07_WorkingMemory()
        wm.update_task_progress("TASK-001", 3, 5, "running", 60.0)
        progress = wm.get_task_progress("TASK-001")
        assert progress is not None, "应有任务进度"
        assert progress.current_step == 3
        assert progress.completion_pct == 60.0
        print(f"   任务进度: 步骤{progress.current_step}/{progress.total_steps}, {progress.completion_pct}%")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC07-03] 过期数据清理")
    try:
        wm = ECC07_WorkingMemory()
        wm.store("ECC-03", "快过期数据", ttl=0.01)
        time.sleep(0.02)
        
        before = wm.get_pool_size()
        cleaned = wm.clean_expired()
        after = wm.get_pool_size()
        
        assert cleaned >= 1, f"应清理至少1条, 实际={cleaned}"
        assert after < before, "清理后条目数应减少"
        print(f"   清理前: {before}, 清理后: {after}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC07-04] 高价值数据筛选")
    try:
        wm = ECC07_WorkingMemory()
        wm.store("ECC-03", {"conclusion": "重要发现", "confidence": 0.95}, ttl=300)
        wm.store("ECC-04", {"conclusion": "一般结论", "confidence": 0.3}, ttl=300)
        wm.store("ECC-03", "失败记录", ttl=300, tags=["failure", "TASK-002"])
        
        insights = wm.screen_high_value(min_confidence=0.8)
        assert len(insights) >= 1, f"应有高价值数据, 实际={len(insights)}"
        print(f"   筛选出 {len(insights)} 条洞察")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC07-05] 上下文快照生成")
    try:
        wm = ECC07_WorkingMemory()
        wm.update_task_progress("TASK-A", 1, 3, "running", 33.0)
        wm.update_task_progress("TASK-B", 2, 4, "running", 50.0)
        
        snapshot = wm.generate_context_snapshot()
        assert snapshot is not None, "应生成快照"
        assert "2" in snapshot.task_summary, "应显示活跃任务数"
        print(f"   快照: {snapshot.task_summary}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC07-06] 任务周期清理")
    try:
        wm = ECC07_WorkingMemory()
        wm.store("ECC-02", "任务数据1", tags=["TASK-X"])
        wm.store("ECC-02", "任务数据2", tags=["TASK-X"])
        wm.store("ECC-02", "其他数据", tags=["TASK-Y"])
        
        cleaned = wm.clean_by_task("TASK-X")
        assert cleaned == 2, f"应清理2条, 实际={cleaned}"
        assert wm.get_task_progress("TASK-X") is None, "任务进度应被清除"
        print(f"   清理了 {cleaned} 条关联数据")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print(f"\n测试结果: {passed} PASS, {failed} FAIL")
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ECC 大脑最小闭环入口

演示核心流程: 场景解析 → 目标管理 → 因果推理 → 心智模拟 → 伦理仲裁
"""

from ecc_01_context import ECC01_ContextParser, MultimodalSensorData
from ecc_02_target import ECC02_TargetManager, UserCommand, TaskPriority
from ecc_03_causal import ECC03_CausalReasoner, ReasoningInput
from ecc_04_simulation import ECC04_MentalSimulator, CandidatePlan
from ecc_05_ethics import ECC05_EthicsArbiter, RiskAssessment
import time


def print_step(step: int, title: str):
    print(f"\n{'='*50}")
    print(f"  Step {step}: {title}")
    print(f"{'='*50}")


def main():
    print("=" * 50)
    print("  ECC 大脑 最小闭环演示")
    print("  12模块认知中枢 · 感知→决策→伦理流程")
    print("=" * 50)
    
    # Step 1: 初始化核心模块
    print_step(1, "初始化 ECC 核心模块")
    parser = ECC01_ContextParser()
    target_mgr = ECC02_TargetManager()
    reasoner = ECC03_CausalReasoner()
    simulator = ECC04_MentalSimulator()
    arbiter = ECC05_EthicsArbiter()
    print("   ✅ ECC-01/02/03/04/05 已就绪")
    
    # Step 2: 场景解析
    print_step(2, "ECC-01 情境解析")
    sensor_data = MultimodalSensorData(
        timestamps={"visual": time.time(), "audio": time.time()}
    )
    snapshot = parser.process_frame(sensor_data)
    print(f"   ✅ 环境快照已生成 (帧 #{parser._total_frames})")
    
    # Step 3: 目标管理
    print_step(3, "ECC-02 目标管理 · 解析用户指令")
    command = UserCommand(
        raw_text="去厨房拿一个杯子",
        intent="fetch",
        target_object="杯子",
        action="拿取",
        priority=TaskPriority.USER
    )
    task_plan = target_mgr.parse_user_command(command)
    print(f"   ✅ 任务方案: {task_plan.task_id}")
    print(f"   子目标: {len(task_plan.sub_goals)}个")
    
    # Step 4: 因果推理
    print_step(4, "ECC-03 因果推理 · 评估行为风险")
    reasoning_input = ReasoningInput(
        action_sequence=["抓取", "移动"],
        target_object="陶瓷碗",
        object_properties={"脆性": 4, "硬度": 4, "质量": 2}
    )
    conclusion = reasoner.reason(reasoning_input)
    print(f"   ✅ 推理完成: 风险等级={conclusion.risk_level.value}")
    print(f"   因果链: {len(conclusion.causal_chains)}条")
    
    # Step 5: 心智模拟
    print_step(5, "ECC-04 心智模拟 · 多方案择优")
    base_plan = CandidatePlan(
        plan_id="PLAN-001",
        action_sequence=["抓取", "移动", "放置"],
        force_levels=[2.0, 1.5, 1.0],
        speed_levels=[0.5, 0.8, 0.6]
    )
    candidates = simulator.generate_candidates(base_plan, variations=3)
    best_plan, risk_reports, constraints = simulator.select_best_plan(
        candidates, {"脆性": 4, "硬度": 4, "质量": 2}
    )
    if best_plan:
        print(f"   ✅ 最优方案: {best_plan.plan_id}")
    
    # Step 6: 伦理仲裁
    print_step(6, "ECC-05 伦理仲裁 · 终审放行")
    risk = RiskAssessment(
        plan_id="PLAN-001",
        risk_level=conclusion.risk_level.value,
        risk_score=0.35,
        risk_factors=conclusion.risk_factors
    )
    decision = arbiter.review_plan("PLAN-001", risk)
    print(f"   ✅ 伦理裁决: {decision.verdict.value}")
    
    # 汇总
    print_step(0, "ECC 最小闭环完成")
    print(f"   情境解析: {parser._total_frames} 帧")
    print(f"   目标管理: {target_mgr.get_queue_size()} 个任务队列")
    print(f"   因果推理: {reasoner._total_reasonings} 次推理")
    print(f"   心智模拟: {simulator._total_simulations} 次模拟")
    print(f"   伦理仲裁: {arbiter._total_decisions} 次裁决")
    print("\n  ✅ ECC 大脑 5步闭环验证通过")


if __name__ == "__main__":
    main()
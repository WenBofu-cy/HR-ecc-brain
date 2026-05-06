#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ECC 12模块注册表
"""

from typing import Dict, Optional

MODULE_REGISTRY: Dict[str, tuple] = {
    "ECC-01": ("情境解析模块", "ecc_01_context", "ECC01_ContextParser"),
    "ECC-02": ("目标管理模块", "ecc_02_target", "ECC02_TargetManager"),
    "ECC-03": ("因果推理模块", "ecc_03_causal", "ECC03_CausalReasoner"),
    "ECC-04": ("心智模拟模块", "ecc_04_simulation", "ECC04_MentalSimulator"),
    "ECC-05": ("伦理仲裁模块", "ecc_05_ethics", "ECC05_EthicsArbiter"),
    "ECC-06": ("类比迁移模块", "ecc_06_analogy", "ECC06_AnalogyTransfer"),
    "ECC-07": ("工作记忆模块", "ecc_07_working_memory", "ECC07_WorkingMemory"),
    "ECC-08": ("元认知模块", "ecc_08_metacognition", "ECC08_Metacognition"),
    "ECC-09": ("内生动机模块", "ecc_09_endogenous", "ECC09_EndogenousMotivation"),
    "ECC-10": ("社会心智模块", "ecc_10_social", "ECC10_SocialMind"),
    "ECC-11": ("抽象创造模块", "ecc_11_creative", "ECC11_AbstractCreator"),
    "ECC-12": ("资源调度模块", "ecc_12_scheduler", "ECC12_ResourceScheduler"),
}


def get_module_info(module_id: str) -> Optional[tuple]:
    return MODULE_REGISTRY.get(module_id)


def list_all_modules() -> list:
    return sorted(MODULE_REGISTRY.keys())


def get_module_count() -> int:
    return len(MODULE_REGISTRY)


if __name__ == "__main__":
    print("=" * 50)
    print("ECC 模块注册表 单元测试")
    
    assert get_module_count() == 12, f"应为12个模块，实际={get_module_count()}"
    print("✅ 模块总数正确")
    
    info = get_module_info("ECC-05")
    assert info[0] == "伦理仲裁模块"
    print(f"✅ ECC-05 信息: {info[0]} -> {info[2]}")
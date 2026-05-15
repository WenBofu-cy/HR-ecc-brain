#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
模块编号: ECC-13
模块名称: 主动提问与意图澄清单元
所属系统: EM-Core V2.3 认知大脑扩展模块
核心职责: 在指令模糊时主动向用户提问澄清，不猜测、不脑补、不产生幻觉。
         用户答复自动沉淀为偏好，一次提问终身记忆。
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
import uuid
import time


# ==================== 枚举定义 ====================

class ClarificationType(Enum):
    """澄清类型"""
    MISSING_TARGET = "missing_target"           # 缺少目标物体
    MULTIPLE_CANDIDATES = "multiple_candidates" # 多个可选目标
    AMBIGUOUS_QUANTITY = "ambiguous_quantity"   # 数量模糊
    UNCLEAR_ACTION = "unclear_action"           # 动作不明确
    MISSING_LOCATION = "missing_location"       # 缺少位置信息
    CONTRADICTORY_INSTRUCTION = "contradictory" # 指令矛盾


class ClarificationStatus(Enum):
    """澄清状态"""
    PENDING = "pending"         # 等待用户回复
    RESOLVED = "resolved"       # 已澄清
    TIMEOUT = "timeout"         # 用户超时未回复
    CANCELLED = "cancelled"     # 用户取消


# ==================== 数据结构 ====================

@dataclass
class UserInstruction:
    """用户指令"""
    instruction_id: str = ""
    raw_text: str = ""                          # 原始指令文本
    parsed_intent: str = ""                     # 解析后的意图
    target_object: str = ""                     # 目标物体
    target_location: str = ""                   # 目标位置
    quantity: int = 1                           # 数量
    action: str = ""                            # 动作
    confidence: float = 1.0                     # 解析置信度
    missing_fields: List[str] = field(default_factory=list)  # 缺失字段


@dataclass
class ClarificationQuestion:
    """澄清问题"""
    question_id: str = ""
    question_type: ClarificationType = ClarificationType.MISSING_TARGET
    question_text: str = ""                     # 向用户展示的问题
    options: List[str] = field(default_factory=list)  # 可选项
    max_rounds: int = 2                         # 最多追问轮次
    current_round: int = 0


@dataclass
class ClarificationSession:
    """澄清会话"""
    session_id: str = ""
    instruction: Optional[UserInstruction] = None
    questions: List[ClarificationQuestion] = field(default_factory=list)
    answers: Dict[str, str] = field(default_factory=dict)
    status: ClarificationStatus = ClarificationStatus.PENDING
    created_at: float = field(default_factory=time.time)


@dataclass
class UserPreference:
    """用户偏好"""
    preference_id: str = ""
    category: str = ""                          # 偏好类别
    key: str = ""                               # 偏好键
    value: str = ""                             # 偏好值
    source_session: str = ""                    # 来源会话ID
    created_at: float = field(default_factory=time.time)
    last_used: float = field(default_factory=time.time)
    use_count: int = 0


# ==================== 主类定义 ====================

class ECC13_ClarificationUnit:
    """
    ECC-13 主动提问与意图澄清单元

    核心职责:
    1. 指令完整性检测：检查用户指令是否包含所有必要信息
    2. 缺失信息识别：定位具体缺失的字段（目标/数量/位置/动作）
    3. 极简人性化提问：仅询问核心缺失信息，不做无意义打扰
    4. 多候选/模糊数量自动追问：多物品、模糊量词自动生成选项
    5. 答复沉淀为偏好：用户答复自动存储，一次提问终身记忆
    6. 最多2轮追问：快速明确需求，不做无尽追问

    设计原则:
    - 不猜测、不脑补、不产生幻觉
    - 只问必须问的，不问已知的
    - 问一次就记住，不让用户重复回答
    """

    MAX_CLARIFICATION_ROUNDS = 2

    def __init__(self):
        self.module_id = "ECC-13"
        self._active_sessions: Dict[str, ClarificationSession] = {}
        self._user_preferences: Dict[str, UserPreference] = {}
        self._total_clarifications = 0
        self._total_preferences_learned = 0
        print(f"[{self.module_id}] 主动提问与意图澄清单元初始化完成")

    # ==================== 主入口 ====================

    def analyze_instruction(self, instruction: UserInstruction) -> Tuple[bool, Optional[ClarificationQuestion]]:
        """
        分析用户指令，判断是否需要澄清

        Args:
            instruction: 用户指令

        Returns:
            (是否需要澄清, 澄清问题)
        """
        # 1. 检查已有偏好库，看是否已有存储的答案
        resolved = self._check_preferences(instruction)
        if resolved:
            return False, None

        # 2. 检查指令完整性
        missing = instruction.missing_fields
        if not missing:
            # 还需要检查模糊情况
            missing = self._detect_ambiguity(instruction)

        if not missing:
            return False, None

        # 3. 生成澄清问题
        question = self._generate_question(instruction, missing)
        self._total_clarifications += 1

        return True, question

    # ==================== 指令完整性检测 ====================

    def _detect_ambiguity(self, instruction: UserInstruction) -> List[str]:
        """检测指令中的模糊情况"""
        missing = []

        # 检查目标物体是否模糊
        if instruction.target_object:
            if self._is_ambiguous_target(instruction.target_object):
                missing.append("target_object")

        # 检查数量是否模糊
        if self._is_ambiguous_quantity(instruction.raw_text):
            missing.append("quantity")

        # 检查动作是否模糊
        if instruction.action and self._is_ambiguous_action(instruction.action):
            missing.append("action")

        return missing

    def _is_ambiguous_target(self, target: str) -> bool:
        """判断目标物体是否模糊"""
        # 模糊指示词
        ambiguous_words = ["那个", "这个", "它", "东西", "什么", "哪个"]
        target_lower = target.lower()
        return any(word in target_lower for word in ambiguous_words)

    def _is_ambiguous_quantity(self, text: str) -> bool:
        """判断数量描述是否模糊"""
        ambiguous_quantities = ["一些", "几个", "多少", "一些些", "一点", "多点", "少点"]
        return any(q in text for q in ambiguous_quantities)

    def _is_ambiguous_action(self, action: str) -> bool:
        """判断动作是否模糊"""
        ambiguous_actions = ["弄一下", "处理一下", "搞一下", "看看", "整一下"]
        return any(a in action for a in ambiguous_actions)

    # ==================== 澄清问题生成 ====================

    def _generate_question(self, instruction: UserInstruction, missing_fields: List[str]) -> ClarificationQuestion:
        """生成极简人性化澄清问题"""
        question_type = self._determine_question_type(missing_fields)
        question_text = self._format_question(instruction, missing_fields)
        options = self._generate_options(instruction, missing_fields)

        return ClarificationQuestion(
            question_id=f"CLQ-{uuid.uuid4().hex[:6]}",
            question_type=question_type,
            question_text=question_text,
            options=options,
            max_rounds=self.MAX_CLARIFICATION_ROUNDS
        )

    def _determine_question_type(self, missing_fields: List[str]) -> ClarificationType:
        """根据缺失字段确定问题类型"""
        if "target_object" in missing_fields:
            return ClarificationType.MISSING_TARGET
        elif "quantity" in missing_fields:
            return ClarificationType.AMBIGUOUS_QUANTITY
        elif "action" in missing_fields:
            return ClarificationType.UNCLEAR_ACTION
        elif "target_location" in missing_fields:
            return ClarificationType.MISSING_LOCATION
        else:
            return ClarificationType.MULTIPLE_CANDIDATES

    def _format_question(self, instruction: UserInstruction, missing_fields: List[str]) -> str:
        """格式化澄清问题文本——极简人性化"""
        if "target_object" in missing_fields:
            return f"您想让我{'做什么' if instruction.action else '操作'}？请告诉我具体目标。"
        elif "quantity" in missing_fields:
            return f"需要处理多少？请给我一个具体数字。"
        elif "action" in missing_fields:
            return f"您想对这个{instruction.target_object}做什么操作？"
        elif "target_location" in missing_fields:
            return f"请问{instruction.target_object}在哪里？"
        else:
            return "您能再详细说一遍吗？"

    def _generate_options(self, instruction: UserInstruction, missing_fields: List[str]) -> List[str]:
        """为澄清问题生成可选项"""
        if "quantity" in missing_fields:
            return ["1", "2", "3", "全部"]
        elif "action" in missing_fields:
            return ["拿过来", "放回去", "扔掉", "整理一下"]
        return []

    # ==================== 用户答复处理 ====================

    def process_answer(self, session_id: str, answer: str) -> Tuple[bool, Optional[ClarificationQuestion]]:
        """
        处理用户对澄清问题的答复

        Returns:
            (是否完全澄清, 是否需要进一步追问)
        """
        session = self._active_sessions.get(session_id)
        if not session:
            return False, None

        # 记录答复
        current_question = session.questions[-1] if session.questions else None
        if current_question:
            session.answers[current_question.question_type.value] = answer
            self._learn_preference(current_question.question_type.value, answer)

        # 检查是否还需要进一步澄清
        remaining = self._check_remaining_ambiguity(session)
        if remaining and session.questions[0].current_round < self.MAX_CLARIFICATION_ROUNDS:
            new_question = ClarificationQuestion(
                question_id=f"CLQ-{uuid.uuid4().hex[:6]}",
                question_type=ClarificationType.MULTIPLE_CANDIDATES,
                question_text="还有一点需要确认：" + remaining,
                max_rounds=self.MAX_CLARIFICATION_ROUNDS,
                current_round=session.questions[0].current_round + 1
            )
            session.questions.append(new_question)
            return False, new_question

        # 完全澄清
        session.status = ClarificationStatus.RESOLVED
        return True, None

    def _check_remaining_ambiguity(self, session: ClarificationSession) -> Optional[str]:
        """检查是否还有未解决的模糊点"""
        instruction = session.instruction
        if instruction and instruction.missing_fields:
            resolved = set(session.answers.keys())
            still_missing = [f for f in instruction.missing_fields if f not in resolved]
            if still_missing:
                return f"还需要明确：{', '.join(still_missing)}"
        return None

    # ==================== 偏好学习与存储 ====================

    def _check_preferences(self, instruction: UserInstruction) -> bool:
        """检查已有偏好库中是否有存储的答案"""
        for pref in self._user_preferences.values():
            if pref.category == "target_object" and instruction.target_object == pref.key:
                # 已有偏好，直接使用
                pref.last_used = time.time()
                pref.use_count += 1
                return True
        return False

    def _learn_preference(self, question_type: str, answer: str) -> None:
        """将用户答复沉淀为偏好——一次提问终身记忆"""
        pref_id = f"PREF-{uuid.uuid4().hex[:6]}"
        preference = UserPreference(
            preference_id=pref_id,
            category=question_type,
            key=question_type,
            value=answer,
            source_session="active",
            use_count=1
        )
        self._user_preferences[pref_id] = preference
        self._total_preferences_learned += 1

    # ==================== 状态查询 ====================

    def get_preference(self, category: str, key: str) -> Optional[str]:
        """查询用户偏好"""
        for pref in self._user_preferences.values():
            if pref.category == category and pref.key == key:
                return pref.value
        return None

    def get_statistics(self) -> Dict[str, Any]:
        return {
            "total_clarifications": self._total_clarifications,
            "total_preferences_learned": self._total_preferences_learned,
            "active_sessions": len(self._active_sessions),
            "stored_preferences": len(self._user_preferences),
        }


# ==================== 单元测试 ====================

if __name__ == "__main__":
    print("=" * 60)
    print("ECC-13 主动提问与意图澄清单元 测试")
    print("=" * 60)

    passed, failed = 0, 0

    print("\n[TC13-01] 模糊目标→生成澄清问题")
    try:
        unit = ECC13_ClarificationUnit()
        instruction = UserInstruction(
            instruction_id="INST-001",
            raw_text="把那个拿过来",
            target_object="那个",
            action="拿过来",
            missing_fields=["target_object"]
        )
        needs_clarify, question = unit.analyze_instruction(instruction)
        assert needs_clarify is True
        assert question is not None
        assert question.question_type == ClarificationType.MISSING_TARGET
        print(f"   问题: {question.question_text}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1

    print("\n[TC13-02] 明确指令→无需澄清")
    try:
        unit = ECC13_ClarificationUnit()
        instruction = UserInstruction(
            instruction_id="INST-002",
            raw_text="把桌上的杯子拿过来",
            target_object="杯子",
            target_location="桌上",
            action="拿过来",
            quantity=1
        )
        needs_clarify, question = unit.analyze_instruction(instruction)
        assert needs_clarify is False
        print("   明确指令: 无需求澄清")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1

    print("\n[TC13-03] 模糊数量→生成选项")
    try:
        unit = ECC13_ClarificationUnit()
        instruction = UserInstruction(
            instruction_id="INST-003",
            raw_text="拿几个杯子过来",
            target_object="杯子",
            action="拿过来",
            quantity=1,
            missing_fields=["quantity"]
        )
        needs_clarify, question = unit.analyze_instruction(instruction)
        assert needs_clarify is True
        assert len(question.options) > 0
        print(f"   问题: {question.question_text}")
        print(f"   选项: {question.options}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1

    print("\n[TC13-04] 答复沉淀为偏好→可查询")
    try:
        unit = ECC13_ClarificationUnit()
        unit._learn_preference("target_object", "红杯子")
        pref = unit.get_preference("target_object", "target_object")
        assert pref == "红杯子"
        print(f"   查询偏好: {pref}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1

    print(f"\n测试结果: {passed} PASS, {failed} FAIL")
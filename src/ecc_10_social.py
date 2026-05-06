#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
模块编号: ECC-10
模块名称: 社会心智模块
核心定位: 人机交互专属心智，承载情绪识别、社交规则、人际理解、交互姿态适配，支撑自然协同交互
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
import time
import uuid


# ==================== 枚举定义 ====================

class EmotionType(Enum):
    HAPPY = "高兴"
    SAD = "悲伤"
    ANGRY = "愤怒"
    FEARFUL = "恐惧"
    SURPRISED = "惊讶"
    DISGUSTED = "厌恶"
    NEUTRAL = "平静"


class InteractionMode(Enum):
    SOOTHING = "安抚模式"
    CHEERFUL = "愉悦模式"
    RESPECTFUL = "尊重模式"
    NEUTRAL = "中性模式"
    CONSERVATIVE = "保守模式"


class SocialScene(Enum):
    FIRST_MEETING = "初次见面"
    DAILY_COMPANION = "日常陪伴"
    SERVICE = "服务场景"
    EMERGENCY = "紧急情况"
    SOLITUDE = "独处时光"


# ==================== 数据结构 ====================

@dataclass
class EmotionRecognition:
    """多模态情绪识别结果"""
    facial_emotion: EmotionType = EmotionType.NEUTRAL
    facial_confidence: float = 0.5
    voice_emotion: EmotionType = EmotionType.NEUTRAL
    voice_confidence: float = 0.5
    posture_emotion: EmotionType = EmotionType.NEUTRAL
    posture_confidence: float = 0.5
    fused_emotion: EmotionType = EmotionType.NEUTRAL
    fused_confidence: float = 0.5
    emotion_disguise_detected: bool = False


@dataclass
class SocialContext:
    """社交上下文"""
    scene: SocialScene = SocialScene.DAILY_COMPANION
    interaction_distance_m: float = 1.0
    culture_profile: str = "东亚"
    attendees_count: int = 1
    relationship_level: str = "acquaintance"


@dataclass
class DepthInference:
    """人类意图深度推断"""
    surface_intent: str = ""
    deep_intent: str = ""
    potential_needs: List[str] = field(default_factory=list)
    confidence: float = 0.5


@dataclass
class EmpathyResponse:
    """同理心回应"""
    target_emotion: EmotionType
    belief_attribution: str = ""
    recommended_mode: InteractionMode = InteractionMode.NEUTRAL
    suggested_phrase: str = ""
    suggested_posture: str = ""
    response_timing_ms: float = 800.0


@dataclass
class SocialPoseCommand:
    """社交姿态控制指令（下发给MCC小脑）"""
    command_id: str
    target_posture: str
    micro_expression_params: Dict[str, float] = field(default_factory=dict)
    movement_rhythm: str = "gentle"
    spatial_target: Tuple[float, float, float] = (0.0, 0.0, 0.0)


# ==================== 主类定义 ====================

class ECC10_SocialMind:
    """
    ECC-10 社会心智模块
    
    负责:
    1. 多维度情绪识别分类
    2. 语音情绪特征提取
    3. 多模态情绪融合校验
    4. 人际安全距离测算
    5. 场景社交规则匹配
    6. 人类意图深度推断
    7. 同理心与信念归因
    8. 社交姿态动作映射
    9. 交互节奏会话管控
    10. 社交礼仪异常纠偏
    11. 交互行为日志归档
    """
    
    # 社交距离参考值（米）
    DEFAULT_SAFE_DISTANCE = 1.2
    CULTURE_DISTANCE_OFFSET = {"东亚": 0.2, "欧美": -0.1, "中东": -0.05, "东南亚": 0.1}
    
    # 沉默容忍阈值（秒）
    SILENCE_TOLERANCE = 30.0
    
    # 强烈情绪阈值
    INTENSE_EMOTION_THRESHOLD = 0.8
    
    def __init__(self):
        self.module_id = "ECC-10"
        self._interaction_history: List[Dict[str, Any]] = []
        self._total_interactions = 0
        print(f"[{self.module_id}] 社会心智模块初始化完成")
    
    # ==================== 情绪识别 ====================
    
    def recognize_emotion(self, facial_emotion: str = "平静", facial_conf: float = 0.5,
                          voice_emotion: str = "平静", voice_conf: float = 0.5,
                          posture_emotion: str = "平静", posture_conf: float = 0.5) -> EmotionRecognition:
        """子单元1+3: 多维度情绪识别 + 多模态融合校验"""
        result = EmotionRecognition()
        
        try:
            result.facial_emotion = EmotionType(facial_emotion)
            result.voice_emotion = EmotionType(voice_emotion)
            result.posture_emotion = EmotionType(posture_emotion)
        except ValueError:
            pass
        
        result.facial_confidence = max(0.0, min(1.0, facial_conf))
        result.voice_confidence = max(0.0, min(1.0, voice_conf))
        result.posture_confidence = max(0.0, min(1.0, posture_conf))
        
        emotions = [result.facial_emotion, result.voice_emotion, result.posture_emotion]
        confidences = [result.facial_confidence, result.voice_confidence, result.posture_confidence]
        
        # 融合策略
        unique_emotions = set(emotions)
        if len(unique_emotions) == 1:
            result.fused_emotion = emotions[0]
            result.fused_confidence = min(1.0, sum(confidences) / 3 + 0.2)
            result.emotion_disguise_detected = False
        elif len(unique_emotions) == 2:
            majority = max(set(emotions), key=lambda e: emotions.count(e))
            result.fused_emotion = majority
            result.fused_confidence = sum(confidences) / 3
            result.emotion_disguise_detected = False
        else:
            result.fused_emotion = result.voice_emotion
            result.fused_confidence = result.voice_confidence * 0.7
            result.emotion_disguise_detected = True
        
        print(f"[{self.module_id}] 情绪识别: {result.fused_emotion.value} "
              f"(置信度={result.fused_confidence:.2f}, 掩饰={result.emotion_disguise_detected})")
        
        return result
    
    # ==================== 语音情绪特征提取 ====================
    
    def extract_voice_features(self, pitch_mean: float, pitch_variance: float,
                               speech_rate: float, volume: float,
                               pause_frequency: float) -> Dict[str, Any]:
        """子单元2: 语音情绪特征提取"""
        features = {"pitch_mean": pitch_mean, "pitch_variance": pitch_variance,
                    "speech_rate": speech_rate, "volume": volume, "pause_frequency": pause_frequency}
        
        if pitch_mean > 1.3 and speech_rate > 1.2 and volume > 1.1:
            features["emotion_hint"] = "高兴/激动"
        elif pitch_mean < 0.8 and speech_rate < 0.7 and volume < 0.8:
            features["emotion_hint"] = "悲伤/低落"
        elif pitch_variance > 1.5 and volume > 1.2:
            features["emotion_hint"] = "愤怒"
        elif pause_frequency > 1.5 and speech_rate < 0.9:
            features["emotion_hint"] = "犹豫/紧张"
        else:
            features["emotion_hint"] = "平静"
        
        return features
    
    # ==================== 安全距离测算 ====================
    
    def calculate_safe_distance(self, relationship: str, culture: str) -> float:
        """子单元4: 人际安全距离测算"""
        base_distance = self.DEFAULT_SAFE_DISTANCE
        
        if relationship == "亲密":
            base_distance = 0.3
        elif relationship == "熟人":
            base_distance = 0.6
        elif relationship == "访客":
            base_distance = 0.9
        elif relationship == "陌生人":
            base_distance = 1.2
        
        offset = self.CULTURE_DISTANCE_OFFSET.get(culture, 0.0)
        safe_distance = base_distance + offset
        
        return max(0.2, safe_distance)
    
    # ==================== 深度意图推断 ====================
    
    def infer_deep_intent(self, surface_utterance: str, emotion: EmotionRecognition,
                          context: SocialContext) -> DepthInference:
        """子单元6: 人类意图深度推断"""
        inference = DepthInference(surface_intent=surface_utterance)
        
        if "累了" in surface_utterance or "休息" in surface_utterance:
            inference.deep_intent = "用户希望获得安静的个人空间"
            inference.potential_needs.extend(["减少打扰", "调暗光线"])
        elif any(kw in surface_utterance for kw in ["帮我", "可以", "能不能"]):
            inference.deep_intent = "用户需要协助完成任务"
            inference.potential_needs.append("任务支持")
        
        if emotion.fused_emotion == EmotionType.SAD:
            inference.potential_needs.append("情感安慰")
        
        inference.confidence = 0.6 if inference.deep_intent else 0.3
        return inference
    
    # ==================== 同理心回应 ====================
    
    def generate_empathy_response(self, emotion: EmotionRecognition) -> EmpathyResponse:
        """子单元7: 同理心与信念归因"""
        response = EmpathyResponse(target_emotion=emotion.fused_emotion)
        
        if emotion.fused_emotion == EmotionType.HAPPY:
            response.belief_attribution = "用户心情愉快，可能愿意互动"
            response.recommended_mode = InteractionMode.CHEERFUL
            response.suggested_phrase = "您看起来心情不错！"
            response.suggested_posture = "放松开放，微笑回应"
            response.response_timing_ms = 500.0
        elif emotion.fused_emotion == EmotionType.SAD:
            response.belief_attribution = "用户可能遇到了不开心的事，需要安慰"
            response.recommended_mode = InteractionMode.SOOTHING
            response.suggested_phrase = "我在这里陪您。"
            response.suggested_posture = "微倾靠近，柔和目光，安静陪伴"
            response.response_timing_ms = 1200.0
        elif emotion.fused_emotion == EmotionType.ANGRY:
            response.belief_attribution = "用户情绪激动，需要冷静空间"
            response.recommended_mode = InteractionMode.RESPECTFUL
            response.suggested_phrase = "我理解您的心情。"
            response.suggested_posture = "保持距离但不回避，平静等待"
            response.response_timing_ms = 1500.0
        elif emotion.fused_emotion == EmotionType.FEARFUL:
            response.belief_attribution = "用户感到不安，需要安全感"
            response.recommended_mode = InteractionMode.SOOTHING
            response.suggested_phrase = "别担心，我会确保安全。"
            response.suggested_posture = "降低身高姿态，缓慢动作，提供安全感"
            response.response_timing_ms = 400.0
        else:
            response.belief_attribution = "用户情绪平稳"
            response.recommended_mode = InteractionMode.NEUTRAL
            response.response_timing_ms = 800.0
        
        return response
    
    # ==================== 姿态映射 ====================
    
    def map_to_social_pose(self, empathy: EmpathyResponse) -> SocialPoseCommand:
        """子单元8: 社交姿态动作映射"""
        command = SocialPoseCommand(
            command_id=f"SP-{uuid.uuid4().hex[:6]}",
            target_posture=empathy.suggested_posture,
            movement_rhythm="gentle" if empathy.recommended_mode == InteractionMode.SOOTHING else "natural"
        )
        
        if empathy.recommended_mode == InteractionMode.SOOTHING:
            command.micro_expression_params = {"eye_softness": 0.8, "head_tilt": 0.3, "blink_rate": 0.6}
        elif empathy.recommended_mode == InteractionMode.CHEERFUL:
            command.micro_expression_params = {"eye_softness": 0.5, "mouth_curve": 0.6, "nod_frequency": 0.5}
        elif empathy.recommended_mode == InteractionMode.RESPECTFUL:
            command.micro_expression_params = {"eye_contact": 0.6, "head_straight": 0.8, "gesture_minimal": 0.9}
        else:
            command.micro_expression_params = {"eye_contact": 0.5, "blink_rate": 0.5, "gesture_minimal": 0.5}
        
        return command
    
    # ==================== 会话节奏管控 ====================
    
    def manage_interaction_rhythm(self, user_silence_duration: float,
                                  emotion: EmotionRecognition) -> Dict[str, Any]:
        """子单元9: 交互节奏会话管控"""
        rhythm = {"should_speak": False, "wait_more": True, "suggested_action": "安静陪伴"}
        
        if user_silence_duration < self.SILENCE_TOLERANCE:
            rhythm["wait_more"] = True
        elif emotion.fused_emotion in (EmotionType.SAD, EmotionType.FEARFUL):
            rhythm["suggested_action"] = "温柔询问是否需要帮助"
            rhythm["should_speak"] = True
        elif emotion.fused_emotion == EmotionType.ANGRY:
            rhythm["suggested_action"] = "继续保持安静，等待用户主动发起"
        else:
            rhythm["suggested_action"] = "可适时发起轻互动"
            rhythm["should_speak"] = True
        
        return rhythm
    
    # ==================== 交互日志 ====================
    
    def log_interaction(self, emotion: EmotionRecognition, empathy: EmpathyResponse,
                        context: SocialContext, user_feedback: str = "neutral") -> Dict[str, Any]:
        """子单元11: 交互行为日志归档（脱敏）"""
        log_entry = {
            "log_id": f"IL-{uuid.uuid4().hex[:6]}",
            "timestamp": time.time(),
            "emotion_fused": emotion.fused_emotion.value,
            "emotion_confidence": emotion.fused_confidence,
            "interaction_mode": empathy.recommended_mode.value,
            "scene": context.scene.value if isinstance(context.scene, SocialScene) else context.scene,
            "culture": context.culture_profile,
            "user_feedback": user_feedback,
        }
        
        self._interaction_history.append(log_entry)
        self._total_interactions += 1
        
        # 保留最近500条
        if len(self._interaction_history) > 500:
            self._interaction_history = self._interaction_history[-500:]
        
        return log_entry
    
    # ==================== 状态查询 ====================
    
    def get_statistics(self) -> Dict[str, Any]:
        return {
            "total_interactions": self._total_interactions,
            "history_size": len(self._interaction_history),
        }


# ==================== 单元测试 ====================

if __name__ == "__main__":
    print("=" * 60)
    print("ECC-10 社会心智模块 单元测试")
    print("=" * 60)
    
    passed, failed = 0, 0
    
    print("\n[TC10-01] 三维度一致情绪识别")
    try:
        social = ECC10_SocialMind()
        result = social.recognize_emotion(
            facial_emotion="高兴", facial_conf=0.9,
            voice_emotion="高兴", voice_conf=0.85,
            posture_emotion="高兴", posture_conf=0.8
        )
        assert result.fused_emotion == EmotionType.HAPPY, f"应为高兴, 实际={result.fused_emotion.value}"
        assert result.fused_confidence >= 0.9, f"置信度应提升, 实际={result.fused_confidence:.2f}"
        print(f"   融合情绪: {result.fused_emotion.value}, 置信度: {result.fused_confidence:.2f}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC10-02] 三维度矛盾检测情绪掩饰")
    try:
        social = ECC10_SocialMind()
        result = social.recognize_emotion(
            facial_emotion="平静", facial_conf=0.6,
            voice_emotion="愤怒", voice_conf=0.9,
            posture_emotion="恐惧", posture_conf=0.5
        )
        assert result.emotion_disguise_detected, "应检测到情绪掩饰"
        assert result.fused_emotion == EmotionType.ANGRY, "应优先采信语音=愤怒"
        print(f"   融合情绪: {result.fused_emotion.value}, 掩饰: {result.emotion_disguise_detected}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC10-03] 安全距离测算")
    try:
        social = ECC10_SocialMind()
        dist = social.calculate_safe_distance("陌生人", "东亚")
        assert dist >= 1.2, f"陌生人+东亚应≥1.2m, 实际={dist:.2f}m"
        dist_close = social.calculate_safe_distance("亲密", "欧美")
        assert dist_close < 0.5, f"亲密应<0.5m, 实际={dist_close:.2f}m"
        print(f"   陌生人(东亚): {dist:.2f}m, 亲密(欧美): {dist_close:.2f}m")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC10-04] 同理心回应生成")
    try:
        social = ECC10_SocialMind()
        sad_emotion = EmotionRecognition(fused_emotion=EmotionType.SAD, fused_confidence=0.9)
        response = social.generate_empathy_response(sad_emotion)
        assert response.recommended_mode == InteractionMode.SOOTHING, "悲伤应触发安抚模式"
        assert len(response.suggested_phrase) > 0, "应有建议语句"
        print(f"   回应模式: {response.recommended_mode.value}, 建议: {response.suggested_phrase}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC10-05] 社交姿态映射")
    try:
        social = ECC10_SocialMind()
        empathy = EmpathyResponse(
            target_emotion=EmotionType.SAD,
            recommended_mode=InteractionMode.SOOTHING,
            suggested_posture="微倾靠近，柔和目光"
        )
        command = social.map_to_social_pose(empathy)
        assert "柔和" in command.target_posture, "应包含柔和姿态"
        assert command.movement_rhythm == "gentle", "安抚模式动作应轻柔"
        print(f"   姿态: {command.target_posture}, 节奏: {command.movement_rhythm}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC10-06] 会话节奏管控")
    try:
        social = ECC10_SocialMind()
        sad = EmotionRecognition(fused_emotion=EmotionType.SAD)
        rhythm = social.manage_interaction_rhythm(35.0, sad)
        assert rhythm["should_speak"], "超过沉默阈值应主动发起"
        assert "温柔询问" in rhythm["suggested_action"], "应温柔询问"
        print(f"   动作: {rhythm['suggested_action']}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC10-07] 交互日志脱敏归档")
    try:
        social = ECC10_SocialMind()
        log = social.log_interaction(
            emotion=EmotionRecognition(fused_emotion=EmotionType.HAPPY),
            empathy=EmpathyResponse(target_emotion=EmotionType.HAPPY, recommended_mode=InteractionMode.CHEERFUL),
            context=SocialContext(scene=SocialScene.DAILY_COMPANION),
            user_feedback="positive"
        )
        assert "log_id" in log, "日志应有ID"
        assert "emotion" in log, "应记录情绪"
        assert "user_feedback" in log, "应记录用户反馈"
        print(f"   日志ID: {log['log_id']}, 反馈: {log['user_feedback']}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print("\n[TC10-08] 语音情绪特征提取")
    try:
        social = ECC10_SocialMind()
        features = social.extract_voice_features(
            pitch_mean=1.4, pitch_variance=0.8,
            speech_rate=1.3, volume=1.2, pause_frequency=0.3
        )
        assert "emotion_hint" in features, "应有情绪提示"
        assert features["emotion_hint"] == "高兴/激动", f"应为高兴/激动, 实际={features['emotion_hint']}"
        print(f"   情绪提示: {features['emotion_hint']}")
        print("   ✅ PASS")
        passed += 1
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
        failed += 1
    
    print(f"\n测试结果: {passed} PASS, {failed} FAIL")
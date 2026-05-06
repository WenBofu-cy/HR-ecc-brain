#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ECC 内部协同总线模拟桩

为 ECC 12个模块提供松耦合的内部通信层。
与 MemoryBus 和 CerebellumBus 不同，此总线仅用于 ECC 模块间横向协同。
"""

from typing import Dict, List, Any, Callable, Optional
from dataclasses import dataclass, field
from collections import defaultdict
import time
import uuid


@dataclass
class ECCBusMessage:
    """ECC内部总线消息"""
    msg_id: str
    source_module: str
    target_module: str
    msg_type: str
    payload: Dict[str, Any] = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)


class ECCBus:
    """
    ECC 内部协同总线模拟桩
    
    支持:
    - 点对点消息投递
    - 广播消息
    - 发布/订阅模式
    """
    
    def __init__(self):
        self._inboxes: Dict[str, List[ECCBusMessage]] = defaultdict(list)
        self._subscribers: Dict[str, List[Callable]] = defaultdict(list)
        self._message_log: List[ECCBusMessage] = []
        self._max_log_size = 500
        self._total_sent = 0
    
    def subscribe(self, module_id: str, callback: Callable) -> None:
        """订阅消息"""
        self._subscribers[module_id].append(callback)
    
    def send(self, source: str, target: str, msg_type: str, 
             payload: Dict[str, Any] = None) -> str:
        """发送点对点消息"""
        msg = ECCBusMessage(
            msg_id=str(uuid.uuid4())[:8],
            source_module=source,
            target_module=target,
            msg_type=msg_type,
            payload=payload or {}
        )
        self._inboxes[target].append(msg)
        self._total_sent += 1
        self._log_message(msg)
        return msg.msg_id
    
    def broadcast(self, source: str, msg_type: str,
                  payload: Dict[str, Any] = None) -> int:
        """广播到所有已订阅模块"""
        count = 0
        for target in self._subscribers.keys():
            if target != source:
                self.send(source, target, msg_type, payload)
                count += 1
        return count
    
    def poll(self, module_id: str, max_messages: int = 10) -> List[ECCBusMessage]:
        """轮询收件箱"""
        inbox = self._inboxes[module_id]
        messages = inbox[:max_messages]
        self._inboxes[module_id] = inbox[max_messages:]
        return messages
    
    def _log_message(self, msg: ECCBusMessage) -> None:
        self._message_log.append(msg)
        if len(self._message_log) > self._max_log_size:
            self._message_log = self._message_log[-self._max_log_size:]
    
    def get_stats(self) -> Dict[str, Any]:
        return {"total_sent": self._total_sent, "subscribers": len(self._subscribers)}


if __name__ == "__main__":
    print("=" * 50)
    print("ECCBus 单元测试")
    
    bus = ECCBus()
    
    # 测试点对点
    bus.subscribe("ECC-02", lambda m: None)
    bus.subscribe("ECC-03", lambda m: None)
    
    msg_id = bus.send("ECC-02", "ECC-03", "test", {"data": "hello"})
    inbox = bus.poll("ECC-03")
    assert len(inbox) == 1
    assert inbox[0].payload["data"] == "hello"
    print("✅ 点对点消息测试通过")
    
    # 测试广播
    count = bus.broadcast("ECC-02", "broadcast", {"alert": "test"})
    assert count == 1  # ECC-03 收到
    print("✅ 广播消息测试通过")
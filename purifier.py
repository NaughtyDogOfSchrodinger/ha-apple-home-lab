"""用离线样本演示风档回读。只适用于这个例子，不连接设备。"""

from dataclasses import dataclass
from typing import Optional


MANUAL, AUTO = 0x20, 0x10
TARGETS = {"低": (MANUAL, 1), "中": (MANUAL, 2), "高": (MANUAL, 3), "自动": (AUTO, 127)}


@dataclass(frozen=True)
class Reply:
    source: str
    sequence: int
    mode: int
    speed: int
    available: bool
    powered: bool


def verify(choice: str, before: int, reply: Optional[Reply]) -> str:
    """before 是本次独立查询前的本地回读计数。超时传 None。"""
    if choice not in TARGETS:
        raise ValueError("未知风档")
    if reply is None or reply.source != "query":
        return "未确认"
    if type(reply.sequence) is not int or reply.sequence <= before:
        return "未确认"
    if reply.available is not True or reply.powered is not True:
        return "未确认"
    if type(reply.mode) is not int or type(reply.speed) is not int:
        return "未确认"
    return "吻合" if (reply.mode, reply.speed) == TARGETS[choice] else "不符"


def demo() -> None:
    # 发出的数和回读值是两份独立记录。序号仅用于演示，不能关联并发请求。
    records = [
        ("低", 39, MANUAL, 1), ("中", 59, MANUAL, 1), ("高", 80, MANUAL, 1),
        ("低", 1, MANUAL, 1), ("中", 2, MANUAL, 2), ("高", 3, MANUAL, 3),
        ("自动", 127, AUTO, 127),
    ]
    print("目标 | 发送码 | 查询回报 | 判定")
    for before, (choice, sent, mode, speed) in enumerate(records):
        reply = Reply("query", before + 1, mode, speed, True, True)
        print(f"{choice} | {sent} | {speed} | {verify(choice, before, reply)}")
    print("旧方案三档都回 1，低档碰巧吻合。仅测低档会漏掉问题。")


if __name__ == "__main__":
    demo()

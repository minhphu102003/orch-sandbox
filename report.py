"""Tổng hợp báo cáo sự kiện theo hạn mức token bucket (spec 006-report).

Đồng hồ của ``ratelimit.TokenBucket`` được dẫn động bởi trường ``ts`` của
event, nên kết quả hoàn toàn tất định và không cần ``sleep``.
"""

from __future__ import annotations

import json
from typing import Any

from ratelimit import TokenBucket

REQUIRED_KEYS = ("ts", "cost", "name")


class _EventClock:
    """Đồng hồ giả trả về ``ts`` của event đang được xử lý."""

    def __init__(self, now: float = 0.0) -> None:
        self.now = now

    def __call__(self) -> float:
        return self.now


def _label(index: int, event: Any) -> str:
    """Mô tả event trong thông báo lỗi: theo name nếu có, ngược lại theo index."""
    if isinstance(event, dict) and isinstance(event.get("name"), str):
        return f"event '{event['name']}'"
    return f"event tại index {index}"


def _validate_event(index: int, event: Any) -> None:
    """Kiểm tra một event: đủ key bắt buộc, ``ts`` là số, ``cost`` là số > 0."""
    if not isinstance(event, dict):
        raise ValueError(f"{_label(index, event)} phải là dict")
    for key in REQUIRED_KEYS:
        if key not in event:
            raise ValueError(f"{_label(index, event)} thiếu key '{key}'")
    if isinstance(event["ts"], bool) or not isinstance(event["ts"], (int, float)):
        raise ValueError(f"{_label(index, event)} có 'ts' phải là số")
    cost = event["cost"]
    if isinstance(cost, bool) or not isinstance(cost, (int, float)):
        raise ValueError(f"{_label(index, event)} có 'cost' phải là số")
    if cost <= 0:
        raise ValueError(f"{_label(index, event)} có cost phải > 0, nhận được {cost!r}")


def build_report(config: dict, events: list[dict]) -> dict:
    """Chạy danh sách event qua token bucket và trả về báo cáo tất định.

    Args:
        config: ``{"rate": {"capacity": ..., "refill_per_second": ...}}``.
        events: mỗi event ``{"ts": float, "cost": int, "name": str}``; được
            sắp theo ``ts`` tăng dần, hoà thì theo thứ tự xuất hiện.

    Returns:
        ``{"allowed": [...], "blocked": [...], "total_cost": int}`` với tên
        event theo đúng thứ tự đã xử lý.

    Raises:
        ValueError: event thiếu key bắt buộc hoặc ``cost <= 0``; message chứa
            ``name`` của event (hoặc index nếu không suy ra được name).
    """
    for index, event in enumerate(events):
        _validate_event(index, event)

    ordered = sorted(enumerate(events), key=lambda pair: float(pair[1]["ts"]))
    rate = config["rate"]

    clock = _EventClock(float(ordered[0][1]["ts"]) if ordered else 0.0)
    bucket = TokenBucket(
        rate["capacity"], rate["refill_per_second"], clock=clock
    )

    allowed: list[Any] = []
    blocked: list[Any] = []
    total_cost: int = 0
    for _, event in ordered:
        clock.now = float(event["ts"])
        cost = event["cost"]
        if bucket.try_consume(cost):
            allowed.append(event["name"])
            total_cost += cost
        else:
            blocked.append(event["name"])
    return {"allowed": allowed, "blocked": blocked, "total_cost": total_cost}


def write_report(path: str, report: dict) -> None:
    """Ghi báo cáo ra file JSON UTF-8, key sắp xếp, kết thúc bằng newline."""
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(report, handle, ensure_ascii=False, sort_keys=True)
        handle.write("\n")

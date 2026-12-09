---
title: Báo cáo sự kiện theo hạn mức
depends_on: [005-token-bucket, 007-config-loader]
touches:
  - report.py
  - tests/test_report.py
---

## Mục tiêu

Tạo `report.py` tổng hợp danh sách sự kiện theo giới hạn token bucket, dùng
`ratelimit.TokenBucket`. Kết quả phải tất định.

## Yêu cầu

```python
def build_report(config: dict, events: list[dict]) -> dict: ...
```

- `config` có dạng `{"rate": {"capacity": 5, "refill_per_second": 0.0}}`; dùng
  `config["rate"]["capacity"]` và `config["rate"]["refill_per_second"]`.
- Mỗi event: `{"ts": float, "cost": int, "name": str}`; sắp theo `ts` tăng dần,
  hoà thì theo thứ tự xuất hiện.
- Mỗi event thử tiêu `cost` token; ghi nhận allowed/blocked.
- Trả về:
  - `"allowed"`: list tên event được duyệt, đúng thứ tự đã xử lý.
  - `"blocked"`: list tên event bị chặn.
  - `"total_cost"`: tổng cost của event được duyệt.
- Event thiếu key hoặc `cost <= 0` → `ValueError` có message chứa `name` (hoặc index).
- `write_report(path, report)` ghi JSON UTF-8, sort key, kết thúc bằng newline.

## Tiêu chí chấp nhận

- Test với clock giả qua `TokenBucket` (không `sleep`): refill giữa các event,
  chặn khi cạn, thứ tự khi `ts` bằng nhau, event lỗi, và nội dung file ghi ra.

---
title: Kịch bản tích hợp cuối
depends_on: [004-cli, 006-report]
touches:
  - integration.py
  - tests/test_integration.py
---

## Mục tiêu

Tạo `integration.py` nối `report`, `cli` và `calc` thành một kịch bản chạy được
bằng một hàm thuần.

## Yêu cầu

```python
def format_report(report: dict) -> str: ...
def run_scenario(config: dict, events: list[dict]) -> str: ...
```

- `format_report` trả về đúng ba dòng, mỗi dòng kết thúc bằng `\n`:
  - `allowed=<n>`
  - `blocked=<n>`
  - `total_cost=<n>`
- `run_scenario` gọi `report.build_report`, rồi trả về `format_report` + một dòng
  `slug=<slug>` với slug lấy từ `strings.slugify` của tên event allowed đầu tiên
  (không có event allowed → `slug=`).
- Không in ra stdout; không đọc file; không gọi mạng.

## Tiêu chí chấp nhận

- Test: không event, toàn bộ allowed, có blocked, thứ tự ổn định, và trường hợp
  `config` thiếu `rate` do `report` ném lỗi.

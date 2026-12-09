---
title: Căn bậc hai trong calc
touches:
  - calc.py
  - tests/test_calc.py
---

## Mục tiêu

Thêm `sqrt(a)` vào `calc.py` dùng `math.sqrt`.

## Yêu cầu

- `sqrt(9) == 3.0`, `sqrt(2) == math.sqrt(2)`.
- `a < 0` → `ValueError` với message chính xác `negative input`.
- Không đổi hành vi `add`, `sub`, `mul`, `divide`.

## Tiêu chí chấp nhận

- Có test cho số chính phương, số thực, số 0 và số âm.

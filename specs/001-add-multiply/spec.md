---
title: Thêm hàm nhân vào calc
touches:
  - calc.py
  - tests/test_calc.py
---

## Mục tiêu

Thêm `mul(a, b)` vào `calc.py` trả về tích của hai số nguyên.

## Tiêu chí chấp nhận

- `mul(2, 3) == 6`
- `mul(0, 5) == 0`
- Có ít nhất một test mới cho `mul` trong `tests/test_calc.py`
- `python -m pytest -q` vẫn xanh

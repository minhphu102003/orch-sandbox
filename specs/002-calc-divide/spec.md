---
title: Chia an toàn trong calc
depends_on: [001-add-multiply]
touches:
  - calc.py
  - tests/test_calc.py
---

## Mục tiêu

Thêm `divide(a, b)` trả về thương dạng `float`.

## Yêu cầu

- `divide(6, 3) == 2.0` và `divide(1, 2) == 0.5`.
- Chia cho 0 ném `ValueError` với message chính xác `division by zero`.
- Giữ nguyên `add`, `sub`, `mul` và các test hiện có.

## Tiêu chí chấp nhận

- Có test mới cho kết quả thường, số âm và chia cho 0.
- `divide(7, 2) == 3.5`.

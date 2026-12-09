---
title: Tiện ích chuỗi slugify và summarize
touches:
  - strings.py
  - tests/test_strings.py
---

## Mục tiêu

Tạo `strings.py` với hai hàm thuần, không dependency ngoài stdlib.

## Yêu cầu

### `slugify(text: str) -> str`

- Chữ thường, bỏ dấu tiếng Việt: `"ĐÂY là Ví Dụ!"` → `"day-la-vi-du"`.
- Chỉ giữ `[a-z0-9-]`; mọi ký tự khác thành dấu `-`.
- Gộp nhiều dấu `-` liền nhau, bỏ `-` ở đầu/cuối.
- Chuỗi rỗng hoặc toàn ký tự đặc biệt → `""`.

### `summarize(text: str, max_words: int) -> str`

- Trả về tối đa `max_words` từ đầu tiên, nối bằng một dấu cách, đã `strip`.
- `max_words <= 0` → `ValueError("max_words must be positive")`.
- `max_words` lớn hơn số từ → trả về toàn bộ text đã chuẩn hoá khoảng trắng.

## Tiêu chí chấp nhận

- `tests/test_strings.py` phủ: dấu tiếng Việt, ký tự đặc biệt, khoảng trắng thừa,
  chuỗi rỗng, `max_words` biên và trường hợp lỗi.

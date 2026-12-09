---
title: Đọc cấu hình JSON với override từ môi trường
touches:
  - config.py
  - tests/test_config.py
---

## Mục tiêu

Tạo `config.py` đọc cấu hình JSON, cho phép override bằng biến môi trường và
báo lỗi rõ ràng.

## Yêu cầu

- `class ConfigError(ValueError)`.
- `load_config(path: str, env: Mapping[str, str] | None = None) -> dict`:
  - Đọc JSON; file không tồn tại / JSON hỏng → `ConfigError` có message chứa đường dẫn file.
  - Root phải là object; thiếu key bắt buộc `"rate"` → `ConfigError` chứa `rate`.
  - Override: biến có tiền tố `APP__`, phần còn lại là đường dẫn lồng nhau ngăn bởi `__`
    (`APP__RATE__CAPACITY=10` → `{"rate": {"capacity": 10}}`).
  - Giá trị override được parse: `true/false` → bool, số nguyên → int, còn lại là str.
  - Override không tạo key mới ngoài nhánh đã có? **Có** được tạo, nhưng vẫn phải
    validate `rate` sau khi merge.
- Không mutate `env` truyền vào; không đọc `os.environ` khi `env` được truyền.

## Tiêu chí chấp nhận

- Test: JSON hợp lệ, file thiếu, JSON hỏng, thiếu `rate`, override lồng nhau,
  parse kiểu, env rỗng, và trường hợp `rate` bị override thành không phải object.

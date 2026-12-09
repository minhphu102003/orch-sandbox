---
title: CLI tính toán và slugify
depends_on: [002-calc-divide, 003-string-utils]
touches:
  - cli.py
  - tests/test_cli.py
---

## Mục tiêu

Tạo `cli.py` bọc `calc` và `strings` bằng `argparse`, không in trực tiếp ra
`sys.stdout` ngoài kết quả.

## Yêu cầu

- `main(argv: list[str] | None = None) -> int`, không gọi `sys.exit`.
- Subcommand:
  - `add|sub|mul|div A B` — in kết quả; `div` in dạng `float`.
  - `slugify TEXT` — in slug.
  - `summarize TEXT --max-words N` — in bản rút gọn.
- Đầu vào không phải số → in lỗi ra `stderr`, trả `2`, không traceback.
- `div` với `B == 0` → message `division by zero` ra `stderr`, trả `2`.
- Không tham số → in usage ra `stderr`, trả `2`.

## Tiêu chí chấp nhận

- Test gọi trực tiếp `main([...])` với `capsys`, không spawn process.
- Phủ: mỗi subcommand, đầu vào sai, chia 0, không tham số.

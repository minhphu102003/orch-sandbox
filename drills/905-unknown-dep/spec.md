---
title: Drill — phụ thuộc không tồn tại
depends_on: [999-ghost]
touches:
  - ghost.py
---

## Mục tiêu

Drill cho `/orch-plan`: `depends_on` trỏ tới spec không có phải báo lỗi rõ.

## Tiêu chí chấp nhận

- `/orch-plan` báo không resolve được `999-ghost`.

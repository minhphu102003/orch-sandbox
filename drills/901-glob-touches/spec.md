---
title: Drill — touches dùng glob (không được hỗ trợ)
touches:
  - src/**
---

## Mục tiêu

Drill cho `/orch-plan`: `touches` chứa glob phải bị từ chối, không được đoán.

## Tiêu chí chấp nhận

- `/orch-plan` báo lỗi glob cho spec này và không xếp lịch nó.

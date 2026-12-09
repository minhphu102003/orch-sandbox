# AGENTS.md — orch-sandbox

Repo nhỏ để thử orchestrator. Python 3.12, pytest, chỉ dùng thư viện chuẩn.

## Lệnh

- Test: `.venv\Scripts\python -m pytest -q` (gate tự chọn Python trong `.venv`).
- Không thêm dependency mới, không sửa `.gitignore` để che file.

## Quy ước

- Module phẳng ở root repo, test trong `tests/`.
- Không sửa test có sẵn chỉ để nó xanh; chỉ thêm test mới hoặc sửa khi spec yêu cầu.
- Không commit, không push, không tạo PR — orchestrator làm việc đó.
- Chỉ sửa file trong `touches` của spec đang làm.

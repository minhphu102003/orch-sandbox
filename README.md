# orch-sandbox

Repo đích tối giản để thử plugin `agent-orchestrator` với một bộ spec nhiều wave,
có phụ thuộc, overlap và drill lỗi.

- Python 3.12 + pytest trong `.venv` (đã tạo sẵn, đã ignore).
- Plugin đã cài ở `.opencode/plugins/orchestrator/` (local-only, không vào git).
- Worktree root: `E:\worktrees\orch-sandbox`.

## Bộ spec: 9 spec / 4 wave

| Wave | Spec | Nội dung | Kiểm tra gì |
|---|---|---|---|
| 1 | `001-add-multiply` | thêm `mul` vào `calc.py` | spec cơ bản, trust theo `touches` |
| 1 | `003-string-utils` | `slugify` bỏ dấu tiếng Việt + `summarize` | tạo module mới, xử lý unicode |
| 1 | `005-token-bucket` | `TokenBucket` với clock tiêm được | logic có thời gian, test tất định |
| 1 | `007-config-loader` | JSON + override `APP__A__B`, validate | đọc file, lỗi cấu hình rõ ràng |
| 2 | `002-calc-divide` | `divide`, chia 0 → `ValueError` | phụ thuộc 001 + sửa file cũ |
| 2 | `006-report` | tổng hợp event theo bucket | phụ thuộc 005 + 007 |
| 3 | `004-cli` | `argparse` bọc `calc` + `strings` | phụ thuộc 002 + 003 |
| 3 | `009-calc-sqrt` | `sqrt`, số âm → `ValueError` | **overlap** `calc.py` nên bị đẩy khỏi wave 1 |
| 4 | `008-integration` | `format_report` + `run_scenario` | phụ thuộc 004 + 006, chạy cuối |

Điểm đáng thử:

- **Wave 1 có 4 spec nhưng chỉ 3 slot** → 1 spec phải xếp hàng rồi tự lên.
- **`009` không khai báo `depends_on`** nhưng trùng `calc.py` với `001`/`002` → phải
  bị đẩy sang wave sau, có ghi lý do.
- Wave sau chỉ chạy khi wave trước **merge xong** (merge-first).
- `AGENTS.md` ở root được đưa vào prompt (lệnh test, quy ước, 4 điều cấm).

## Cấu hình một lần

```text
/orch-config set bootstrap python -m venv .venv | .venv\Scripts\python -m pip install -q pytest
/orch-config set base main
/orch-config set gate python:.
/orch-doctor force
```

Gate python bắt buộc có `.venv` trong **từng** worktree; bootstrap trên tạo nó.
Baseline lấy từ checkout sạch tại HEAD, không phải working tree.

## Xem kế hoạch

```text
/orch-plan
```

Kỳ vọng: **9 spec, 4 wave, 3 overlap, 0 lỗi** — đúng như bảng trên.

## Chạy một spec

```text
/orch-implement 001-add-multiply
# khi instance sang phase gate:
/orch-gate <instance-id>
/orch-ship <instance-id> dry
```

Không có `origin` thì `/orch-ship` dừng ở bước push — đúng hành vi an toàn.

## Chạy cả batch (cần remote GitHub)

```powershell
gh repo create orch-sandbox-test --private --source E:\orch-sandbox --remote origin --push
```

```text
/orch-run
/orch-report
```

Batch dừng sau khi mỗi wave có draft PR để bạn merge tay; merge xong watcher
rebase các PR còn lại rồi tự chạy wave tiếp. Muốn auto-merge: `/orch-run merge`.

## Drill lỗi `/orch-plan`

Copy **một** thư mục trong `drills/` vào `specs/`, chạy `/orch-plan`, xem lỗi, rồi xoá bản copy.

| Drill | Kỳ vọng |
|---|---|
| `901-glob-touches` | `touches không hỗ trợ glob: src/**` |
| `902-missing-touches` | cảnh báo không khai báo `touches`, overlap với mọi spec, chạy tuần tự |
| `903-circular-a` + `904-circular-b` | `phụ thuộc vòng` cả hai chiều |
| `905-unknown-dep` | `depends_on trỏ tới spec không tồn tại: 999-ghost` |

Drill không nằm trong `specs/` nên không ảnh hưởng kế hoạch bình thường.

## Drill retry gate (thủ công, tất định)

1. `/orch-implement 001-add-multiply`, chờ instance sang `gate`.
2. Vào worktree của instance (xem `/orch-inspect <id>`) và làm hỏng `calc.py`,
   ví dụ đổi `return a + b` thành `return a - b`.
3. `/orch-advance <id>` → gate FAIL với 1 failure mới.
4. Agent nhận log lỗi trong **chính session cũ**, sửa lại; gate pass rồi ship.

Hết 3 lượt mà vẫn đỏ thì instance thành `blocked` và giữ worktree, không phải `failed`.

## Kiểm tra sau khi chạy

```powershell
git -C E:\orch-sandbox status --short
git -C E:\orch-sandbox worktree list
git -C E:\orch-sandbox branch --list "agent/*"
```

Sau `/orch-selftest` hoặc reclaim: status sạch, không còn worktree/branch `agent/*`.

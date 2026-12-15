# Chốt món lẩu nhóm – A\* và ABC cho bài toán cái túi

Đồ án cuối kỳ môn Trí tuệ nhân tạo, Nhóm 1. App giúp một bàn ăn lẩu quyết định mỗi món gọi bao nhiêu phần (0; 0,5; 1; 1,5…), để tổng điểm thích của cả bàn cao nhất mà vẫn vừa ngân sách và sức ăn.

- **Bài toán:** Bounded Knapsack hai ràng buộc (tiền, sức ăn), lợi ích giảm dần.
- **Thuật toán** (cài đặt lại từ đầu, package `hotpot/`):
  - A\* (tối ưu, heuristic admissible từ bài Fractional nới lỏng).
  - Artificial Bee Colony số nguyên (nhanh).
  - Chế độ kết hợp ABC → A\* có chứng nhận chất lượng (thiết kế của nhóm).
- **Demo:** Streamlit (`app.py`).
- **Thực nghiệm:** `experiments/`, theo khung benchmarking của Bartz-Beielstein và cộng sự (2020), kiểm định phi tham số theo Derrac và cộng sự (2011).

## Chạy

```bash
python -m venv .venv
.venv\Scripts\activate            # macOS, Linux: source .venv/bin/activate
pip install -r requirements.txt ruff
pytest -q
streamlit run app.py
```

## Thành viên

| Thành viên | GitHub | Phần phụ trách |
| --- | --- | --- |
| Trần Đức Phát (nhóm trưởng) | `tahpnart8` | Thực nghiệm và nền móng |
| Nguyễn Lê Hải Long | `Contest451` | A\* và chế độ giải |
| Nguyễn Thùy Ngân | `loopy-tnw` | Mô hình và dữ liệu |
| Trần Anh Tú | `tranannhtu21012006` | App Streamlit |
| Nguyễn Hoàng Phúc | `PmSubin` | ABC và tham lam |

Phân công chi tiết theo file: [`workflow/plan/so-huu.md`](workflow/plan/so-huu.md) (bản đề xuất, nhóm trưởng chốt).

## Làm việc nhóm

1. Clone xong, chạy một lần `workflow\scripts\setup-dev.ps1` (Windows) hoặc `sh workflow/scripts/setup-dev.sh`: bật hook kiểm commit.
2. Mỗi việc là một **issue**. Nhận issue, tạo nhánh `type/<số issue>-<mô-tả>`, mở **Pull Request** viết bằng tiếng Việt. Không ai push thẳng lên `main`.
3. **Commit không bao giờ có dòng `Co-authored-by` mang tên agent AI** (Claude, Gemini, Copilot, Codex...), áp dụng cho mọi người. Hook và CI sẽ chặn.
4. Thư mục **`local/`** ở gốc repo là chỗ nháp riêng của mỗi người, không bao giờ được commit.
5. Làm cùng AI: đọc [`workflow/guide/`](workflow/guide/README.md). Luật cho AI: [`AGENTS.md`](AGENTS.md). Quy tắc đặt tên: [`.github/NAMING.md`](.github/NAMING.md).

## Tài liệu

- Thiết kế: [`docs/`](docs/) (mô hình, A\*, ABC, kiến trúc code, dữ liệu, app, thực nghiệm, lộ trình).
- Kế hoạch và barem chấm: [`workflow/plan/`](workflow/plan/README.md).
- Code tham chiếu đã kiểm chứng: [`reference/`](reference/README.md).

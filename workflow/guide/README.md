# Hướng dẫn dùng AI trong đồ án "Chốt món lẩu nhóm"

Dành cho **người code**. Đây không phải luật, mà là prompt và cách làm để AI làm nhanh còn bạn giữ quyền quyết định. Luật cho AI: [`AGENTS.md`](../../AGENTS.md). Cài máy, lệnh chạy: [`.github/CONTRIBUTING.md`](../../.github/CONTRIBUTING.md) và `AGENTS.md` mục 5. Ai làm gì: [`workflow/plan/`](../plan/README.md).

Guide mềm: được bỏ bước, đổi thứ tự khi có lý do. Chỉ vài điều **không nên phá**, xem [05](05-khi-nao-duoc-pha-le.md).

```
Issue -> [Mở phiên] -> Explore -> Plan -> Implement -> Review -> Mở PR -> Cross-check -> Phát hoặc Hải Long duyệt -> Rebase merge
                                 (bạn duyệt)  (từng bước, pytest xanh)
```

| Bạn muốn | Đọc |
| --- | --- |
| Cài máy, mở phiên AI, tạo issue | [01-khoi-tao.md](01-khoi-tao.md) |
| Làm một issue | [02-vong-lap-lam-task.md](02-vong-lap-lam-task.md) |
| Mở PR, cross-check, nhờ duyệt | [03-ket-thuc-task.md](03-ket-thuc-task.md) |
| Test đỏ, không ra 295 / 1.089, hook hoặc CI từ chối | [04-tinh-huong.md](04-tinh-huong.md) |
| Cái gì được bỏ qua, cái gì không | [05-khi-nao-duoc-pha-le.md](05-khi-nao-duoc-pha-le.md) |
| Leader, người đồng duyệt | [06-danh-cho-leader.md](06-danh-cho-leader.md) |
| Tin nhắn đầu đợt và prompt mở đầu issue | [07-bat-dau-dot-code.md](07-bat-dau-dot-code.md) |

Kẹt hoặc bị từ chối: gõ `/hotpot-guide`, AI chỉ đúng trang.

## Năm nguyên tắc

1. **Đưa AI số issue và tài liệu**, không đưa trí nhớ của bạn.
2. **Bắt AI chứng minh nó hiểu**: file đã mở thật, dòng `docs/05` mục 4 định nghĩa mỗi hàm. Tên không có ở đó là tên bịa.
3. **Chia nhỏ**: khoảng 100 dòng, `pytest -q` qua, một commit.
4. **Đòi bằng chứng**: "ra 295" phải là test chạy thật. "App chạy được" chỉ bạn thấy, sau `streamlit run app.py`.
5. **Bạn là chủ**: đọc `git diff` trước khi commit. Commit mang tên bạn, và thầy chấm cột phân chia công việc.

## Công cụ

Lệnh trong guide viết theo Claude Code (`/hotpot-start-task`, ...). Antigravity bỏ tiền tố `hotpot-` (`/start-task`, ...). Không có lệnh gạch chéo: bảo AI làm theo `.agents/skills/<tên skill>/SKILL.md`. **Issue và PR viết tiếng Việt.** Mỗi task **một phiên chat mới**.

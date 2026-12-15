# 07. Bắt đầu đợt code

Trang này có đúng hai thứ để dán: **tin nhắn gửi nhóm** và **prompt mở đầu một issue**. Leader gửi tin nhắn khi đã chốt `workflow/plan/README.md`, `workflow/plan/so-huu.md` và đã mở issue; chỗ trong ngoặc nhọn `<...>` leader điền lúc gửi.

Trước khi dán gì, mỗi người làm một lần cho mỗi bản sao repo (`AGENTS.md` mục 5):

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt ruff
workflow/scripts/setup-dev.ps1          # macOS, Linux: sh workflow/scripts/setup-dev.sh
```

`setup-dev` bật `.githooks/`. Không bật thì hook không chặn, và bạn chỉ biết mình sai lúc CI đỏ.

## 1. Tin nhắn gửi nhóm

> Kế hoạch và bảng sở hữu đã chốt trên `main`. Issue đã lên GitHub, mỗi người đã được gán; vào tab Issues, lọc `assignee:@me`.
>
> Đọc trước khi code, đúng ba file: `workflow/plan/README.md` (mã việc như P3-B1 và việc nào phụ thuộc việc nào), `workflow/plan/so-huu.md` (file nào của ai), `workflow/guide/07-bat-dau-dot-code.md` (mục 2 là prompt dán vào trợ lý AI, cả nhóm dùng chung).
>
> Chạy `setup-dev` một lần để bật hook.
>
> Khung code đã có sẵn trên `main`: mọi hàm của `hotpot/` và `experiments/` đã có đúng chữ ký, thân ném `NotImplementedError`. Việc của mỗi người là điền thân hàm, không thêm hàm công khai, không đổi chữ ký. Issue <số issue P1-A1, P1-A2> của Ngân (mô hình) nên vào `main` sớm vì phần lớn việc khác phụ thuộc. Trong lúc chờ, đọc issue của mình, các mục `docs/` nó nhắc, và hàm JS tương ứng trong `reference/demo_chot_mon_lau.html`; test phần của mình bằng số trong `tests/fixtures/expected_demo.json`.
>
> Hai mốc phải nhớ: bàn 4 người ra **295**, bàn 10 người ra **1.089**.
>
> Một nguyên tắc: **gọi hàm của người khác thì được, sửa file của người khác thì không.**
>
> Và một điều thầy chấm: cột phân chia công việc. **Mỗi người tự commit phần của mình** từ máy mình, không nhờ ai commit hộ. Không commit nào có dòng `Co-authored-by` mang tên Claude, Gemini, Copilot, Codex hay bất kỳ AI nào: hook và CI sẽ chặn.

## 2. Prompt mở đầu một issue, dán cái này

**Mỗi issue một phiên chat mới.** Thay `<SỐ>` bằng số issue. Prompt không chép luật vào mà bảo AI đọc trong repo: sửa luật trong repo là cả nhóm nhận bản mới.

```
Repo này là đồ án Python "Chốt món lẩu nhóm": A* và ABC cho bài toán cái túi, app demo Streamlit. Tôi làm issue #<SỐ>. Làm theo đúng thứ tự sau, dừng ở chỗ tôi phải duyệt.

GIAI ĐOẠN 1, ĐỌC. Chưa viết dòng code nào.
1. Đọc AGENTS.md: luật P1 đến P12 và R1 đến R20 áp dụng cho mọi bước bạn làm.
2. Đọc workflow/memory/preferences.md, workflow/plan/README.md, workflow/plan/so-huu.md.
3. Đọc skill .agents/skills/hotpot-start-task/SKILL.md và hotpot-code; thêm hotpot-streamlit nếu là khối app, hotpot-experiment nếu là thực nghiệm. Đây là quy trình bạn chạy, làm theo từng bước.
4. gh issue view <SỐ>. Đọc đúng các mục docs/ mà issue liệt kê; docs/01 là nguồn sự thật của mô hình, chữ ký hàm ở docs/05 mục 4. Nếu là việc port, mở hàm JS tương ứng trong reference/demo_chot_mon_lau.html. Đọc workflow/memory/code/ cho khu vực này nếu có.
Rồi trả lời tôi, ngắn gọn:
 - Danh sách file bạn ĐƯỢC tạo hoặc sửa, chép nguyên từ issue, kèm module theo so-huu.md.
 - Mọi tên hàm, tham số, trường, khoá kết quả bạn sẽ dùng, kèm dòng tài liệu định nghĩa từng tên.
 - Các việc ở "Phụ thuộc" đã vào main chưa (hàm ở đó còn ném NotImplementedError không).
 - Chỗ nào thiếu, mơ hồ, hoặc docs/ và bản JS nói khác nhau. Đừng tự đặt tên mới để lấp.

GIAI ĐOẠN 2, KẾ HOẠCH. Chờ tôi nói "ok đọc xong".
Chia 3 đến 5 bước, mỗi bước khoảng 100 dòng, sau mỗi bước pytest -q vẫn qua. Mỗi bước nói rõ file nào, test nào chứng minh, mốc nào kiểm (295, 1.089, trùng PuLP). Lưu vào local/steps-<SỐ>.md. Chờ tôi duyệt.

GIAI ĐOẠN 3, CODE. Từng bước một, dừng sau mỗi bước.
Nhánh tạo từ origin/main theo skill hotpot-start-task, tên <type>/<SỐ>-<slug>. Sau mỗi bước: ruff check . và pytest -q, cho tôi xem kết quả thật và git diff --stat, rồi một commit dạng type(scope): mô tả. Commit nhỏ và nhiều.

LUẬT TÔI SẼ KIỂM, PHẠM LÀ LÀM LẠI:
- Chỉ sửa đúng danh sách file ở giai đoạn 1. Thấy lỗi ở file khác thì ghi ra cho tôi, đừng sửa.
- Mọi tên phải có trong tài liệu. Không có thì dừng và hỏi, đừng bịa, đừng đổi chữ ký.
- Công thức chép từ docs/01, logic theo bản JS. Tiền là int, so sánh ràng buộc với sai số 1e-9.
- A* và ABC cài từ đầu bằng thư viện chuẩn và numpy; PuLP chỉ trong hotpot/reference.py. hotpot/ không import streamlit.
- Mọi ngẫu nhiên có seed. Không đổi tham số mặc định. Không đặt file abc.py.
- Không sửa số 295, 1.089 hay tests/fixtures/expected_demo.json cho khớp code. Code lệch thì code sai.
- Không thêm thư viện, không sửa requirements.txt.
- Không commit gì trong local/.
- Nói đúng cái bạn đã chạy. Chưa chạy thì nói chưa chạy.

TUYỆT ĐỐI KHÔNG GHI CÔNG CHO AI, KHÔNG NGOẠI LỆ (luật R8). Trong mọi commit, tiêu đề và nội dung PR, comment issue: không dòng Co-authored-by mang tên bạn hay bất kỳ agent nào, không "Generated with" hay "Made with", không nhắc công cụ AI như tác giả. Commit mang tên tôi, người ngồi máy. Đừng chạy git config user.name hay user.email. Hook và CI sẽ chặn, và tôi sẽ phải sửa lại lịch sử: đừng viết ra ngay từ đầu.

CHỈ DỪNG VÀ HỎI TÔI KHI: thiếu một tên hoặc hàm (R16, R20); docs/ và bản JS mâu thuẫn (R6); cần sửa file của module khác hoặc file chung (R19); cần đổi công thức, tham số mặc định, chữ ký, thêm thư viện (R6). Lúc đó soạn bình luận tiếng Việt cho issue để tôi đăng, gắn nhãn blocked hoặc needs-leader-decision. Chi tiết cài đặt nhỏ (hàm phụ riêng, tên biến cục bộ) thì tự chọn hợp lý và ghi một dòng lý do.

XONG THÌ: chạy ruff check . và pytest -q; liệt kê mọi tên công khai đã dùng kèm dòng tài liệu; rồi chạy skill hotpot-open-pr (PR tiếng Việt theo .github/PULL_REQUEST_TEMPLATE.md, có Closes #<SỐ>). Phần chạy app bằng streamlit run app.py là việc của tôi; chừa chỗ để tôi điền kết quả thật.
```

Ở Antigravity, AI tự gọi `/start-task`, `/code`, `/open-pr` thay cho việc đọc `SKILL.md`; kết quả như nhau.

## 3. Khi bị chặn

AI nói thiếu một hàm, một tên, hay cần file không thuộc bạn: **đừng cho nó tự tạo**. Bình luận vào issue bằng tiếng Việt, nói rõ cần gì và vì sao, gắn nhãn `blocked`, nhắn nhóm, rồi làm issue khác. Hook hoặc CI từ chối: gõ `/hotpot-guide` hoặc đọc [04-tinh-huong.md](04-tinh-huong.md).

## 4. Ba thói quen hằng ngày

1. **Mỗi issue mới bắt đầu từ `main` mới nhất.** `/hotpot-start-task` tạo nhánh từ `origin/main`. Chỉ khi GitHub báo xung đột mới dùng `/hotpot-sync-branch` (rebase, không merge).
2. **Commit nhỏ, nhiều, và tự commit.** Một bước một commit, từ máy bạn, đứng tên bạn. Nhờ rebase merge, từng commit đó nằm trên `main` dưới tên bạn: đó là bằng chứng cho cột C-Task distribution. Không code hộ người khác, không để ai commit hộ mình.
3. **Đọc thông điệp commit trước khi push.** Nhìn dòng cuối: không `Co-authored-by`, không tên công cụ nào. Thấy AI tự thêm một lần thì nhắc nó ngay trong phiên.

# 02. Vòng lặp làm một task

**Explore, Plan, Implement, Review.** Giữa các bước bạn dừng lại kiểm: đó là chỗ bạn cầm lái. Mỗi issue một phiên chat mới, đã dán prompt mở đầu ([01](01-khoi-tao.md) mục B). Bảo AI lưu kế hoạch vào `local/steps-<N>.md` (nháp riêng, không bao giờ bị commit); phiên mới chỉ cần đọc lại file đó.

## Bước 0. Nhận task

`/hotpot-start-task <N>`: đọc issue, gán bạn, kiểm "Phụ thuộc" đã vào `main` chưa, tạo nhánh `type/N-slug` từ `origin/main`, nêu hàng rào phạm vi và kế hoạch ngắn. Việc nhỏ thì thế là đủ; việc lớn dùng hai prompt dưới.

## Bước 1. Explore (chỉ đọc)

```
Issue #<N>. CHƯA SỬA FILE NÀO.
1. gh issue view <N>; đọc đúng các mục docs/ issue liệt kê, và hàm JS tương ứng trong reference/demo_chot_mon_lau.html nếu là việc port.
2. Liệt kê mọi tên hàm, tham số, khoá kết quả sẽ dùng, kèm tài liệu và mục chứa nó (docs/05 mục 3 và 4, docs/02 đến 04, 06, 08). Không có thì ghi "không có trong đặc tả" và DỪNG.
3. Tìm trong hotpot/, tests/, app_ui/ thứ đã có liên quan; đọc workflow/memory/code/ của khu vực này.
4. Trả lời: a) file sẽ sửa b) hàm tái sử dụng được c) code không được xóa hay đổi tên d) chỗ mơ hồ, hoặc docs/ và bản JS nói khác nhau e) API Streamlit, PuLP, numpy định dùng và đã tra ở đâu.
Chỉ nêu file đã mở thật; chưa mở thì ghi "chưa kiểm tra".
```

**Bạn kiểm:** mở thử 2 hoặc 3 đường dẫn và hàm JS AI nêu. docs/ và bản JS khác nhau thì hỏi trong issue, không chọn bừa (R6, R20).

## Bước 2. Plan (chưa code)

```
Lập kế hoạch cho issue #<N>, CHƯA CODE:
1. Tối đa khoảng 5 bước, mỗi bước khoảng 100 dòng, sau mỗi bước pytest -q vẫn qua. File chép nguyên từ issue, không thêm.
2. Mỗi bước: file, test chứng minh, mốc kiểm (295, 1.089, trùng PuLP).
3. Tiêu chí nghiệm thu nào thuộc bước nào; tiêu chí chưa có bước thì nói.
4. Điều cần tôi quyết theo R6: đổi công thức, tham số mặc định, chữ ký docs/05 mục 4, schema docs/06; thêm thư viện; xóa tính năng.
5. Tài liệu phải sửa cùng PR (R7).
Lưu vào local/steps-<N>.md rồi DỪNG.
```

**Bạn duyệt:** bước nào ra ngoài issue, tiêu chí nào chưa có bước, bước nào quá lớn để đọc. Quyết định đáng nhớ thì ghi bằng `/hotpot-record-decision`.

## Bước 3. Implement (từng bước)

```
Duyệt. Làm BƯỚC <k> trong local/steps-<N>.md, chỉ bước đó, theo skill hotpot-code (thêm hotpot-streamlit cho khối app, hotpot-experiment cho thực nghiệm). Viết test cùng code. Xong thì chạy ruff check . và pytest -q, cho tôi xem kết quả thật và git diff --stat, nói điều gì CHƯA kiểm chứng. Xanh thì commit theo .github/NAMING.md, không Co-authored-by. Rồi dừng.
```

**Bạn kiểm mỗi bước:** lướt `git diff` (file lạ, dòng bị xóa nhiều); mốc 295 hay 1.089 nằm trong test thật; bước có giao diện thì tự chạy `streamlit run app.py`.

**AI đang lạc khi:** sửa lần thứ ba vẫn đỏ; nói "chắc chạy" không kèm kết quả; **sửa số kỳ vọng trong test cho khớp code**; sửa file ngoài kế hoạch. Dán:

```
Dừng lại, đừng sửa nữa. Nói: 1) nguyên nhân gốc và bằng chứng (dòng lỗi, giá trị trung gian), 2) đã thử gì, 3) hướng tiếp. Không chắc thì nói "không chắc" và đề xuất cách tìm, ví dụ in giá trị trung gian rồi so với bản JS.
```

Lan ra ngoài phạm vi: "Liệt kê phần thay đổi không thuộc issue #<N>, hoàn tác CHÍNH XÁC phần đó, chạy lại pytest -q, cho tôi xem git diff --stat."

## Bước 4. Review (AI tự soi)

```
Tự review thay đổi của issue #<N> như reviewer khó tính (git diff origin/main...HEAD). Chỉ báo cáo, KHÔNG sửa:
1. Từng tiêu chí nghiệm thu: đạt, không đạt, chưa kiểm chứng (vì sao).
2. File ngoài phạm vi; file bị xóa hoặc đổi tên (git diff --diff-filter=DR --name-status origin/main...HEAD).
3. Công thức đúng docs/01, logic theo bản JS; cận A* không đổi giá trị (P3); ABC theo (2.2) (P4); tiền int, sai số 1e-9 (P6); seed (P7); tham số và chữ ký không đổi (P8, R16); check_feasible (P9); hotpot/ không import streamlit (P2).
4. Thư viện làm hộ thuật toán; requirements.txt bị đổi.
5. Phong cách theo hotpot-code; tài liệu cần sửa.
Xếp theo blocking, major, minor.
```

Tiêu chí "chưa kiểm chứng" là việc **bạn** tự chạy: `pytest -q`, bấm đúng luồng trên app, hoặc chạy lại thực nghiệm cùng seed. Rồi sang [03](03-ket-thuc-task.md).

**Rút gọn:** việc nhỏ thì gộp Explore và Plan, bỏ bước 4 nếu diff dưới khoảng 30 dòng. Không đổi: đọc `git diff` trước khi commit, `pytest -q` xanh trước khi mở PR.

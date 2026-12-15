## Tóm tắt
<!-- Viết bằng tiếng Việt. Đã thay đổi gì và vì sao, trong 2 đến 4 câu. Nếu bạn bỏ một bước của workflow/guide/, thêm một dòng bắt đầu bằng "Deviation:" và nói lý do. -->

## Issue liên quan
Closes #
<!-- Điền số issue sau từ khóa. Nếu đóng nhiều issue, lặp từ khóa trước MỖI số. Nếu không đóng issue nào, viết "Closes: none". Giữ từ khóa Closes bằng tiếng Anh. -->

## Phạm vi
- Mã việc kế hoạch (workflow/plan/README.md, ví dụ P3-B1):
- Module (A đến E):
- File đã đổi (khớp danh sách "File được tạo hoặc sửa" của issue):
- File ngoài danh sách của issue: không có
<!-- Nếu có, liệt kê từng file và lý do. Thông thường phải bỏ file đó ra khỏi Pull Request. -->
- [ ] Mọi công thức tiền, gam, điểm đúng `docs/01-mo-hinh-toan.md`; thuật toán chỉ nằm trong `hotpot/`
- [ ] Không đổi chữ ký hàm đã thống nhất ở `docs/05-kien-truc-code.md` mục 4, không đổi tham số mặc định
- [ ] Không làm việc "Ngoài phạm vi" (`docs/00-tong-quan.md` mục 7)

## Tiêu chí nghiệm thu
<!-- Chép danh sách từ issue. Chỉ đánh dấu ô nào đã thật sự kiểm. Để trống ô chưa làm xong. -->
- [ ]

## Code cũ
- [ ] Tôi không xóa hoặc đổi tên code của tính năng đã có
<!-- Nếu có xóa hoặc đổi tên, thêm dòng dưới đây kèm issue mang nhãn type:removal, nếu không thì xóa comment này:
Removal-Issue: #N -->

## Đã kiểm tra thế nào
<!-- Lệnh đã chạy và kết quả thật (số test qua, giá trị 295 / 1.089 nếu liên quan). Nói rõ phần nào chưa chạy được. -->
```text
ruff check . - <kết quả>
pytest -q - <kết quả>
```

## Tài liệu
- [ ] `docs/*` đã cập nhật cùng code, hoặc thay đổi này không ảnh hưởng tới tài liệu
- [ ] Quyết định đáng nhớ đã ghi vào `workflow/memory/decisions.md`, hoặc không có

## Ảnh chụp màn hình
<!-- Với thay đổi app Streamlit: chụp khối đã sửa. -->

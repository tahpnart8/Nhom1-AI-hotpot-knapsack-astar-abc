# 00 – Tổng quan đồ án

## 1. Đề tài và yêu cầu

- Môn: Trí tuệ nhân tạo. Đây là đồ án cuối kỳ của nhóm.
- Đề tài: **Ứng dụng thuật toán A\* và Artificial Bee Colony (ABC) cho bài toán cái túi (Knapsack problem)**.
- Yêu cầu:
  - Cài đặt cả hai thuật toán.
  - Thực nghiệm và so sánh hai thuật toán.
  - Làm phần mềm demo trực quan bằng **Streamlit** cho một bài toán thực tế.
- Tên sản phẩm: **"Chốt món lẩu nhóm"**.
- Tên repo đề xuất: `hotpot-knapsack-astar-abc`.

## 2. Vì sao chọn bài gọi món lẩu

Không thể làm cùng lúc cả 4 biến thể Knapsack (0/1, Bounded, Unbounded, Fractional). Lý do là mỗi biến thể kéo theo một thiết kế thuật toán và một thiết kế thực nghiệm riêng. Vì vậy nhóm chọn bài thực tế trước, rồi để chính bài đó quyết định biến thể.

| Bài đã cân nhắc | Ý tưởng | Kết luận |
|---|---|---|
| Xe tải giao hàng | Chọn đơn lên xe theo kg và m³ | Bỏ: xa đời sống, nhóm muốn bài gần gũi hơn |
| Đi siêu thị mua đồ ăn | Chọn món theo tiền, tủ lạnh, sức chở | Bỏ: khó lấy dữ liệu giá cả siêu thị; ràng buộc tủ lạnh và sức chở hiếm khi chật thật. Ví dụ thịt sợ hỏng thì vẫn cho vào tủ lạnh được, nên thực tế chỉ còn ràng buộc tiền |
| **Gọi món lẩu theo nhóm** | Chọn món và số phần theo tiền và sức ăn | **Chọn**: dữ liệu chỉ là một menu; cả hai ràng buộc đều chật thật; dễ kể chuyện, demo vui |

## 3. Người dùng và nỗi đau

- **Người dùng:** nhóm 4–10 người (bạn bè, lớp, đồng nghiệp) đi ăn lẩu gọi món lẻ, thường chia tiền đều.
- **Lúc dùng:** khi ngồi vào bàn, trước khi bấm gọi trên máy tính bảng của quán.
- **Nỗi đau:**
  - Cãi nhau gọi món.
  - Gọi dư, ăn không hết.
  - Vượt ngân sách đã hẹn (ví dụ khoảng 300.000 đ mỗi người).
  - Không tính nhẩm nổi khi cùng lúc phải cân tiền, lượng ăn và sở thích của cả chục người.
- **Việc app làm:** "Cho cả bàn biết nên gọi món nào, mỗi món mấy phần, để vừa tiền, vừa no, và nhiều người được ăn món mình thích nhất."

## 4. Phát biểu bài toán (một câu)

Cho menu, danh sách người cùng sức ăn của từng người, ngân sách cả bàn, nồi lẩu đã chọn và bình chọn của từng người. Chọn số phần cho từng món để **tổng điểm thích lớn nhất**, với tổng tiền (gồm nồi) ≤ ngân sách và tổng khối lượng ≤ sức ăn cả bàn.

Chi tiết toán học nằm ở `01-mo-hinh-toan.md`.

## 5. Ba chế độ giải trong app

| Chế độ | Thuật toán | Đặc điểm |
|---|---|---|
| Chính xác | A\* | Ra nghiệm tối ưu, có thể chậm hoặc chạm giới hạn khi bài lớn |
| Nhanh | ABC | Ra đơn rất nhanh, không bảo đảm tối ưu |
| **Tự động** (mặc định) | ABC → A\* | ABC cho đơn có điểm L, rồi A\* dùng L để cắt nhánh. Kết quả luôn có đơn gọi và luôn biết đơn đó đạt ít nhất L/U mức tối ưu |

## 6. Mục lục báo cáo của nhóm

Mục lục chi tiết của Chương 4 đã chốt. Các chương khác ghi theo nội dung; **cần điền lại đúng tên mục theo doc chung của nhóm**.

- Chương 1. Tổng quan: bối cảnh, mục tiêu, phạm vi.
- Chương 2. Cơ sở lý thuyết: bài toán cái túi và các biến thể, A\*, ABC.
- Chương 3. Mô hình hoá bài toán và thiết kế thuật toán: mô hình lẩu, A\*, ABC, chế độ kết hợp.
- **Chương 4. Thực nghiệm, phân tích và đánh giá** (Phát phụ trách):
  - 4.1.1 Xây dựng các bộ dữ liệu thực nghiệm
  - 4.1.2 Xác định các kịch bản và điều kiện thực nghiệm
  - 4.1.3 Xác định tiêu chí và phương pháp đánh giá
  - 4.2 Kết quả thực nghiệm của thuật toán A\*
  - 4.3 Kết quả thực nghiệm của thuật toán ABC
  - 4.4 So sánh kết quả thực nghiệm giữa A\* và ABC
    - 4.4.1 So sánh chất lượng lời giải
    - 4.4.2 So sánh thời gian thực thi
    - 4.4.3 So sánh tài nguyên và chi phí tìm kiếm
    - 4.4.4 So sánh khả năng mở rộng khi kích thước dữ liệu tăng
  - 4.5 Phân tích ảnh hưởng của các tham số thuật toán
  - 4.6 Đánh giá ưu điểm, hạn chế và khả năng ứng dụng
- Chương 5. Ứng dụng thực tế: app Streamlit "Chốt món lẩu nhóm".
- Chương 6. Kết luận và hướng phát triển.

**Nguyên tắc nối các chương:** Chương 4 chạy đúng code A\* và ABC mà Chương 3 mô tả và app ở Chương 5 dùng.

**Chương 4 khác Chương 5 ở đâu:**

| | Chương 4 | Chương 5 |
|---|---|---|
| Dữ liệu | Hàng trăm bộ dữ liệu sinh tự động có seed | Vài bàn ăn cụ thể với menu thật |
| Mục đích | Đánh giá thuật toán có kiểm soát | Cho thấy app giải bài gọi món thật |
| Kết quả | Bảng, hình, kiểm định | Ảnh màn hình, đơn gọi, giải thích |

## 7. Ngoài phạm vi (không làm, ghi vào hướng phát triển)

- Ràng buộc "≥", ví dụ "ai cũng có ít nhất một món thích" hay "phải ăn đủ no". Thêm những ràng buộc này làm bài rời khỏi dạng Knapsack.
- Món đi cặp (giá trị không cộng dồn), combo khuyến mãi của quán.
- Chia tiền không đều; tài khoản người dùng; kết nối máy gọi món của quán.
- Luật công bằng bắt buộc. App chỉ hiển thị ai bị thiệt ("Ai được ăn món mình thích").

## 8. Sản phẩm đã có (ngoài repo)

- Demo HTML/JS tương tác, đã kiểm chứng số liệu: bản sao ở `reference/demo_chot_mon_lau.html`.
- Brief đồ án gửi nhóm (docx, có ảnh chụp màn hình demo). Nội dung đã được gom vào các file `docs/`.
- Đề xuất Chương 4 (docx). Nội dung nằm ở `docs/08-thuc-nghiem-chuong4.md`.
- Trang quy trình thực nghiệm có chạy thử pilot: `reference/quy_trinh_thuc_nghiem.html`.

# Barem chấm điểm của thầy và cách đồ án đáp ứng

Nguồn: thầy phát cho học phần Trí tuệ nhân tạo (leader chép lại ngày 2026-12-15). Đây là thước đo cuối cùng của mọi việc trong `workflow/plan/`. Khi một việc không phục vụ cột nào dưới đây, hỏi leader trước khi làm.

## 1. Nguyên văn yêu cầu

- Chọn 1 trong 20 đề tài theo nhóm, không trùng. Đề của nhóm: *Ứng dụng A\* và Artificial Bee Colony cho bài toán cái túi*.
- Nên xây giao diện chương trình dạng form. Trên Python dùng một thư viện GUI (được cộng điểm). Thầy yêu cầu có **ứng dụng demo**; nhóm chọn **Streamlit** (dễ làm, deploy được).
- **Chương trình: 4 điểm.** Cách tổ chức chương trình, phân tách hàm chức năng rõ ràng, thuật toán trình bày rõ ràng (**cài đặt lại từ đầu**), khai thác các tình huống khác nhau, so sánh hiệu năng các thuật toán, giao diện ứng dụng.
- **Báo cáo: 4 điểm.** Trình bày rõ ràng từng phần theo mẫu. Hạn chế tối đa copy/dán và ảnh chụp màn hình không giải thích. Kiểm tra đạo văn bằng Turnitin cấu hình mặc định, **tỷ lệ lặp dưới 20%**, đính kết quả vào cuối báo cáo (nối file). **40 đến 60 trang.**
- **Trình bày và hỏi đáp: 2 điểm.** Tập trung, cô đọng, rõ những gì đã làm, **chạy demo**, trả lời trôi chảy.

## 2. Các cột trong bảng điểm

| Cột | Nghĩa | Đồ án đáp ứng bằng | Phần việc chính |
| --- | --- | --- | --- |
| C-Modulization | Tổ chức chương trình, tách hàm | Package `hotpot/` tách theo thuật toán, app chỉ import (`docs/05`); skill `hotpot-code` | Mọi module |
| C-Algo setup | Thuật toán cài đặt lại từ đầu, trình bày rõ | `hotpot/astar.py`, `hotpot/abc_colony.py`, `hotpot/greedy.py` tự viết; PuLP chỉ là thước đo OPT, không phải thuật toán được chấm | Module B, C |
| C-Experiments | Khai thác tình huống, so sánh hiệu năng | KB1 đến KB6, D1 đến D3 (`docs/08`) | Module E (và B, C hỗ trợ) |
| C-GUI | Giao diện ứng dụng | App Streamlit 9 khối (`docs/07`) | Module D (và A, B, C mỗi người một khối) |
| C-Task distribution | Chia việc trong nhóm | Mỗi người sở hữu một module, issue và PR mang tên mình, commit của chính mình (`so-huu.md`) | Cả nhóm |
| R-Chapter 1 đến 4 | Từng chương báo cáo | Theo mẫu `Mau Do An.docx` của thầy | Xem mục 3 |
| Presentation | Trình bày | Kịch bản demo `docs/07` mục 7 | Cả nhóm |
| QA | Hỏi đáp | Bộ câu hỏi `docs/10` mục 2 | Cả nhóm |

## 3. Việc còn phải đồng nhất (leader chốt)

- **Số chương báo cáo.** Bảng điểm chấm R-Chapter 1 đến 4, và file mẫu của thầy (`Mau Do An.docx`, ở thư mục môn học, không nằm trong repo) có đúng 4 chương:
  1. Tổng quan (giới thiệu, phát biểu bài toán, các hướng tiếp cận)
  2. Thuật toán (giới thiệu thuật toán, ứng dụng vào bài toán)
  3. Các kết quả thực nghiệm (các tình huống, phân tích và đánh giá)
  4. Kết luận (kết quả đạt được, hạn chế và hướng phát triển)

  Sau đó là Tài liệu tham khảo và Phụ lục: link GitHub, hướng dẫn cài đặt và sử dụng, **bảng phân công nhiệm vụ rõ ràng ("không cùng nhau làm")**. Trong khi đó `docs/00-tong-quan.md` mục 6 đang dự kiến 6 chương: "Chương 4. Thực nghiệm" của docs tương ứng **Chương 3** của mẫu; Chương 2, 3 của docs gộp vào Chương 2 của mẫu; app Streamlit (Chương 5 của docs) phải tìm chỗ trong 4 chương hoặc phụ lục. Nhóm đã có mục lục 6 chương (1 Tổng quan, 2 Cơ sở lý thuyết, 3 Thiết kế và triển khai, 4 Thực nghiệm, 5 Ứng dụng, 6 Kết luận) với người viết từng mục ở [muc-luc-bao-cao.md](muc-luc-bao-cao.md); cần hỏi thầy có chấp nhận 6 chương thay cho mẫu 4 chương không.
- **C-Task distribution được chấm**, nên mỗi thành viên phải có code của mình trên `main` (commit đứng tên mình) và phần báo cáo của mình. Không ai code hộ người khác; AI chỉ là công cụ, không đứng tên (luật R8).
- **"Cài đặt lại từ đầu"**: không dùng thư viện có sẵn cho A\* hay ABC. Được dùng `heapq`, `numpy`, `random`. PuLP chỉ dùng để tính OPT làm thước đo, và báo cáo phải nói rõ điều này.
- **Turnitin dưới 20%**: tự viết lời văn; công thức và trích dẫn ghi nguồn (`docs/10` mục 3). Không dán nguyên văn từ tài liệu tiếng Anh dịch máy.
- **Deploy Streamlit** (tuỳ chọn, cộng ấn tượng khi demo): Streamlit Community Cloud đọc repo public. Quyết định khi app xong.

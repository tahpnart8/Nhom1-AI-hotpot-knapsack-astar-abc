# Mục lục báo cáo và người phụ trách

Mục lục chung của cả nhóm (leader đưa ngày 2026-12-15), kèm người viết từng mục. Nguyên tắc chia: **mỗi người viết phần gắn với code mình làm**, để cột C-Task distribution và các cột R-Chapter của barem (`barem.md`) khớp nhau, và phụ lục "Phân công nhiệm vụ rõ ràng, không cùng nhau làm" của mẫu báo cáo có nội dung thật.

> **Trạng thái: BẢN ĐỀ XUẤT.** Cột "Người viết" là đề xuất ban đầu, leader chốt. Ba chỗ cần chốt ở cuối trang.

Tổng 40 đến 60 trang, Turnitin dưới 20%. Mỗi người khoảng 8 đến 12 trang. Nguồn nội dung có sẵn: cột "Lấy từ".

## CHƯƠNG 1. TỔNG QUAN VỀ BÀI TOÁN

| Mục | Người viết | Lấy từ |
| --- | --- | --- |
| 1.1. Giới thiệu về bài toán Knapsack | Ngân | |
| 1.1.1. Định nghĩa | Ngân | Kellerer và cộng sự (2004) |
| 1.1.2. Các biến thể của bài toán Knapsack | Ngân | `docs/01` mục 7 |
| 1.1.3. Đặc điểm và độ phức tạp của bài toán | Ngân | Pisinger (2005) |
| 1.2. Phát biểu bài toán (bài "Chốt món lẩu nhóm") | Ngân | `docs/00` mục 3, 4 |
| 1.3. Một số hướng tiếp cận giải quyết bài toán | Phúc | `docs/00` mục 2, `docs/10` |
| 1.4. Mục tiêu và phạm vi nghiên cứu | Phát | `docs/00` mục 1, 7 |

## CHƯƠNG 2. CƠ SỞ LÝ THUYẾT VÀ CÁC THUẬT TOÁN

| Mục | Người viết | Lấy từ |
| --- | --- | --- |
| 2.1. Cơ sở lý thuyết về thuật toán A\* (2.1.1 đến 2.1.4) | Long | Hart, Nilsson, Raphael (1968); slide môn học |
| 2.2. Cơ sở lý thuyết về thuật toán ABC (2.2.1 đến 2.2.5) | Phúc | Karaboga (2005) |
| 2.3. So sánh đặc điểm lý thuyết của A\* và ABC | Long | `docs/10` mục 2 |
| 2.4. Các nghiên cứu và hướng cải tiến thuật toán A\* | Long | |
| 2.5. Các nghiên cứu và hướng cải tiến thuật toán ABC | Phúc | |

## CHƯƠNG 3. THIẾT KẾ VÀ TRIỂN KHAI THUẬT TOÁN

| Mục | Người viết | Lấy từ |
| --- | --- | --- |
| 3.1. Mô hình hóa bài toán Knapsack | Ngân | `docs/01` (nguồn sự thật mô hình) |
| 3.2. Thiết kế thuật toán A\* cho bài toán Knapsack (3.2.1 đến 3.2.4) | Long | `docs/02`, `hotpot/astar.py` |
| 3.3. Thiết kế thuật toán ABC cho bài toán Knapsack (3.3.1 đến 3.3.5) | Phúc | `docs/03`, `hotpot/abc_colony.py`, `hotpot/greedy.py` |
| 3.4. Xây dựng chương trình thực nghiệm | | |
| 3.4.1. Môi trường và công cụ triển khai | Tú | `requirements.txt`, `docs/05` mục 2 |
| 3.4.2. Thiết kế cấu trúc chương trình | Phát | `docs/05` mục 1, 4 |
| 3.4.3. Xây dựng dữ liệu đầu vào và đầu ra | Ngân | `docs/06`, `docs/05` mục 3 |

Chế độ kết hợp ABC → A\* (`docs/04`) gọi là "thiết kế của nhóm" (AGENTS.md P11). Long viết, đặt ở cuối 3.2 hoặc thêm mục 3.2.5 khi chốt.

## CHƯƠNG 4. THỰC NGHIỆM, PHÂN TÍCH VÀ ĐÁNH GIÁ

| Mục | Người viết | Lấy từ |
| --- | --- | --- |
| 4.1. Thiết kế thực nghiệm (4.1.1 đến 4.1.3) | Phát | `docs/08` mục 1 đến 7 |
| 4.2. Kết quả thực nghiệm của thuật toán A\* | Phát (Long rà phần giải thích A\*) | `results/`, `reports/` |
| 4.3. Kết quả thực nghiệm của thuật toán ABC | Phát (Phúc rà phần giải thích ABC) | `results/`, `reports/` |
| 4.4. So sánh kết quả thực nghiệm giữa A\* và ABC (4.4.1 đến 4.4.4) | Phát | `docs/08` mục 10 |
| 4.5. Phân tích ảnh hưởng của các tham số thuật toán | Phát | KB4, KB5, KB6 |
| 4.6. Đánh giá ưu điểm, hạn chế và khả năng ứng dụng của từng thuật toán | Phát | |

## CHƯƠNG 5. ỨNG DỤNG (tên đầy đủ cần chốt, xem cuối trang)

Leader mới đưa tới tiêu đề chương; các mục dưới là đề xuất theo `docs/07`.

| Mục (đề xuất) | Người viết | Lấy từ |
| --- | --- | --- |
| 5.1. Giới thiệu ứng dụng "Chốt món lẩu nhóm" và hành trình người dùng | Tú | `docs/07` mục 1, 2 |
| 5.2. Kiến trúc ứng dụng và cách gọi thuật toán | Tú | `docs/07` mục 5, 6 |
| 5.3. Giao diện và chức năng từng khối | Tú (khối 1 đến 5), Ngân (khối 6, 9), Long (khối 7), Phúc (khối 8) | `app_ui/` |
| 5.4. Kịch bản demo và kết quả trên bàn mẫu | Tú | `docs/07` mục 7 |

## CHƯƠNG 6. KẾT LUẬN

| Mục | Người viết |
| --- | --- |
| 6.1. Các kết quả đạt được | Tú |
| 6.2. Những hạn chế và hướng phát triển | Tú (mỗi người gửi 2 đến 3 ý cho phần của mình) |

## TÀI LIỆU THAM KHẢO và PHỤ LỤC

| Mục | Người viết |
| --- | --- |
| Tài liệu tham khảo (gộp từ mọi người, một định dạng) | Phát |
| Phụ lục: link GitHub, hướng dẫn cài đặt và sử dụng, bảng phân công nhiệm vụ, kết quả Turnitin | Phát |

## Tải theo người (ước lượng)

| Người | Phần viết |
| --- | --- |
| Phát | 1.4, 3.4.2, Chương 4, tài liệu tham khảo, phụ lục |
| Long | 2.1, 2.3, 2.4, 3.2, chế độ kết hợp, khối 7 ở 5.3 |
| Ngân | 1.1, 1.2, 3.1, 3.4.3, khối 6 và 9 ở 5.3 |
| Tú | 3.4.1, Chương 5, Chương 6 |
| Phúc | 1.3, 2.2, 2.5, 3.3, khối 8 ở 5.3 |

## Chỗ cần leader chốt

1. **Tiêu đề Chương 5** bị cắt ở "CHƯƠNG 5. ỨNG DỤNG G...". Đề xuất: "CHƯƠNG 5. ỨNG DỤNG GIẢI BÀI TOÁN CHỐT MÓN LẨU NHÓM".
2. **Đánh số Chương 6**: bản đưa tới ghi 5.1 và 5.2 dưới Chương 6; trang này đã sửa thành 6.1 và 6.2.
3. **6 chương so với mẫu 4 chương của thầy** (`barem.md` mục 3): bảng điểm có cột R-Chapter 1 đến 4. Cần hỏi thầy có chấp nhận 6 chương không; nếu không, gộp Chương 2 và 3 thành chương thuật toán, đưa Chương 5 vào Chương 3 hoặc phụ lục.
4. Khi chốt, sửa `docs/00-tong-quan.md` mục 6 cho khớp trang này (hiện `docs/00` mục 6 mới ghi chi tiết Chương 4).

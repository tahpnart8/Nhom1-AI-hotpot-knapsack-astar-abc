# Ghi chú dữ liệu menu thật (bản nháp)

Ngày thu thập: 15/12/2026. Chỉ đọc trang công khai, không đăng nhập, không gửi form, không tải file.

Hai file đi kèm:

- `menu_haidilao_nhap.csv`: 68 món, đủ 7 nhóm như `menu_demo.csv`.
- `broths_haidilao_nhap.csv`: 9 vị nước lẩu và 1 ngăn nước trong 0 đ.

Cột `nguon` ghi mã nguồn (S1, S2...). Phần nào là ước lượng thì có chữ `uoc_luong:` kèm cách ước lượng.

## 0. Quy tắc của nhóm cần nhớ

- Tên app và giao diện **không dùng tên thương hiệu** (AGENTS.md P10). Tên thư mục và tên file ở đây chỉ để nhóm tự nhận ra. Khi chép vào `data/menu.csv` thì đổi tên file.
- Bốn món có tên quán trong tên gốc đã được đổi sang tên trung tính: bo2 "Thịt bò tẩm ướp đặc biệt", hs4 "Cá basa phi lê", ml5 "Bao tử bò giòn", ml10 "Thịt cừu".
- Trong báo cáo chỉ ghi: "dữ liệu thu thập từ một chuỗi lẩu tại TP.HCM, ngày 15/12/2026".
- `docs/06` mục 2 yêu cầu dữ liệu của **một chi nhánh cụ thể**. S1 không nói rõ chi nhánh (xem dưới). Trước khi đưa vào `data/menu.csv`, nên đối chiếu tại một chi nhánh, ví dụ chụp menu giấy hoặc menu máy tính bảng.

## 1. Nguồn (truy cập 15/12/2026)

| Mã | Nguồn | Ngày của nguồn | Dùng cho |
|---|---|---|---|
| S1 | haidilaovn.com/menu-haidilao/. Trang bên thứ ba, ghi là chép menu ShopeeFood (shop ID 1113034, TP.HCM). Trang ghi chi nhánh không thống nhất: Landmark 81 hoặc Giga Mall Thủ Đức. | Không ghi ngày, "Copyright 2026" | **Nguồn chính**: giá phần, giá nửa phần, giá vị lẩu, phí gia vị |
| S2 | haidilaovietnam.vn/menu-haidilao/. Menu tại quán, bản cũ, giá chưa VAT. Có bảng giá vị theo cỡ nồi S/M/L. | Không ghi ngày (bản cũ, còn chi nhánh Bitexco) | Giá 4 món heo ước lượng; tỉ lệ giá vị theo cỡ nồi |
| S3 | finhay.com.vn/lau-haidilao | 10/09/2026 | Giá vị "đ/ngăn", nồi 1/2/4 ngăn, nước lọc miễn phí, quầy gia vị 43.200 đ/người |
| S4 | finhay.com.vn/cach-an-haidilao-tiet-kiem | 08/12/2025 | Nồi 4 ngăn có 2 ngăn nước lọc, nửa phần, ưu đãi sinh viên |
| S5 | ipos.vn/review-nha-hang-lau-haidilao/ | 06/12/2023 | Giá vị theo cỡ nồi: nồi đơn 120–210k, 2 ngăn 65–115k, 4 ngăn 35–65k mỗi vị |
| S6 | tripday.vn/review/haidilao-landmark-81/ | Cập nhật 15/11/2026 | Combo Landmark 81; nước sôi miễn phí |
| S7 | vietnammm.com/haidilao-review/ | Cập nhật 08/10/2026 | "35.000đ/ngăn (nồi 4 ngăn) đến 210.000đ/vị (nồi đơn)" |
| S8 | hanoidep.vn/haidilao-menu-gia/ | 05/11/2026 | Giá trên menu chưa gồm VAT và phí dịch vụ (nếu có) |

Không đọc được: trang chính thức haidilaovietnam.com (lỗi 403), GrabFood chi nhánh Vạn Hạnh (403), ShopeeFood chi nhánh Phan Văn Trị (trang tải bằng JavaScript, không có nội dung), haidilaovn.org (lỗi 522). Không tìm được ảnh menu tại quán năm 2025–2026 có giá từng món.

## 2. Sự thật đã thấy trong nguồn

1. **Nửa phần**: S1 ghi giá nửa phần thật cho 25 món có cả phần nguyên. Tỉ lệ nửa/phần từ 0,50 đến 0,625, đa số 0,55–0,58. Ví dụ ba chỉ bò 237.600 / 129.600.
2. **Món chỉ thấy bán nửa phần** (7 món): ruột vịt, cật heo, thịt cừu, đậu phụ ky cuộn, đậu phụ cá, trứng cút, rong biển.
3. **Mọi món có nửa phần đều có 2 × giá nửa ≥ giá phần.** Có 8 món bằng đúng (kim châm, đùi gà, rau muống, cải thìa, mồng tơi, huyết vịt...). Vì vậy nhận xét "không bao giờ cần gọi hai nửa phần" ở `docs/01` mục 2 vẫn đúng: hai nửa không rẻ hơn một phần, nhiều nhất chỉ bằng.
4. **Nước lẩu**: S1 ghi một giá cho mỗi vị, từ 43.200 (thảo dược) đến 86.400 (collagen). S3 ghi đây là giá mỗi ngăn, có nồi 1/2/4 ngăn, ngăn nước lọc miễn phí. S2 và S5 (cũ hơn) cho thấy **giá mỗi vị phụ thuộc cỡ nồi**. Ví dụ vị cà chua ở S2: 35.000 (1 ngăn của nồi 4 ngăn), 65.000 (nồi 2 ngăn), 120.000 (nồi đơn).
5. **Quầy gia vị** tính theo người: 43.200 đ (S1, S3); 40.000 đ chưa VAT (S2).
6. **VAT**:
   - Các bài review ghi giá trên menu chưa gồm VAT (S3, S7, S8).
   - Giá đồ ăn ở S1 đều bằng một số tròn nghìn nhân 1,08. Ví dụ 237.600 = 220.000 × 1,08, và múa mì 21.600 = 20.000 × 1,08 (các bài khác ghi múa mì 20.000).
   - Giá nước ngọt ở S1 bằng một số tròn nghìn nhân 1,10. Ví dụ Coca 1,5L 44.000 = 40.000 × 1,1.
   - **Suy luận (chưa xác minh tại quán):** giá S1 là giá menu đã cộng VAT, 8% cho đồ ăn và 10% cho nước ngọt.
7. **Khăn, trà**: không nguồn nào ghi có thu phí khăn. Nước tự chọn (trà đá, sữa đậu nành...) 10.000 đ theo S2 cũ. **Phí dịch vụ**: không nguồn nào ghi một mức cụ thể.
8. Giá S1 cao hơn menu cũ S2 khoảng 1,4 lần, tính theo trung vị của 25 món có ở cả hai nguồn. Chưa rõ phần chênh do tăng giá theo thời gian hay do giá trên app giao hàng cao hơn giá tại quán.

## 3. Những gì là ước lượng

- **Khối lượng: 100% là ước lượng.** Không nguồn nào ghi gam. Quy tắc dùng trong file:

  | Loại món | Gam một phần |
  |---|---|
  | Thịt lát | 200 |
  | Thịt cao cấp, thịt ướp miếng lớn | 150 |
  | Nội tạng | 150 |
  | Viên, chả, đậu chế biến | 180–200 |
  | Hải sản có vỏ hoặc xương, ếch | 250–300 |
  | Mực, bạch tuộc | 200 |
  | Rau lá | 250–300 |
  | Nấm | 200 |
  | Củ, bắp | 250 |
  | Miến, bún, bánh gạo | 200 |
  | Mì gói | 100 (giống demo) |
  | Mì kéo | 150 |
  | Hải sản thập cẩm | 400 |

  Món chỉ bán nửa phần lấy một nửa số gam của loại đó.
- **Giá 4 món heo (he3–he6)** lấy từ S2 nhân 1,5. Hệ số 1,5 = tăng giá khoảng 1,4 lần nhân VAT 1,08, làm tròn nghìn. S1 có quá ít món heo nên phải ước lượng.
- **`co_nua_phan = 0`** ở nhiều món nghĩa là "không thấy nửa phần trên S1", chưa chắc quán không bán. S3 nói "hầu hết các món thịt và rau củ" có nửa phần.

## 4. Đề xuất quy tắc quy đổi (không đổi thuật toán)

1. **Giá đã gồm VAT**: dùng thẳng giá S1. VAT là phép nhân theo tỉ lệ, nên gộp sẵn vào giá từng món thì ràng buộc tiền vẫn tuyến tính. Không xử lý VAT riêng.
2. **Phí cố định theo người** (quầy gia vị 43.200 × số người) được trừ khỏi ngân sách như tiền nồi. Cách không phải sửa code: ghi trong báo cáo "ngân sách nhập vào app là ngân sách sau khi trừ phí gia vị". Ví dụ bàn 10 người, 3.000.000 đ thì nhập 3.000.000 − 432.000 = 2.568.000. Nếu muốn app tự trừ thì đó là thay đổi tiền xử lý, cần trưởng nhóm quyết (R6).
3. **Giá nửa phần**: nên **giữ quy tắc 55%**. Đây là bất biến P1 trong AGENTS.md và là cách `docs/01` tính `hp`. So với giá thật, chênh từ −5.800 đến +5.000 đ mỗi nửa phần. Cột `gia_nua_phan` trong file nháp đang để **giá thật** để tham khảo. Nếu nhóm muốn dùng giá thật thì cần trưởng nhóm quyết, vì đổi công thức (R6). Dù chọn cách nào, giá thật vẫn thoả 2 × nửa ≥ phần nên mô hình vẫn đúng.
4. **Món chỉ bán nửa phần**: coi "1 nửa phần" là "1 phần", đặt `co_nua_phan = 0`. Không cần ước lượng giá phần nguyên.
5. **Món tính theo cái hoặc viên** (trứng cút, viên, hoành thánh): một đĩa trên menu là một phần. Gam = số viên ước lượng × gam một viên.
6. **Nước lẩu**: cột `gia` là giá một ngăn của nồi 4 ngăn. Nồi 4 ngăn khớp dữ liệu nhất, nên Chương 5 nên dùng nồi 4 ngăn. Với nồi 1 hoặc 2 ngăn, công thức "tiền nồi = tổng giá vị" của mô hình sẽ **thấp hơn thực tế**: theo S2, giá mỗi vị gấp khoảng 1,8 lần (nồi 2 ngăn) và 3,4 lần (nồi đơn). Ghi điều này thành hạn chế. Ngăn nước trong 0 đ vẫn đúng mô hình.

## 5. Nên bỏ, vì làm bài toán rời dạng Knapsack hoặc khó hiểu

- **Combo, set phần**: ngoài phạm vi (R17), vì đó là món đi cặp.
- **Đồ uống, tráng miệng, đồ chiên ăn liền**: không phải đồ nhúng. Ví dụ màn thầu, quẩy, khoai tây chiên phô mai, cơm, cơm chiên, gà viên sốt cam, tempura tôm.
- **Nồi lẩu điện, bộ dụng cụ mang đi, sản phẩm đóng hộp**: không phải món ăn.
- **Ưu đãi sinh viên giảm 69% giờ thấp điểm (S4) và mã giảm giá**: giá phụ thuộc giờ và điều kiện, ràng buộc tiền không còn cố định.
- **Chọn cỡ nồi làm biến quyết định**: giá vị phụ thuộc cỡ nồi. Nếu để thuật toán tự chọn nồi thì sinh thêm biến có tương tác, rời Knapsack thuần. Giữ nồi là đầu vào do người dùng chọn.
- **Món đắt, bán nguyên con hoặc chỉ nửa phần rất đắt**: cá mú đen 496.800, Wagyu A5 nửa phần 972.000. Đã bỏ khỏi file vì gần như không bao giờ được chọn và chỉ làm bảng rối. Riêng bo7 Wagyu F1 950.400 vẫn để lại; nhóm có thể bỏ.
- **Món trùng tên trên S1** (ví dụ "Thịt bò ... (nửa phần)" và "Bò ... (nửa phần)" cùng giá): đã gộp làm một.
- **Phí dịch vụ theo phần trăm** (nếu quán có): là phép nhân lên tổng tiền. Có thể gộp vào giá như VAT, nhưng chưa thấy nguồn nào ghi, nên không đưa vào.

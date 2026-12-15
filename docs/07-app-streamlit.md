# 07 – App Streamlit "Chốt món lẩu nhóm"

Khung giao diện tham khảo: mở `reference/demo_chot_mon_lau.html` bằng trình duyệt. Giữ **đúng các khối, thứ tự và thông tin hiển thị** của demo. Màu sắc và bố cục chi tiết được đổi theo khả năng của Streamlit.

## 1. Hành trình người dùng

1. **Thiết lập bàn ăn:** nhập tên từng người, chọn sức ăn (ít / vừa / nhiều). Có nút nạp bàn mẫu 4 và 10 người.
2. **Ngân sách và nồi:** nhập ngân sách cả bàn; chọn nồi 1 / 2 / 4 ngăn và vị từng ngăn. App báo ngay tiền nồi, tiền còn cho đồ nhúng và sức ăn cả bàn.
3. **Bình chọn:** chọn tên mình ở ô "Đang chấm cho"; mỗi món bấm để đổi Không → Thích → Rất thích. Cạnh mỗi món hiện tên (chữ cái đầu) những người đã thích.
4. **Xem đơn gọi đề xuất:** app tự chạy lại sau mỗi thay đổi.
5. **Điều chỉnh:**
   - "Ghim: luôn gọi ít nhất x phần": ghim mức hiện tại làm mức tối thiểu. "Gọi thêm nửa phần" (món không có nửa phần: "Gọi thêm 1 phần"): ghim ở mức hiện tại + 1. Các nút nằm trong popover "…" cuối dòng (PR #63).
   - "Bỏ ghim".
   - "Bỏ món".
   - Ở mục "Được thích nhưng chưa gọi": "Ghim nửa" / "Ghim 1 phần", hoặc "Gọi lại" nếu món đang bị bỏ.
6. **Hỏi "nếu…":** nút "Vẽ đường cong" ngân sách.
7. Chốt đơn rồi bấm gọi trên máy của quán (ngoài app).

## 2. Bình chọn, Ghim và Bỏ món khác nhau thế nào (giải thích trong app)

| Thao tác | Với người dùng | Trong mô hình |
|---|---|---|
| Thích / Rất thích | "Muốn ăn, ưu tiên hơn", không bắt buộc gọi | Cộng vào V_d (mềm) |
| Ghim / Gọi thêm | "Chắc chắn gọi ít nhất từng này" | Mức tối thiểu m_d, trừ trước (cứng) |
| Bỏ món | "Không gọi món này" | Loại món khỏi bài (cứng) |

Món được thích chưa chắc được gọi; món chỉ được gọi nếu đáng tiền và đáng chỗ trong bụng so với các món khác.

## 3. Các khối trên màn hình (theo thứ tự)

| # | Khối | Nội dung | Gợi ý Streamlit |
|---|---|---|---|
| 1 | Bàn ăn | Danh sách người (tên, sức ăn, nút xoá; không xoá được người cuối cùng); thêm người; nút bàn mẫu 4 / 10 | `st.data_editor` hoặc các hàng `st.columns` |
| 2 | Ngân sách và nồi lẩu | Ngân sách (bước 50.000); số ngăn; vị từng ngăn; dòng "Tiền nồi X được trừ trước; còn Y cho đồ nhúng. Sức ăn cả bàn: Z g." | `st.number_input`, `st.selectbox` |
| 3 | Cách xếp món | 3 chế độ: Tự động (mặc định) / Chính xác (A\*) / Nhanh (ABC); ô "Gọi thêm đĩa" chọn r ∈ {0,5; 0,6; 0,7; 0,8} | `st.radio(horizontal=True)` / `st.segmented_control` |
| 4 | Menu và bình chọn | "Đang chấm cho: [người]"; menu nhóm theo 7 nhóm món; mỗi món ghi giá, giá nửa phần, gam, nút 3 trạng thái, chấm tên người đã thích | `st.tabs` theo nhóm món hoặc `st.expander`; `st.segmented_control` cho 3 trạng thái |
| 5 | **Đơn gọi đề xuất** | Xem mục 4 bên dưới | cột phải (`st.columns([3,2])`) hoặc ngay dưới menu |
| 6 | Một món được mã hoá thế nào | Chọn một món; bảng s → Lượng → Cách gọi thật → Tiền → Gam → Điểm → Điểm thêm; tô dòng đang được chọn; ghi chú S tối đa và V | `st.dataframe` có style |
| 7 | Bên trong thuật toán | Số món được xét, tổng số mức lựa chọn, thời gian, A\*: nút mở rộng, A\*: OPEN lớn nhất, ABC: số lần đánh giá; đường hội tụ ABC kèm nét đứt cận trên U; nút "So sánh 3 chế độ" ra bảng | `st.metric`, `st.line_chart` / plotly |
| 8 | Nếu đổi ngân sách thì sao? | Nút "Vẽ đường cong"; đường tổng điểm theo ngân sách, chấm ngân sách hiện tại; câu "Thêm X đ thì tổng điểm từ A lên B…" | plotly / matplotlib |
| 9 | Mô hình đang chạy | Công thức mô hình và giải thích ngắn về biến, A\*, ABC, chế độ Tự động | `st.latex`, `st.markdown` trong `st.expander` |

## 4. Khối "Đơn gọi đề xuất" (quan trọng nhất)

- Ba số lớn: **Tổng điểm** (= value + forced), **Mỗi người trả** (= tổng tiền gồm nồi / số người), **Tổng số phần** (một chữ số thập phân).
- **Dòng chứng nhận** theo status (`04-solver-auto-reference.md`, mục 1): xanh với `proved`, vàng với `bound` / `bound_root`, đỏ với `astar_limit` hoặc vô nghiệm.
- **Hai thanh**: "Tiền (gồm nồi) X / B" và "Sức ăn X g / Z g". Thanh **chuyển đỏ khi dùng ≥ 97%**.
- **Bảng món**:
  - Dòng đầu là nồi (số ngăn, các vị, tiền nồi).
  - Mỗi món một dòng: tên, nhãn "ghim ≥ x phần" nếu có, dòng phụ "2 phần + 1 nửa phần · 450 g", cột Lượng (2,5), Tiền, Điểm, popover "…" gồm "Ghim: luôn gọi ít nhất x phần" hoặc "Bỏ ghim", "Gọi thêm nửa phần", "Bỏ món" (giao diện mới, PR #63).
  - Sắp theo thứ tự nhóm món, rồi theo s giảm dần.
- **Ai được ăn món mình thích**: mỗi người một chip "Tên  được/tổng" (số món mình thích có trong đơn trên số món mình thích). Tô khác nếu được 0.
- **Được thích nhưng chưa gọi**: mỗi món có V > 0 và lượng 0, gồm tên, điểm 1 phần (V), lý do ("Thêm nửa phần sẽ vượt tiền 105.000 đ, quá sức ăn 65 g"), nút Ghim nửa / Ghim 1 phần. Món đã bị bỏ thì ghi "Bạn đã bỏ món này" và có nút "Gọi lại".
- Vô nghiệm: hiện thông báo tương ứng, ẩn bảng.

Định dạng: tiền `2.988.000 đ`, lượng `2,5 phần`, khối lượng `4.650 g`.

## 5. Trạng thái (`st.session_state`)

```python
members: list[{"name": str, "appetite": "it"|"vua"|"nhieu"}]
votes:   dict[str, dict[str, int]]     # tên người -> {dish_id: 1|2}
budget: int; pot_size: int; broths: list[str]
active_member: int
mode: "auto"|"astar"|"abc"; decay: float
pins: dict[str, int]; bans: set[str]
last_result: dict | None
```

## 6. Hiệu năng và hành vi chạy lại

- Streamlit chạy lại toàn bộ script mỗi lần tương tác. Bọc lời giải bằng `@st.cache_data`, với khoá là một bản đóng băng của input (tuple hoặc JSON của members, votes, budget, pot, mode, r, pins, bans).
- Python chậm hơn JS. Chế độ Tự động trong app nên giữ giới hạn thời gian A\* khoảng 1,5 giây. Nếu A\* Python quá chậm ở bàn 10 người, giảm thời gian chứ **không đổi thuật toán**, và chứng nhận L/U vẫn đúng.
- "Vẽ đường cong" và "So sánh 3 chế độ" chỉ chạy khi bấm nút, không chạy tự động.
- Có thể dùng `st.fragment` cho khối bình chọn để đỡ chạy lại cả trang.

## 7. Kịch bản demo khi bảo vệ (Chương 5)

1. Nạp bàn 10 người: 1.089 điểm, đã chứng minh tối ưu, 26,5 phần, cả hai thanh gần đầy.
2. Mở "Một món được mã hoá thế nào", chọn Ba chỉ bò: giải thích s, nửa phần và điểm giảm dần.
3. Bấm "Rất thích" thêm cho một món đang chưa gọi: đơn thay đổi.
4. Ghim Bò cuộn cao cấp 1 phần: điểm giảm bao nhiêu, món nào bị đẩy ra.
5. Vẽ đường cong ngân sách: thêm 600.000 đ gần như không tăng điểm vì sức ăn đã đầy.
6. Đổi r = 0,8, rồi "So sánh 3 chế độ": cho thấy vai trò của ABC và của chứng nhận.

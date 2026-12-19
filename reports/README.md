# Bảng và hình cho Chương 4

Mọi file ở đây sinh từ `experiments/analysis.ipynb` (đọc `results/KB1.csv` … `KB7.csv`). Chạy lại:

```bash
python -m nbconvert --to notebook --execute --inplace experiments/analysis.ipynb
```

Mỗi bảng có hai bản: `.csv` (mở bằng Excel) và `.md` (số kiểu Việt Nam, chép vào báo cáo). Hình là `.png` 200 dpi.

## 1. Đưa gì vào báo cáo

Notebook sinh 12 hình và 30 bảng để đủ dữ liệu. **Báo cáo chỉ cần 9 hình và 7 bảng dưới đây.** Phần còn lại để
ở phụ lục hoặc không dùng. Mỗi hình viết 2–4 câu: **thấy gì** (một con số) và **vì sao** (một lý do).
Chương 4 nên gọn, khoảng 12–15 trang.

### Hình

| Mục | Hình | Thấy gì | Vì sao |
| --- | --- | --- | --- |
| 4.2 | `h42_astar_do_kho` | Bài chật về gam: A\* xong 100 %. Bài chật về tiền: A\* chỉ xong 10–50 %, mất khoảng 6 s rồi dừng ở giới hạn. | Khi tiền là ràng buộc chặt, cận trên theo tiền quá "lạc quan", A\* không cắt bớt được nhánh nên phải mở rất nhiều nút. |
| 4.3 | `h43_gap_box_n` | ABC luôn có đơn hợp lệ, gap thường dưới 3 %. Gap tăng theo số món và số người (bàn 20 người: trung vị khoảng 0,4 % ở n = 20, khoảng 2,3 % ở n = 120). | Số vòng cố định (150 vòng, khoảng 6.000 lần đánh giá) trong khi không gian tìm kiếm lớn dần. |
| 4.3 | `h43_hoi_tu` | Bộ nhỏ: gap trung bình dưới 0,1 % từ vòng 29. Bộ vừa và lớn vẫn còn giảm chậm đến vòng 150 (dừng ở 1,1 % và 2,8 %). | Bài lớn cần nhiều vòng hơn; tăng MCN giúp được một phần (xem `t45_mcn`). |
| 4.3 | `h43_abc_vs_greedy` | Gap trung bình: ABC 0,25–1,1 %, tham lam 3–4,3 %. ABC hơn tham lam ở 262/270 bộ, không kém bộ nào (Wilcoxon, p < 0,0001). | Tham lam chỉ chạy một lượt: thêm dần phần có tỉ lệ điểm trên (tiền + gam) tốt nhất cho đến khi hết chỗ, không quay lại sửa. ABC thử và sửa nghiệm nhiều lần. |
| 4.4 | `h442_time_n` | **Hình quan trọng nhất.** Trên dữ liệu thường (D2), A\* nhanh hơn ABC ở mọi n (bàn 20 người, n = 120: A\* 0,1 s, ABC khoảng 3 s), nên không có điểm giao. Vạch "gãy": từ n = 60 (bàn 4 người) và n = 40 (bàn 10, 20 người) bắt đầu có bộ A\* không xong. | ABC luôn chạy đủ số vòng nên thời gian tăng đều. A\* nhanh khi cận chặt, nhưng độ khó phụ thuộc từng bộ hơn là số món, nên đường A\* gãy khúc. |
| 4.4 | `h443_bo_nho` | A\* có bộ tốn tới khoảng 900 MB; ABC luôn dưới 1 MB. | A\* phải giữ cả danh sách OPEN trong bộ nhớ; ABC chỉ giữ 20 nghiệm. |
| 4.5 | `h45_heatmap_sn_limit` | Các cấu hình chênh nhau rất ít (n = 40: 1,14–1,39 %). Không cấu hình nào tốt hơn mặc định (khung đậm) một cách có ý nghĩa. Kém hơn rõ: limit quá nhỏ (5–20) với SN 10, 20, và bỏ hẳn ong trinh sát với SN 10. | Bỏ nguồn quá sớm thì không kịp khai thác; không bỏ nguồn bao giờ thì dễ kẹt. Mặc định SN 20, limit 40 là hợp lý. |
| 4.5 | `h45_theo_r` | r càng lớn: đơn nhiều phần hơn một chút; A\* xong ít hơn (tương quan mạnh: 70 % ở r = 0,5, còn 27 % ở r = 0,8); gap ABC tăng nhẹ (khoảng 0,5 % lên 1,4 %). | r lớn thì phần thứ hai, thứ ba của một món vẫn còn đáng giá, nhiều cách chọn gần ngang nhau nên A\* khó cắt nhánh. |
| 4.6 | `h46_kb7` | Trên 30 bộ khó, A\* được 1,5 s: ba cấu hình (A\* thuần, tham lam → A\*, ABC → A\*) chứng minh tối ưu ở cùng 53 % bộ. Hai cấu hình có mốc L luôn có đơn và giảm OPEN (trung vị 510.000 → 64.000 → 20.000). Trên bộ chưa chứng minh, đơn của Tự động lệch 1,07 %, của tham lam → A\* lệch 3,44 % (Wilcoxon p = 0,0015). | Mốc L ≤ OPT nên không đổi tập nút có F > OPT: mốc nào cũng không giúp A\* chứng minh nhanh hơn, chỉ bớt nút phải lưu. Khi A\* chưa xong, đơn trả về là đơn khởi đầu, nên ABC đáng thêm khoảng 0,3 s. Đây là lý do app chọn chế độ Tự động (Chương 5). |

### Bảng

| Mục | Bảng | Ghi chú |
| --- | --- | --- |
| 4.1.1 | `t411_du_lieu` | Mô tả D1–D3. |
| 4.1.2 | `t412_kich_ban` | KB1–KB7 và số lần chạy (tổng 32.760). |
| 4.1.2 | `t412_may_tham_so` | Cấu hình máy và tham số. Cần cho tính tái lập. |
| 4.2 | (một câu, không cần bảng) | "A\* trùng OPT trên 30/30 bộ D1 và trên cả 628/628 lần chạy xong." Bảng đầy đủ `t42_astar_d1` để phụ lục. |
| 4.3 | `t43_abc_gap` | Chỉ chép **3 dòng "tất cả"** (D1, D2, D3); bảng đủ để phụ lục. |
| 4.4 | `t442_giao_gay` | 3 dòng, đi kèm `h442_time_n`. |
| 4.6 | `t46_kb7` | Đi kèm `h46_kb7`. |
| 4.6 | Bảng ưu, nhược (nhóm tự viết) | Lấy số từ `t46_so_lieu`. Mỗi ô một ý ngắn, có một con số. |

### Phụ lục hoặc không dùng

| File | Dùng khi |
| --- | --- |
| `h42_astar_time_nodes`, `t42_astar_quy_mo` | Phụ lục; nội dung đã nằm trong `h442_time_n`. |
| `h45_can_astar`, `t45_can_astar`, `t45_can_wilcoxon` | Nếu Chương 3 nói về cách chọn heuristic: "chỉ cận tiền" chạm giới hạn ở gần hết các bộ, "min hai cận" ít nút nhất. Một câu là đủ. |
| `h45_mcn`, `t45_mcn` | Một câu ở 4.5: MCN 50 → 300 giảm gap 1,47 → 1,01 % (n = 40) nhưng thời gian gấp khoảng 5 lần. |
| `t45_friedman`, `t45_wilcoxon_holm` | Phụ lục; trong bài chỉ trích "Friedman p < 0,0001, sau đó so với mặc định có hiệu chỉnh Holm". |
| `t441_ghep`, `t441_so_lieu`, `t441_mannwhitney` | Một câu ở 4.4: trên 44 bộ A\* không xong, ABC vẫn có gap trung bình 0,88 %, không khác bộ A\* xong (Mann–Whitney p = 0,31). |
| Các bảng còn lại (`t42_*`, `t43_scouts`, `t43_hoi_tu`, `t443_*`, `t444_n_max`, `t45_sn_limit`, `t45_theo_r`) | Tra số khi viết; không cần chép vào bài. |

## 2. Từ ngữ dùng trong hình và bảng

| Từ | Nghĩa |
| --- | --- |
| OPT | Điểm tối ưu thật, tính bằng PuLP (thư viện quy hoạch nguyên), chỉ để làm thước đo. |
| Gap | Đơn kém tối ưu bao nhiêu phần trăm: (OPT − điểm) / OPT × 100. Gap = 0 là tối ưu. |
| A\* xong | A\* chứng minh được tối ưu trước khi chạm giới hạn 60 s hoặc 3 triệu nút. |
| Trung vị | Giá trị đứng giữa khi xếp tăng dần; ít bị kéo lệch bởi vài lần chạy rất lâu. |
| TB, ĐLC | Trung bình, độ lệch chuẩn. |
| OPEN | Danh sách các trạng thái A\* đang chờ xét; càng lớn càng tốn bộ nhớ. |
| SN, limit, MCN | Số nguồn thức ăn, số lần thử thất bại trước khi ong trinh sát bỏ nguồn, số vòng lặp của ABC. |
| Ngẫu nhiên / tương quan yếu / tương quan mạnh | Kiểu điểm của D3: điểm không liên quan đến giá, hơi theo giá, gần tỉ lệ với giá (khó nhất cho A\*). |
| p | Kiểm định thống kê: p < 0,05 nghĩa là khác biệt khó do may rủi. |

| Loại | Tên | Định nghĩa | Mục |
| --- | --- | --- | --- |
| Chỉ số | f | Tổng điểm thích của đơn | 4.2–4.4 |
| Chỉ số | gap (%) | (OPT − f) / OPT × 100; gap = 0 là tối ưu | 4.3, 4.4 |
| Chỉ số | Tỉ lệ đạt tối ưu | Số lần chạy có gap < 1e-4 % / tổng số lần | 4.3, 4.4 |
| Chỉ số | Thời gian (s) | time.perf_counter, gồm dựng bài; báo trung vị | 4.2–4.6 |
| Chỉ số | nodes_expanded, nodes_generated, open_max | Nút mở rộng, nút sinh ra, OPEN lớn nhất (A*) | 4.2, 4.4.3 |
| Chỉ số | evals, scouts | Số lần đánh giá, số lần ong trinh sát (ABC) | 4.3, 4.5 |
| Chỉ số | mem_peak_mb | Bộ nhớ đỉnh đo bằng tracemalloc (lượt riêng, KB2) | 4.4.3 |
| Chỉ số | Tỉ lệ xong | Số bộ A* chứng minh tối ưu trong giới hạn / số bộ | 4.2, 4.4 |
| Chỉ số | L/U | f / cận trên U của A*: đơn đạt ít nhất L/U mức tối ưu | 4.4.1, 4.6 |
| Chỉ số | util_money, util_gram | Tỉ lệ dùng ngân sách và sức ăn của đơn | 4.2 |
| Thống kê | Wilcoxon có dấu | Hai thuật toán trên cùng bộ (ghép cặp); scipy.stats.wilcoxon | 4.3, 4.5, 4.6 |
| Thống kê | Mann–Whitney | Hai nhóm độc lập; scipy.stats.mannwhitneyu | 4.2, 4.4.1 |
| Thống kê | Friedman | Nhiều cấu hình trên cùng các bộ; scipy.stats.friedmanchisquare | 4.5 |
| Thống kê | Holm | Hiệu chỉnh p khi so nhiều cặp (tự viết) | 4.2, 4.5 |

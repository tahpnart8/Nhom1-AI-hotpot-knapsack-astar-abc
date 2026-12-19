| Kịch bản | Câu hỏi | Dữ liệu | Yếu tố thay đổi | Thuật toán | Số bộ | Số lần chạy |
| --- | --- | --- | --- | --- | --- | --- |
| KB1 | Cài đặt đúng không? | D1 | – | A*, ABC × 30 seed, tham lam | 30 | 960 |
| KB2 | Quy mô tăng thì sao? | D2 | n × số người | A*, ABC × 30 seed, tham lam | 150 | 4.800 |
| KB3 | Dữ liệu khó hơn thì sao? | D3 | kiểu điểm × độ chật | A*, ABC × 30 seed, tham lam | 90 | 2.880 |
| KB4 | Tham số ABC | 20 bộ D2 (10 người, n = 40, 80) | (SN, MCN) cùng khoảng 6.000 lần đánh giá × limit; MCN | ABC × 30 seed | 20 | 12.600 |
| KB5 | Heuristic A* | D2, n ≤ 60 | cận: chỉ gam / chỉ tiền / min hai cận | A* | 90 | 270 |
| KB6 | Hệ số r | D3 | r ∈ {0,5; 0,6; 0,7; 0,8} | A*, ABC × 30 seed | 90 | 11.160 |
| KB7 | Nghiệm khởi đầu nào cho A*? | 30 bộ strong của D3 | chế độ (A* tối đa 1,5 s) | A*, tham lam → A*, ABC → A* | 30 | 90 |
| Tổng |  |  |  |  | 270 | 32.760 |

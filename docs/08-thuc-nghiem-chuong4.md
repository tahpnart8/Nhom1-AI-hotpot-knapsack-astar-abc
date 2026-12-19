# 08 – Thực nghiệm Chương 4 (Phát phụ trách)

Trang minh hoạ có chạy thử pilot: `reference/quy_trinh_thuc_nghiem.html`. Mở bằng trình duyệt để xem trực quan.

## 1. Cơ sở phương pháp (trích trong 4.1)

- **Khung quy trình:** Bartz-Beielstein và cộng sự (2020), *Benchmarking in Optimization: Best Practice and Open Issues* (arXiv:2007.03488). Bài này nêu 8 chủ đề cốt lõi:
  1. Mục tiêu rõ ràng.
  2. Bài toán xác định rõ.
  3. Thuật toán phù hợp.
  4. Chỉ số hiệu năng phù hợp.
  5. Phân tích cẩn thận.
  6. Thiết kế hiệu quả.
  7. Trình bày dễ hiểu.
  8. Bảo đảm tái lập.
- **So sánh thống kê:** Derrac, García, Molina, Herrera (2011), *A practical tutorial on the use of nonparametric statistical tests as a methodology for comparing evolutionary and swarm intelligence algorithms*, Swarm and Evolutionary Computation 1(1):3–18. Vì ABC có tính ngẫu nhiên, nhóm dùng kiểm định phi tham số: Wilcoxon, Mann–Whitney, Friedman.
- **Tinh thần:** Johnson (2002), *A Theoretician's Guide to the Experimental Analysis of Algorithms*. Thực nghiệm để hiểu điểm mạnh, yếu của từng thuật toán, không chỉ để đua xem ai thắng.
- **Độ khó dữ liệu:** Pisinger (2005), *Where are the hard knapsack problems?*

## 2. Bốn câu hỏi Chương 4 phải trả lời

1. **Q1:** A\* và ABC có cài đặt đúng không? A\* luôn ra tối ưu; ABC luôn ra nghiệm hợp lệ và gần tối ưu.
2. **Q2:** Mỗi thuật toán mạnh, yếu ở đâu về chất lượng, thời gian, tài nguyên? (4.2, 4.3)
3. **Q3:** Bài lớn dần hoặc khó dần thì thuật toán nào chịu được? A\* gãy ở đâu? (4.4)
4. **Q4:** Tham số ảnh hưởng thế nào; nên dùng thuật toán nào khi nào? (4.5, 4.6). Đây là cơ sở cho cách app chọn chế độ ở Chương 5.

## 3. Quy trình 9 bước

| # | Bước | Chủ đề khung | Đầu ra | Mục |
|---|---|---|---|---|
| 1 | Đặt câu hỏi Q1–Q4 | Mục tiêu rõ ràng | Đoạn mở đầu 4.1 | 4.1 |
| 2 | Chuẩn bị bộ dữ liệu D1–D3, tính OPT | Bài toán xác định rõ | `data/instances/*.json`, `data/opt.csv` | 4.1.1 |
| 3 | Chốt thuật toán và tham số (A\*, ABC, tham lam đối chứng) | Thuật toán phù hợp | `experiments/configs/scenarios.yaml`, mã commit | 4.1.2 |
| 4 | Chọn chỉ số đo | Chỉ số phù hợp | Bảng định nghĩa chỉ số | 4.1.3 |
| 5 | Thiết kế kịch bản KB1–KB6, tính tổng số lần chạy | Thiết kế hiệu quả | Bảng kịch bản | 4.1.2 |
| 6 | Chạy pilot, rồi chạy thật | Thiết kế · Tái lập | `results/results.csv` | 4.2, 4.3 |
| 7 | Phân tích thống kê | Phân tích cẩn thận | `experiments/analysis.ipynb`, bảng | 4.2–4.5 |
| 8 | Trình bày bảng và hình | Trình bày dễ hiểu | `reports/figures`, `reports/tables` | 4.2–4.6 |
| 9 | Đóng gói để tái lập | Bảo đảm tái lập | README chạy lại, requirements, phụ lục | Phụ lục |

Lỗi hay gặp ở từng bước:

- Câu hỏi chung chung kiểu "thuật toán nào tốt hơn".
- Không lưu seed của dữ liệu.
- Chỉnh tham số ABC trong lúc chạy thực nghiệm chính.
- So trực tiếp số nút A\* với số lần đánh giá ABC.
- Bỏ qua pilot.
- Chỉ báo lần chạy tốt nhất của ABC.
- Kết luận "hơn" mà không có kiểm định.
- Có hình nhưng hình không trả lời câu hỏi nào.
- Sửa code sau khi chạy mà không chạy lại.

## 4. Dữ liệu

Chi tiết bộ sinh và schema ở `06-du-lieu.md`. Tóm tắt:

- D1: 30 bộ nhỏ, để kiểm chứng.
- D2: 150 bộ, để đo quy mô: n ∈ {20…120} × {4, 10, 20} người.
- D3: 90 bộ, để đo độ khó: 3 kiểu điểm × 3 kiểu độ chật, n = 40, 10 người.
- D4: không làm (đã chốt).

## 5. Kịch bản và khối lượng chạy

| Mã | Câu hỏi | Dữ liệu | Yếu tố thay đổi | Thuật toán | Số lần chạy | Mục |
|---|---|---|---|---|---|---|
| KB1 | Cài đặt đúng không? | D1 (30) | – | A\*, ABC × 30 seed, tham lam | 960 | 4.2, 4.3 |
| KB2 | Quy mô tăng thì sao? | D2 (150) | n × số người | như KB1 | 4.800 | 4.2–4.4 |
| KB3 | Dữ liệu khó hơn thì sao? | D3 (90) | kiểu điểm × độ chật | như KB1 | 2.880 | 4.2–4.4 |
| KB4 | Tham số ABC | Tập con 20 bộ (10 bộ n = 40, 10 bộ n = 80) | (SN, MCN) ∈ {(10, 300), (20, 150), (40, 75)} cùng khoảng 6.000 lần đánh giá × limit {5, 10, 20, 40, 100, 10.000 = không trinh sát}; thêm MCN {50, 100, 300} với SN 20, limit 40 | ABC × 30 | 12.600 | 4.5 |
| KB5 | Heuristic A\* | D2, n ≤ 60 (90 bộ) | cận: chỉ gam / chỉ tiền / min hai cận | A\* | 270 | 4.5 |
| KB6 | Hệ số r | D3 (90) | r ∈ {0,5; 0,6; 0,7; 0,8} | A\*, ABC × 30 | 11.160 | 4.5 |
| KB7 | A\* thuần vs ABC → A\* (đối chứng tham lam → A\*, chốt 94) | 30 bộ strong của D3 | chế độ | A\*, tham lam → A\*, auto | 90 | 4.4.1, 4.6 |
| | | | | **Tổng** (KB4 gồm 1.800 lần lưới MCN, xem `12` chốt 84, 93) | **32.760** | |

Phần nặng nhất là **KB6 và KB4**. KB1–KB3 khoảng 8.640 lần chạy. Nếu không kịp thời gian: KB6 chỉ dùng 3 bộ mỗi ô (thay vì 10) hoặc 20 seed, KB4 dùng 20 seed. **Ghi rõ trong báo cáo.**

**KB7 (đã chốt làm):** bảng nhỏ "A\* thuần vs ABC → A\*" trên 30 bộ `strong` của D3, giới hạn như chế độ của app (1,5 s), đo `open_max`, thời gian, tỉ lệ có đơn và cận L/U. Chứng minh giá trị của chế độ Tự động.

**Ước lượng thời gian máy (bản thử Python, 2026-12-15):** ABC 0,1–6 s mỗi lần (n = 120, 20 người khoảng 6 s); A\* với `strong` từ n = 40 thường chạm giới hạn; PuLP dưới 10 s mỗi bộ. Tổng KB1–KB7 khoảng **11–12 giờ máy chạy tuần tự** (pilot 2026-12-15 ước lượng 13,8 giờ; sau chốt 93 khoảng 14,8 giờ), phần nặng nhất là KB4 và KB6. Đã chốt chạy đủ, không cắt giảm; pilot sẽ xác nhận lại con số.

## 6. Điều kiện chạy

- Một máy cố định. Ghi CPU, RAM, hệ điều hành, phiên bản Python và thư viện. Không chạy chương trình nặng khác cùng lúc.
- A\*: giới hạn 60 giây và 3.000.000 **nút sinh ra** mỗi bộ (giữ bộ nhớ khoảng 1 GB). Quá giới hạn thì status `limit`, ghi U.
- ABC: SN = 20, limit = 40, MCN = 150. Seed 1–30. **Chốt trước khi chạy KB1–KB3.**
- A\* xác định: chạy 1 lần, hoặc 3 lần lấy trung vị thời gian.
- ABC luôn dùng cùng ngân sách đánh giá khi so các cấu hình (trừ KB4 phần MCN).

## 7. Chỉ số

| Chỉ số | Định nghĩa | Dùng ở |
|---|---|---|
| f | Tổng điểm của nghiệm | 4.2–4.4 |
| gap (%) | (OPT − f) / OPT × 100; gap = 0 là tối ưu | 4.3, 4.4.1 |
| Tỉ lệ đạt tối ưu | Số lần chạy có gap < 1e-4 % / tổng số lần | 4.3, 4.4.1 |
| Thời gian | `time.perf_counter`, tính cả `build_problem`; báo **trung vị** | 4.4.2 |
| nodes_expanded, nodes_generated, open_max | Chỉ cho A\* | 4.2, 4.4.3 |
| evals, scouts | Chỉ cho ABC | 4.3, 4.4.3, 4.5 |
| mem_peak_mb | `tracemalloc` (chạy riêng một lượt đo bộ nhớ nếu nó làm chậm đo thời gian) | 4.4.3 |
| Tỉ lệ giải xong | Số bộ A\* xong trong giới hạn / tổng số bộ | 4.2, 4.4.4 |
| L/U | Khi A\* không xong: ABC đạt ít nhất L/U mức tối ưu | 4.4.1 (tuỳ chọn) |
| util_money, util_gram | Mức dùng tiền và gam của nghiệm, để kiểm tra kiểu độ chật | 4.1.1, 4.2 |

## 8. Thống kê

- ABC: báo gap tốt nhất / trung bình / độ lệch chuẩn / tệ nhất qua 30 lần, và tỉ lệ đạt tối ưu.
- Thời gian: trung vị (và IQR nếu cần).
- So ABC với tham lam: **Wilcoxon có dấu**, ghép cặp theo bộ dữ liệu (ABC lấy trung bình 30 seed). Dùng `scipy.stats.wilcoxon`.
- So hai nhóm độc lập: Mann–Whitney (`scipy.stats.mannwhitneyu`).
- So nhiều cấu hình (KB4): Friedman (`scipy.stats.friedmanchisquare`), sau đó so cặp bằng Wilcoxon với hiệu chỉnh Holm, theo Derrac 2011.
- Mức ý nghĩa 0,05. Luôn ghi tên kiểm định, thống kê và p-value.

## 9. `results/results.csv`: mỗi lần chạy một dòng

```
scenario, dataset, instance_id, n, people, score_type, tightness, r,
algorithm, params, run_seed,
value, opt, opt_proven, gap_pct, status, feasible,
time_s, mem_peak_mb,
nodes_expanded, nodes_generated, open_max, upper_bound,
evals, scouts,
util_money, util_gram,
code_version, timestamp
```

- `algorithm` ∈ {astar, abc, greedy, auto}.
- `params` là chuỗi, ví dụ `SN=20;limit=40;MCN=150` hoặc `bound=min;time_limit=60`.
- `run_seed` để trống với thuật toán xác định.
- `code_version` = `git rev-parse --short HEAD`.
- Đường hội tụ ABC (`history`) không nhét vào CSV. Lưu riêng `results/history/{instance_id}_s{seed}.npy`, chỉ cho 2–3 bộ đại diện (nhỏ / vừa / lớn).
- Bản commit chia theo kịch bản `results/KB1.csv` … `KB7.csv` (cùng 31 cột, gộp lại đúng `results.csv`) vì file gộp 6,2 MB vượt ngưỡng 5 MB của hook; phân tích đọc `pd.concat` các file này.

**`experiments/run.py` phải:**

- Lặp qua kịch bản × bộ × thuật toán × seed.
- Ghi nối tiếp (append) sau **mỗi** lần chạy.
- Khi khởi động, đọc `results.csv` để **bỏ qua các khoá đã chạy** (khoá = scenario, instance_id, algorithm, params, run_seed). Nhờ vậy dừng giữa chừng vẫn chạy tiếp được.
- Gọi `check_feasible` trước khi ghi.
- Có cờ `--pilot`: 2 bộ mỗi cỡ, 3 seed, mục đích là kiểm tra toàn bộ đường đi và ước lượng thời gian.
- Có thể chạy song song theo bộ dữ liệu (`multiprocessing`). Nhưng **khi đo thời gian thì chạy tuần tự**, hoặc ghi rõ số tiến trình.

## 10. Bảng và hình cần có (sinh từ `analysis.ipynb`)

| Mục | Bảng / hình |
|---|---|
| 4.1.1 | Bảng mô tả D1–D3 (số món, số người, ngân sách, kiểu, số bộ) |
| 4.1.2 | Bảng KB1–KB6; bảng cấu hình máy và tham số |
| 4.1.3 | Bảng chỉ số và phương pháp thống kê |
| 4.2 | Câu "A\* trùng OPT trên 30/30 bộ D1". Bảng A\* theo n × số người: tỉ lệ xong, thời gian trung vị, nút trung vị, open_max, bộ nhớ. Bảng theo kiểu điểm × độ chật. Hình thời gian và số nút theo n (thang log), mỗi đường một cỡ bàn |
| 4.3 | Bảng gap ABC (tốt nhất / TB / ĐLC / tệ nhất / tỉ lệ tối ưu / thời gian / evals). Hình hộp gap theo n. Đường hội tụ TB ± ĐLC cho 2–3 bộ đại diện, ghi vòng gap < 1% và < 0,1%. Số lần trinh sát. Kiểm định ABC vs tham lam |
| 4.4.1 | Bảng ghép A\* và ABC theo nhóm dữ liệu. "ABC đạt gap TB x% trên các bộ A\* không kịp" |
| 4.4.2 | Hình thời gian trung vị theo n của cả hai (thang log), đánh dấu **điểm giao** và **điểm gãy** (n mà A\* bắt đầu không xong trong 60 giây). Đây là kết quả quan trọng nhất của chương |
| 4.4.3 | Bảng bộ nhớ đỉnh theo n. Chi phí tìm kiếm trình bày riêng: A\* nút và OPEN; ABC evals |
| 4.4.4 | Bảng "n lớn nhất A\* giải xong 100% trong 60 giây" theo kiểu dữ liệu, cạnh "gap TB của ABC tại n đó" |
| 4.5 | Bản đồ nhiệt SN × limit (gap TB). Đường gap theo MCN. Bảng 3 kiểu cận A\* (nút, thời gian). Hình theo r (số phần mỗi món, số mức, thời gian A\*, gap ABC) |
| 4.6 | Bảng ưu, nhược có dẫn chứng số liệu. Khuyến nghị chế độ cho app |

Mỗi bảng, hình kèm 1–2 câu "thấy gì" và "vì sao". Nếu kết quả khác kỳ vọng, **ghi đúng như đo được** và giải thích.

## 11. Kỳ vọng từ pilot JS (chỉ để định hướng, không báo cáo)

- Dữ liệu dễ (`rand`), n ≤ 40, 6 người: A\* xong trong vài ms; ABC gap TB khoảng 0,5–1,2%; ABC hơn tham lam ở 11/12 bộ (p ≈ 0,003).
- Dữ liệu khó (`strong`): thời gian A\* tăng vọt từ n ≈ 30. Ở n = 40, 1/3 bộ không xong trong 2 giây và open_max lên khoảng 4 triệu. ABC vẫn khoảng 7 ms nhưng gap TB lên khoảng 1,6%.
- Bàn mẫu 10 người (34 món): A\* chỉ cần khoảng 5.000 nút. Vai trò của ABC chỉ lộ ra ở menu lớn (60–120 món), bàn đông, r cao (0,8) hoặc dữ liệu `strong`. Đây là điều cần nói thẳng trong 4.6.
- Python chậm hơn JS nhiều lần, nên điểm gãy của A\* sẽ ở n nhỏ hơn pilot. Đó là bình thường; ghi đúng.

## 12. Đã thống nhất (2026-12-15)

- Code giao đúng giao diện `05-kien-truc-code.md` mục 4; tham số mặc định giữ nguyên.
- Không làm D4; có làm KB7 (bảng A\* thuần vs ABC → A\*); có tham lam đối chứng.
- Giới hạn A\* 60 giây và 3.000.000 nút sinh ra; 30 seed cho ABC.
- Chạy trên máy của Phát, một máy cố định, tuần tự.

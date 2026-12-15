# 10 – Nhật ký quyết định, câu hỏi bảo vệ, nguồn tham khảo

## 1. Nhật ký quyết định

| # | Quyết định | Lý do |
|---|---|---|
| 1 | Chọn bài thực tế trước, để bài quyết định biến thể Knapsack | 4 biến thể cần 4 thiết kế khác nhau; không bài thực tế nào phủ cả 4 |
| 2 | Bỏ xe tải, bỏ siêu thị, chọn gọi món lẩu theo nhóm | Siêu thị khó có dữ liệu giá, và ràng buộc tủ lạnh, sức chở không chật thật. Lẩu chỉ cần một menu, và cả tiền lẫn sức ăn đều chật |
| 3 | Bỏ ràng buộc "chọn tối đa 1 mức" cho mỗi món (kiểu nhóm 0/1) | Khó làm và không cần. Thay bằng một biến nguyên mỗi món |
| 4 | Không giới hạn số phần ở 1,5. Cho số phần bất kỳ theo bước 0,5 | Người dùng muốn gọi tự do. S_d tự suy ra từ sức ăn và ngân sách |
| 5 | Biến s_d = số nửa phần; không bao giờ có hai nửa phần cùng món | Hai nửa đắt hơn một phần nguyên mà lượng như nhau |
| 6 | Điểm giảm dần theo hệ số r (mặc định 0,6) | Điểm tuyến tính làm thuật toán dồn món (ví dụ 18 gói mì). Giảm dần cho đơn đa dạng, hợp lý |
| 7 | V_d = tổng bình chọn (0/1/2) × 10 | Đơn giản, dễ giải thích, ai cũng góp phần |
| 8 | Sức ăn 3 mức 300 / 450 / 600 g; giá nửa phần 55% | Giả định của nhóm, có thể chỉnh; có thí nghiệm độ nhạy theo r |
| 9 | A\* với UB = min(cận gam, cận tiền bước rẻ nhất) | Admissible, sắc hơn từng cận riêng |
| 10 | ABC số nguyên, giữ công thức (2.2), thêm repair, fitness = tổng điểm | Giữ đúng tinh thần ABC gốc; tránh lỗi fitness 1/(1+f) đã gặp ở seminar |
| 11 | Chế độ Tự động ABC → A\* có chứng nhận L/U | Luôn có đơn ngay và luôn biết đơn tốt đến đâu. Gọi là "thiết kế của nhóm" |
| 12 | Solver chuẩn PuLP/CBC với biến y(d, t) | Chỉ làm thước đo OPT cho thực nghiệm và test |
| 13 | Thực nghiệm theo Bartz-Beielstein 2020 và Derrac 2011 | Bám quy trình đã được công nhận, tránh "bay bổng" |
| 14 | Có thuật toán tham lam làm đối chứng | Chi phí rất thấp; cho thấy ABC có thật sự đáng dùng không |
| 15 | Không gắn tên thương hiệu vào app | Tránh vấn đề bản quyền và nhãn hiệu; menu demo là minh hoạ |
| 16 | (2026-12-15) Chỉ 5 thành viên đứng tên commit; không dòng `Co-authored-by` hay ghi công AI | Thầy chấm chia việc; hook và CI chặn |
| 17 | (2026-12-15) Mỗi việc một issue, một PR, chỉ rebase merge | Giữ từng commit đứng tên người viết, làm bằng chứng chia việc |
| 18 | (2026-12-15) Giai đoạn 0 tạo sẵn mọi hàm đúng chữ ký `docs/05`, thân `NotImplementedError` | Năm người code song song mà không lệch giao diện |
| 19 | (2026-12-15) Quy trình tối giản: 1 trang hướng dẫn, 4 skill, 1 workflow CI | Đồ án thiên về thuật toán và thực nghiệm; quy trình chỉ để phục vụ việc đó |
| 20 | (2026-12-15) PuLP làm solver chuẩn | Đo được: giải bài lớn nhất dưới 10 s |
| 21 | (2026-12-15) `strong` theo bản pilot JS; `weak`, `both` theo `06`; sinh món tổng hợp mọi n; bỏ D4 | Một cách sinh thống nhất; dồn thời gian cho D1–D3 |
| 22 | (2026-12-15) `node_limit` của A\* đếm nút sinh ra; thực nghiệm 60 s và 3.000.000 nút; tối ưu cận bắt buộc | OPEN tăng nhanh hơn số nút mở rộng khoảng 10 lần; giữ bộ nhớ khoảng 1 GB |
| 23 | (2026-12-15) Thêm KB7: A\* thuần vs ABC → A\* | Chứng minh giá trị chế độ Tự động |
| 24 | (2026-12-15) Menu thật: giữ quy tắc 55%, phí theo đầu người trừ vào ngân sách, giá lẩu theo nồi 4 ngăn | Không đổi mô hình |
| 25 | (2026-12-15) Phân công: A Ngân, B Long, C Phúc, D Tú, E Phát (`workflow/plan/README.md`) | Mỗi người một module, đều nhau |

Việc còn treo:

- Quán, chi nhánh lấy menu thật và ngày thu thập (bản nháp đã có, chờ đối chiếu tại quán).
- Kiểm tra xem đã có nghiên cứu nào ghép A\* với ABC cho Knapsack chưa.

## 2. Câu hỏi dễ bị hỏi khi bảo vệ

**Đây có còn là bài Knapsack không?**
Có. Mỗi món là một vật lấy được nhiều đơn vị có giới hạn (Bounded). Bài có 2 ràng buộc sức chứa (tiền, sức ăn) và mục tiêu là tổng giá trị. Khác sách ở chỗ giá trị mỗi đơn vị thêm giảm dần.

**Sao không dùng dạng 0/1?**
Hai dạng tương đương: mỗi bước thêm viết được thành một biến 0/1 với điểm giảm dần. Nhóm dùng biến nguyên vì gọn, dễ giải thích, và ABC dùng được gần nguyên công thức gốc. Nếu cho mỗi món tối đa 1 phần và không có nửa phần, mô hình chính là 0/1 Knapsack hai ràng buộc.

**Sao điểm phải giảm dần?**
Lợi ích cận biên giảm dần. Nếu không, thuật toán dồn tiền vào vài món rẻ. Ví dụ ở bàn 4 người, 18 gói mì cho 360 điểm, cao hơn đơn hợp lý 295 điểm; tối ưu với r = 1 chỉ gồm 2 món.

**Bấm Thích có chắc được gọi không?**
Không. Bình chọn là ưu tiên; muốn chắc thì Ghim.

**A\* nhanh rồi thì cần ABC làm gì?**
Bàn nhỏ thì A\* đủ. Menu lớn, bàn đông, r cao hoặc dữ liệu tương quan mạnh làm số mức lựa chọn tăng mạnh, nên A\* chậm và tốn bộ nhớ. ABC cho đơn ngay, còn A\* chứng nhận đơn đó tốt đến đâu. Chương 4 có số liệu điểm giao và điểm gãy.

**Heuristic của A\* có admissible không?**
Có. Mỗi cận là lời giải của một bài nới lỏng (bỏ một ràng buộc, cho lấy phần lẻ, tính chi phí bước rẻ nhất), nên không bao giờ thấp hơn điểm thật.

**Incumbent từ ABC có làm A\* mở rộng ít nút hơn không?**
Với A\* đúng nghĩa thì không. Nó làm giảm số nút phải lưu trong OPEN, tức giảm bộ nhớ và thời gian thao tác heap.

**Sao không thêm luật "ai cũng có món thích"?**
Đó là ràng buộc "≥", làm bài rời khỏi Knapsack. App hiển thị ai bị thiệt để người dùng tự Ghim; luật công bằng là hướng phát triển.

**Dữ liệu là ước lượng thì kết quả có tin được không?**
Mô hình và thuật toán không phụ thuộc số cụ thể. Có thể làm thêm thí nghiệm nhiễu giá và gam ±10% để xem đơn gọi đổi bao nhiêu (đề xuất trong brief, tuỳ thời gian).

## 3. Nguồn tham khảo

- Bartz-Beielstein, T., Doerr, C., et al. (2020). *Benchmarking in Optimization: Best Practice and Open Issues*. arXiv:2007.03488. https://arxiv.org/abs/2007.03488
- Derrac, J., García, S., Molina, D., Herrera, F. (2011). *A practical tutorial on the use of nonparametric statistical tests as a methodology for comparing evolutionary and swarm intelligence algorithms*. Swarm and Evolutionary Computation 1(1), 3–18. DOI 10.1016/j.swevo.2011.02.002
- Johnson, D. S. (2002). *A Theoretician's Guide to the Experimental Analysis of Algorithms*. Trong: Data Structures, Near Neighbor Searches, and Methodology: Fifth and Sixth DIMACS Implementation Challenges, AMS.
- McGeoch, C. C. (2012). *A Guide to Experimental Algorithmics*. Cambridge University Press.
- Pisinger, D. (2005). *Where are the hard knapsack problems?* Computers & Operations Research 32(9), 2271–2284.
- Karaboga, D. (2005). *An idea based on honey bee swarm for numerical optimization*. Technical Report TR06, Erciyes University. (ABC gốc; công thức lân cận 2.2)
- Hart, P. E., Nilsson, N. J., Raphael, B. (1968). *A Formal Basis for the Heuristic Determination of Minimum Cost Paths*. IEEE Transactions on Systems Science and Cybernetics 4(2), 100–107. (A\* gốc)
- Kellerer, H., Pferschy, U., Pisinger, D. (2004). *Knapsack Problems*. Springer. (Các biến thể Knapsack, cận Fractional)

Các nguồn Karaboga, Hart et al. và Kellerer et al. là tài liệu kinh điển. Kiểm tra lại thông tin xuất bản khi đưa vào danh mục tham khảo của báo cáo.

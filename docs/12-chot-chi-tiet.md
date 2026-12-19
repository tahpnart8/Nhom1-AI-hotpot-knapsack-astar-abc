# 12 – Chốt chi tiết kỹ thuật (2026-12-15)

Các câu hỏi mở phát sinh khi viết spec cho từng issue, đã được leader chốt. **Khi tài liệu khác (`docs/01`–`docs/11`) hay spec của issue nói khác, làm theo trang này.** Mỗi issue có mục "Đã chốt" chép lại các điểm liên quan, đánh số như dưới đây.
Nhóm theo issue phát sinh; số thứ tự dùng để dẫn chiếu ("chốt 25").


## Từ P1-A1, P1-A2

1. `DishLevels.V` = tổng phiếu × 10 (đúng `docs/01`, nguồn sự thật). JS để V thô rồi nhân 10 trong `valOf`; mảng `v` và mọi tổng điểm như nhau.
2. `V_override` (kiểu strong) là **V_d cuối cùng**, đã gồm ×10: `V_d = 10 · max(1, round_half_up(price / 40000))`. Khớp độ khó của pilot JS (pilot nhân 10 sau); tỉ lệ không đổi nên nghiệm tối ưu và độ khó như pilot.
3. `load_broths` trả `{id: giá}` (preset tham chiếu vị bằng id). Sửa docstring khung.
4. `load_preset` đọc `broths_demo.csv` nằm **cùng thư mục** với file preset.
5. Khoá `Instance.meta`: theo schema JSON `docs/06` mục 3.6 (`id, dataset, n, people, score, tight, seed, generator_version`). Bàn mẫu: `{"id": <tên preset>, "people": <số người>, "names": [<tên>...]}`. Cột `score_type`, `tightness` của `results.csv` lấy từ `meta["score"]`, `meta["tight"]`. Sửa chú thích `docs/05` mục 3.
6. Schema JSON không chứa `pins`, `bans`: `save_instance_json` bỏ qua hai trường này, `load_instance_json` để rỗng. Test ghi-đọc dùng Instance không ghim, không bỏ.
7. Thêm trường `r: float` vào cuối `Problem` (do `build_problem` gán từ `inst.r`) để `to_order` tính điểm tuyệt đối khi có ghim. Sửa khung `hotpot/model.py` và `docs/05` mục 3.
8. Thông điệp vô nghiệm: app tự chọn theo `P.cap_money0 < 0` ("Ngân sách chưa đủ tiền nồi") hay không ("Các món đã ghim đã vượt ngân sách hoặc sức ăn"), đúng câu `docs/01` mục 5. Không thêm hàm.
9. Tiền nồi = tổng giá các vị `broths[:pot_size]` (như JS).
10. Vòng tính trần S dùng dung sai `+1e-9` cho cả gam và tiền như `docs/01` mục 4 (bản demo).
11. `tests/test_data.py` thuộc module A; thêm vào bảng sở hữu.

## Từ P3-B1, P4-C1

12. A* kết cục `incumbent_optimal`: `value = L`, `upper_bound = L`, `levels = []` (A* không tự có đơn; đơn là của nguồn incumbent, solver dùng đơn của ABC). Khớp `docs/02` mục 6; sửa mã giả `docs/02` mục 3 cho thống nhất.
13. Kết cục `infeasible` (A*, greedy, abc): `levels = []`, `value = 0`. Các kết cục còn lại: `levels` dài D theo thứ tự `P.dishes`. Ghi vào `docs/05` mục 4.
14. `nodes_generated` đếm như JS: số nút đã tạo (`len(K)`), tính cả gốc, không tính con bị cắt theo incumbent hay vượt ràng buộc. `node_limit` so với số này.
15. Tham số `bound` và cách đếm `node_limit` thuộc P3-B1 (khung đã có). P3-B2 chỉ còn tối ưu cận prefix. Sửa dòng P3-B2 trong kế hoạch.
16. `greedy` trả status `"feasible"`; bài vô nghiệm trả `"infeasible"`, `levels = []`, `value = 0`.
17. `repair(P, levels)` trả **bản sao mới**, không sửa đầu vào. ABC viết `y = repair(P, y)`. Ghi vào `docs/03` mục 2.

## Từ P6-E1, P7-D1

18. Độ chật thứ tư `base` = 300.000 đ/người, dùng cho D1 và D2. Tên file D1, D2 dạng `D2_n40_p10_rand_base_s3.json`. Ngân sách đúng bằng mức × số người (không dao động): `money` 200.000, `base` 300.000, `gram` 450.000 đ/người; `both` theo `docs/06` mục 3.4.
19. Mỗi người thích các món **khác nhau** (lấy không hoàn lại). `strong`: mỗi lượt thích lấy 3 món ngẫu nhiên trong các món người đó chưa thích, chọn món đắt nhất. Phiếu 2 với xác suất 0,3, ngược lại 1.
20. Seed: `numpy.random.default_rng([dataset_code, n, people, score_code, tight_code, seed])` (thêm `dataset_code` để D1 và D2 không trùng bộ). Mã: D1 = 1, D2 = 2, D3 = 3; rand 0, weak 1, strong 2; base 0, money 1, gram 2, both 3.
21. D1 = n ∈ {10, 15, 20} × người ∈ {3, 5} × seed 1–5 = 30 bộ. D2, D3 như `docs/06` (seed 1–10).
22. `both` cần `build_problem`, `to_order` (P1-A2) và `greedy` (P4-C1): tách thành việc riêng **P6-E1b "Sinh 30 bộ D3 kiểu both"** phụ thuộc P1-A2, P4-C1. P6-E1 giao 240 bộ còn lại; `make_datasets` chỉ sinh `both` khi được gọi với cờ `--both`.
23. **Commit `data/instances/`** (JSON nhỏ) để tái lập không phụ thuộc phiên bản numpy. Ghi phiên bản numpy vào `meta.generator_version`.
24. Sửa câu chữ `docs/06` mục 3.3 cho khớp chốt số 2 (V_override đã gồm ×10).
25. `load_broths` trả `{id: {"name": tên, "price": giá}}` để app có tên vị. Thay chốt số 3.
26. Meta bàn mẫu thêm `pot_size` và `broths` (danh sách id): `{"id", "people", "names", "pot_size", "broths"}`. Thay chốt số 5 cho bàn mẫu.
27. Tăng số ngăn nồi: thêm các vị chưa chọn theo thứ tự trong `broths_demo.csv` (bàn 4 người lên 4 ngăn ra 356.000 như demo). Giảm thì bỏ từ cuối.
28. Bảng sức ăn: dùng hằng `APPETITE_G` trong `hotpot/model.py`, app import, không đọc lại từ file.
29. Tên hàm `app_ui/state.py`, `app_ui/format.py`: lấy đúng như spec P7-D1; các khối khác (P7-D2, P7-D3, P7-A1, P7-B1, P7-C1) phải dùng đúng các tên đó.
30. `votes` trong `st.session_state` lưu theo **tên người** như `docs/07` mục 5; app bắt tên không trùng, không rỗng.
31. Hiển thị điểm: tối đa 1 chữ số thập phân, bỏ ",0" (1.089; 1.074,6; 1.092,3).
32. Dọn tài liệu: bỏ mọi nhắc tới D4 còn sót (`docs/05`, `docs/08`, `docs/09`, docstring `make_datasets.py`); KB5 là 90 bộ (n ∈ {20, 40, 60} × 3 cỡ bàn × 10 seed) × 3 kiểu cận = 270 lần chạy, tổng cập nhật; sửa docstring `app_ui/__init__.py` (bỏ `so-huu.md`) và `load_broths`.

## Từ P3-B2, P5-B1, P7-B1

33. Giới hạn nút của app nhân khoảng 10 lần vì giờ đếm nút sinh ra (bàn 10 người A* thuần cần khoảng 30.000 nút sinh ra): A* thường 2.500.000 / 3 s; A* quick 300.000 / 0,2 s; auto thường 1.500.000 / 1,5 s; auto quick 200.000 / 0,15 s. Thời gian vẫn là giới hạn chặn chính. Sửa `docs/02` mục 4 và `docs/04` mục 1.
34. ABC trong `solve` dùng seed cố định 1 (app chạy lại cho cùng kết quả).
35. Kết quả `solve`: `levels, value, status, time_s` (value là phần thuật toán tìm, chưa cộng ghim; `time_s` là tổng ABC + A*) cộng `U, ratio, mode, forced_value, abc, astar` (`abc`, `astar` là dict kết quả con hoặc `None`). Ghi vào `docs/05` mục 4.
36. `solve` trên bài vô nghiệm: status `"infeasible"`, `levels = []`, `value = 0`.
37. Cận prefix dùng khi D × NI ≤ 5.000.000 (khoảng 160 MB), lớn hơn thì quay về cận tuyến tính; ghi rõ trong `docs/02` mục 5.
38. Test của module B được gọi hàm nội bộ `_frac_linear`, `_frac_prefix` trong chính module đó.
39. `gam_phan` trong mọi file menu là số nguyên (bội của 10), nên bước nửa phần là bội của 5 và cận prefix trùng bit; thêm kiểm tra này vào P7-A3.
40. `st.session_state["last_result"] = {"inst", "P", "res", "levels_abs"}` như spec P7-D3.
41. `app_ui/format.py` có thêm `format_pct` (ví dụ 0,957 → "95,7%"); bổ sung vào spec P7-D1.
42. Thêm khoá state `compare_result` (khối 7) và `curve_result` (khối 8) để giữ kết quả bấm nút qua các lần chạy lại; bổ sung vào spec P7-D1 và `docs/07` mục 5.
43. Mỗi khối app được có test riêng cho hàm phụ thuần (không vẽ giao diện): `tests/test_app_<khoi>.py`, thuộc chủ khối.
44. Ô "Thời gian" của khối 7 lấy `res["time_s"]` của `solve` (đã là tổng).

## Từ P7-D2, P7-D3, P7-D4

45. Kịch bản demo bước 4 đổi thành: ở mục "Được thích nhưng chưa gọi", bấm "Ghim 1 phần" cho một món, xem điểm giảm bao nhiêu và món nào bị đẩy ra. Không thêm tính năng. Sửa `docs/07` mục 7.
46. Điểm hiển thị theo chốt 31 (tối đa 1 chữ số thập phân), để thấy được 1.088,8 khác 1.089.
47. Mục "Được thích nhưng chưa gọi": Phúc viết `render_unordered()` trong `app_ui/whatif.py`, `app_ui/order.py` của Tú gọi nó. `last_result` theo chốt 40.
48. Câu báo `astar_limit` dùng số nút sinh ra: "A* dừng ở giới hạn sau N nút sinh ra mà chưa tìm xong. ..." (sửa `docs/04` mục 1).
49. `app_ui/format.py` có thêm: `format_order_text(s, half)` (ví dụ "2 phần + 1 nửa phần", "1 nửa phần", "3 phần"; khối 5 và khối 6 dùng chung), `format_num1(x)` (tối đa 1 chữ số thập phân, không đơn vị), `format_pct(x)` luôn 1 chữ số thập phân ("99,6%", "100,0%"). Bổ sung vào spec P7-D1.
50. `app_ui/state.py` có khoá `menu_source` ("demo" mặc định, "that" khi P7-A3 xong) và hàm `get_menu()` trả `list[Dish]` đang dùng; khoá cache của lời giải gồm cả `menu_source`. Bổ sung vào spec P7-D1.
51. Vô nghiệm do ghim: vẫn hiện danh sách món đang ghim kèm nút "Bỏ ghim" dưới thông báo, để người dùng gỡ được.
52. Khi khối 1 thêm, xoá hay đổi tên người: xoá luôn các key `vote_` và đưa `active_member` về 0 (bổ sung vào spec P7-D1).
53. `requirements.txt`: `streamlit>=1.40` (cần `st.segmented_control`; máy leader đang có 1.64).
54. Ngưỡng phản hồi: mỗi thao tác với bàn 10 người ở chế độ Tự động ≤ 2 s trên máy leader (đo ở P7-D4).
55. Test của module D: `tests/test_app_format.py`, `tests/test_app_mode_menu.py`, `tests/test_app_order.py`, `tests/test_app_demo.py`; thêm vào bảng sở hữu.
56. Hàm có gạch dưới đầu trong file của chính module là chuyện nội bộ, không cần có trong `docs/05`.

## Từ P4-C2, P5-C1, P7-C1

57. ABC: bài vô nghiệm trả `history = []` (cùng chốt 13); bài hợp lệ nhưng không có món nào (D = 0) trả `history = [0.0] * (MCN + 1)` để giữ bất biến độ dài.
58. Sửa `docs/03` mục 4: bỏ câu "ong trinh sát gần như không kích hoạt"; ghi số đo trên bàn mẫu (53–80 lần trinh sát mỗi lần chạy với limit = 40) và để KB4 đo đầy đủ.
59. Test chậm: thêm marker `slow` trong `pyproject.toml`, `pytest -q` mặc định bỏ qua (`-m "not slow"`). Test ABC 30 seed (≥ 95% tối ưu ở ít nhất 28/30 seed) đánh dấu `slow`, chạy tay `pytest -m slow` trước khi mở PR; test nhanh mặc định dùng 5 seed.
60. `budget_curve`: cách chọn mức như spec P5-C1 (trùng JS khi `points = 15`).
61. Mức ngân sách vô nghiệm trong đường cong: `status = "infeasible"`, `value = 0`.
62. `explain_unordered` trả cả món bị bỏ, kèm khoá `banned: bool` và lý do "Bạn đã bỏ món này". Khoá đầy đủ: `{id, name, V, reason, over_money, over_gram, banned}`. Sửa `docs/05` mục 4.
63. P5-C1 phụ thuộc cứng P1-A2, mềm P5-B1: làm `explain_unordered` trước (mở PR được), `budget_curve` làm sau cùng khi `solve` có trên main. Một issue, một PR.
64. Kết quả đường cong giữ trong khoá `curve_result = {"key": <khoá đầu vào>, "points": [...]}` (chốt 42), không thêm `whatif_curve_key`.
65. `last_result` giữ `inst` cả khi vô nghiệm, để vẫn vẽ được đường cong.
66. `tests/test_app_whatif.py` thuộc module C; thêm vào bảng sở hữu.
67. Điểm trong câu của khối 8 theo chốt 31: "từ 1.089 lên 1.091,4".

## Từ P2-A1, P7-A1, P7-A2, P7-A3

68. `solve_reference` trả thêm khoá `proven: bool` = (`prob.sol_status == 1`). `status` = `"Optimal"` chỉ khi `proven`; ngược lại lấy `pulp.LpSolution[prob.sol_status]`. Lý do: chạm `timeLimit` mà có nghiệm thì `LpStatus` vẫn báo "Optimal". Không ghi cận tốt nhất (PuLP không có API công khai); bộ nào `proven = False` thì `opt_proven = False` trong `data/opt.csv`. Sửa `docs/04` mục 2.
69. `solve_reference`: bài không có món nào trả `value = 0` (CBC cho `None`); bài vô nghiệm trả `status = "Infeasible"`, `levels = []`, `value = 0`, không dùng `next()` để tìm mức.
70. Khối 6 lấy Instance và `last_result` qua `app_ui/state.py` (P7-D1); trần S và V của món không vào bài tính trong `encoding.py` bằng các hàm công khai `cost_of`, `gram_of`, `value_of`, không thêm hàm vào `model.py`.
71. Chữ "Cách gọi thật" dùng `format_order_text` của `format.py` (chốt 49).
72. Test của module A cho app: `tests/test_app_encoding.py`, `tests/test_app_model_info.py`.
73. Khối 9 nằm trong `st.expander` đóng sẵn; có dòng ví dụ u(q) theo r đang chọn. Công thức trong `st.latex` chỉ dùng ký tự ASCII.
74. Nút chọn menu ("Menu minh hoạ" / "Menu thực tế") nằm ở khối 1 và dòng ghi chú phí theo đầu người ở khối 2, đều do Tú làm trong P7-D2 (phụ thuộc mềm P7-A3). Đổi menu thì xoá phiếu, ghim, bỏ món (id khác nhau giữa hai menu). P7-A3 của Ngân chỉ gồm dữ liệu và test dữ liệu.
75. `data/broths.csv` thuộc module A, có thêm cột `nguon`; `load_broths` bỏ qua cột thừa.
76. Giá ghi đúng như menu của quán (ghi trong `nguon` là đã gồm VAT hay chưa), không tự cộng trừ.
77. Giá vị nước lẩu theo nồi 4 ngăn dùng cho mọi cỡ nồi; ghi là hạn chế của dữ liệu.
78. Bỏ món giá trên 500.000 đ một phần (set, combo).
79. Không cần bàn mẫu riêng cho menu thật; kịch bản demo dùng menu minh hoạ.

## Từ P6-E2, P6-E3, P6-E4, P6-E5

80. `opt_proven` lấy từ khoá `proven` của `solve_reference` (chốt 68).
81. `data/opt.csv` có thêm cột `r`; khoá là (`instance_id`, `r`). Tính OPT cho D1–D3 ở r = 0,6 và thêm D3 ở r ∈ {0,5; 0,7; 0,8} cho KB6 (thêm 270 lần giải PuLP, vài phút).
82. Khoá resume của `results.csv` = (`scenario`, `instance_id`, `algorithm`, `params`, `run_seed`, `r`). Cột `r` đã có trong `docs/08` mục 9.
83. `results.csv` thêm hai cột `total_portions` (tổng số phần của nghiệm) và `n_levels` (tổng số mức T + 1 của bài) để vẽ hình KB6.
84. Số lần chạy: KB1 960; KB2 4.800; KB3 2.880; KB4 10.800 (9.000 lưới SN × limit + 1.800 lưới MCN); KB5 270; KB6 11.160; KB7 60. **Tổng 30.930.** Sửa bảng `docs/08` mục 5.
85. KB4 dùng 20 bộ của D2: 10 người, n ∈ {40, 80}, seed 1–10. Lưới MCN là {50, 100, 300} với SN = 20, limit = 40; ô MCN = 150 lấy lại từ lưới chính.
86. KB7: A* thuần dùng đúng giới hạn của chế độ Tự động (1.500.000 nút sinh ra, 1,5 s) để so công bằng; `auto` chạy 1 lần mỗi bộ (seed ABC cố định 1). 30 bộ × 2 = 60 dòng.
87. Đo bộ nhớ: chỉ KB2, cho A* và ABC seed 1, ở lượt riêng. Lượt bộ nhớ của A* bỏ giới hạn giờ, đặt `node_limit` bằng `nodes_generated` của lượt đo giờ.
88. A* chạy 1 lần mỗi bộ (thuật toán xác định).
89. Notebook: gap ABC của một bộ = trung bình 30 seed; bảng nhóm báo trung bình và độ lệch của các bộ, tốt nhất và tệ nhất của mọi lần chạy. "n lớn nhất A* xong 100%" = n lớn nhất mà A* xong mọi bộ ở n đó **và** mọi n nhỏ hơn. Mann–Whitney so thời gian A* giữa rand và strong cùng n. Sau Friedman: so 1 × N với cấu hình mặc định (SN 20, limit 40), hiệu chỉnh Holm. Wilcoxon ABC với tham lam ghép theo bộ trên gap.
90. Thêm `requirements-dev.txt` (ruff, jupyter, nbconvert, tabulate) cho máy chạy phân tích; CI không cài.
91. P6-E2 phụ thuộc P2-A1, P6-E1, (mềm) P3-B1 (phần kiểm chéo A* làm sau cùng).
92. Cờ dòng lệnh và khoá YAML trong spec P6-E3 được chấp nhận như spec viết.
93. (2026-12-15, sau pilot, trước khi chạy chính thức; thay phần lưới của chốt 84, 85) KB4 so SN **cùng ngân sách đánh giá** như `docs/08` mục 6 yêu cầu: (SN, MCN) ∈ {(10, 300), (20, 150), (40, 75)}, mỗi cặp khoảng 2·SN·MCN = 6.000 lần đánh giá. Lưới limit {5, 10, 20, 40, 100, 10.000}; 10.000 là "không trinh sát" vì trial của một nguồn tăng tối đa 1 + SN lần mỗi vòng nên không vượt MCN·(SN + 1) ≤ 3.300. Đối chiếu khuyến nghị limit = SN·D của Karaboga (ở KB4 là 330–2.200 với D = 33–55 món): ở số vòng này nó gần với "không trinh sát", nên lưới trả lời được câu "ong trinh sát có giúp không". Lưới MCN {50, 100, 300} với SN 20, limit 40 giữ nguyên (đo hội tụ, cố ý đổi ngân sách). KB4 có 21 cấu hình × 20 bộ × 30 seed = 12.600 lần; tổng thực nghiệm 32.730.
94. (2026-12-19, phản biện sau khi viết báo cáo) KB7 thêm cấu hình đối chứng **tham lam → A\*** (`hotpot.solver.solve_greedy_auto`, chỉ dùng cho thực nghiệm, app không đổi): mốc L lấy từ tham lam, cùng giới hạn A\* với chế độ Tự động (1,5 s, 1.500.000 nút sinh ra, A\* được trọn giới hạn sau bước tạo mốc). Lý do: L ≤ OPT nên không đổi tập nút có F > OPT; cần tách lợi ích do ABC với lợi ích do có một mốc L bất kỳ. Chạy lại cả ba cấu hình của KB7 trong cùng một phiên, thay 60 dòng cũ; KB7 có 90 lần, tổng thực nghiệm 32.760.

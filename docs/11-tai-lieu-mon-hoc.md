# 11 – Tài liệu môn học của thầy: bám vào đâu, dùng thư viện gì

Khảo sát tài liệu môn Trí tuệ nhân tạo ngày 2026-12-15 (slide, sách thực hành, bài tập trên lớp). Tài liệu nằm ở thư mục môn học trên máy leader, **không nằm trong repo**; trang này ghi lại chỗ cần trích và kết luận cho đồ án.

## 1. Chỗ trích cho báo cáo

| Nội dung | Tài liệu | Trang |
| --- | --- | --- |
| A\*: f(n) = g(n) + h(n), ví dụ | Slide Chương 4 – Tìm kiếm heuristic | 13, 15–20 |
| Heuristic chấp nhận được (admissible) 0 ≤ h(n) ≤ h\*(n), chứng minh tối ưu | Slide Chương 4 | 22–24 |
| Heuristic trội (dominate), kiên định (consistent), A\* so với UCS | Slide Chương 4 | 27, 28, 30 |
| Tìm kiếm cục bộ: leo đồi, SA, local beam, GA | Slide Chương 4 | 33–50 |
| A\* bằng simpleai (8-puzzle, mê cung) | Sách *AI with Python* (Joshi) | 193–203 |
| Giải thuật di truyền bằng deap (bit pattern) | Sách *AI with Python* | 204–234 |
| **ABC**: mã giả, công thức lân cận (2.2) x̂ij = xij + φij(xij − xkj), φ ∈ [−1, 1], trial, limit, ong trinh sát | *Swarm intelligence algorithms: a tutorial*, chương 2 (slide buổi 7) | 42–54 (mã giả 44, công thức 45, ví dụ từng bước 51) |

Không tài liệu nào của môn giảng bài toán cái túi; phần lý thuyết Knapsack lấy từ Kellerer và cộng sự (2004), Pisinger (2005) (`docs/10` mục 3).

Lưu ý khi đưa vào Chương 2 và 3 của báo cáo: bài toán của nhóm là **cực đại**, nên A\* chọn nút có f lớn nhất và h là **cận trên lạc quan** (`docs/02` mục 2). Khi viết theo dạng chi phí của slide, dùng cách đổi ở `docs/02` mục 2 (g = điểm đã bỏ lỡ so với cận gốc).

## 2. Thư viện thầy dùng

| Thư viện | Dùng để | Đồ án dùng thế nào |
| --- | --- | --- |
| `simpleai` (`SearchProblem`, `astar`, `greedy`, `uniform_cost`, `CspProblem`) | Tìm kiếm trên lớp | **Không** làm lời giải chính (barem chấm "cài đặt lại từ đầu"). Có thể dùng làm đối chứng phụ ở thực nghiệm nếu nhóm muốn; phải qua issue `chore(deps)` vì là thư viện mới (AGENTS.md R5) |
| `deap` | Giải thuật di truyền | Không dùng. ABC tự viết |
| `kanren` (logpy cũ) | Lập trình logic | Không liên quan đề tài |
| `numpy`, `matplotlib` | Tính toán, vẽ hình | Đã có trong `requirements.txt`; vẽ hình Chương 4 bằng matplotlib |
| GUI (tkinter...) | Barem cộng điểm GUI dạng form | Nhóm dùng Streamlit |

## 3. Phong cách code nên bám

- Bài mẫu của sách: mỗi bài một file `.py`, có `if __name__ == "__main__":`, lớp bài toán tách khỏi thuật toán, in kết quả theo từng bước. Đồ án giữ tinh thần này: `hotpot/` tách theo thuật toán, `experiments/` chạy được bằng `python -m ...`.
- Bài tập trên lớp so sánh thuật toán bằng **số nút xét, số nút sinh, chi phí**. Đồ án báo đủ các chỉ số đó (`nodes_expanded`, `nodes_generated`, `open_max`) và thêm phần thầy chưa có: thời gian `perf_counter`, nhiều seed cho ABC, kiểm định thống kê (`docs/08`).
- Hàng đợi ưu tiên bằng `heapq` với bộ đếm phá thế hoà (`itertools.count()` hoặc số tăng dần), đúng như `docs/02` mục 3.
- Không chép code Matlab hay C++ của ABC trong tutorial; viết lại theo `docs/03` và trích nguồn.

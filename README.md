<div align="center">

# AnhHaiđilẫu: chốt món lẩu cho cả bàn

### Ứng dụng thuật toán A\* và Artificial Bee Colony (ABC) cho bài toán cái túi

*Gọi món nào, mỗi món mấy phần, để vừa tiền, vừa no, và cả bàn được ăn món mình thích nhất.*

[![build](https://github.com/tahpnart8/Nhom1-AI-hotpot-knapsack-astar-abc/actions/workflows/build.yml/badge.svg)](https://github.com/tahpnart8/Nhom1-AI-hotpot-knapsack-astar-abc/actions/workflows/build.yml)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
[![Streamlit](https://img.shields.io/badge/app-anhhaidilau.streamlit.app-FF4B4B?logo=streamlit&logoColor=white)](https://anhhaidilau.streamlit.app/)

**[Dùng thử app](https://anhhaidilau.streamlit.app/)** · **[Báo cáo (PDF)](docs/BaoCao_Nhom1.pdf)**

Đồ án môn Trí tuệ nhân tạo · Nhóm 1 · Trường Công nghệ và Thiết kế, Đại học Kinh tế TP. Hồ Chí Minh (UEH)

</div>

![Màn hình Chốt món với bàn mẫu 10 người](docs/images/app-chot-mon.png)

## Bài toán

Một bàn 4 đến 10 người đi ăn lẩu gọi món lẻ. Mỗi người chấm từng món: **Không**, **Thích** hoặc **Rất thích**. Cần quyết định **mỗi món gọi bao nhiêu phần** (0; 0,5; 1; 1,5…) để tổng điểm thích của cả bàn cao nhất, trong khi:

- tổng tiền món cộng tiền nồi không vượt ngân sách cả bàn;
- tổng khối lượng không vượt sức ăn cả bàn (ít 300 g, vừa 450 g, nhiều 600 g mỗi người).

Đĩa thứ hai của cùng một món luôn ít "đã" hơn đĩa đầu, nên điểm **giảm dần** theo hệ số $r = 0{,}6$. Nhờ vậy đơn gọi đa dạng thay vì dồn hết tiền vào vài món.

Gọi $s_d$ là số nửa phần của món $d$ (một biến nguyên cho mỗi món). Bài toán là:

$$
\max \sum_{d} V_d \, u(s_d)
\quad \text{với} \quad
\sum_{d} C_d(s_d) \le B - \text{tiền nồi}, \qquad
\sum_{d} W_d(s_d) \le H, \qquad
s_d \in \{0, 1, \dots, S_d\}
$$

trong đó $V_d$ là tổng phiếu bình chọn (× 10), $u$ là lợi ích giảm dần, $C_d$ và $W_d$ là tiền và khối lượng khi gọi $s_d$ nửa phần. Đây là **bài toán cái túi nguyên có giới hạn, hai ràng buộc, lợi ích giảm dần**. Chi tiết: [`docs/01-mo-hinh-toan.md`](docs/01-mo-hinh-toan.md).

![Mô hình hoá bài toán chốt món](docs/images/mo-hinh-hoa.png)

## Thuật toán

Hai thuật toán được **tự cài đặt từ đầu** bằng Python và numpy, đại diện cho hai hướng tiếp cận: tìm kiếm có thông tin và metaheuristic. Bộ giải PuLP chỉ dùng làm thước đo giá trị tối ưu.

| Chế độ | Thuật toán | Đặc điểm |
| --- | --- | --- |
| Chính xác | **A\*** | Cho nghiệm tối ưu kèm chứng minh. Heuristic là cận trên từ bài Fractional Knapsack nới lỏng, lấy nhỏ hơn của cận theo tiền và cận theo khối lượng; cận được chứng minh chấp nhận được và tính nhanh bằng mảng cộng dồn. Bài lớn có thể chạm giới hạn thời gian. |
| Nhanh | **ABC** | Cho đơn tốt rất nhanh với ba pha ong thợ, ong quan sát, ong trinh sát. Giữ công thức lân cận gốc $v = s + \varphi(s - s_k)$, thêm làm tròn, kẹp miền và bước sửa nghiệm để mọi nguồn luôn hợp lệ. Không chứng minh được tối ưu. |
| **Tự động** (mặc định) | **ABC → A\*** | Thiết kế của nhóm: ABC cho ngay một đơn có điểm $L$, rồi A\* dùng $L$ để không phải lưu các nhánh không thể tốt hơn. Luôn có đơn; hoặc chứng minh được tối ưu, hoặc biết đơn đạt ít nhất $L/U$ mức tối ưu. |

<table>
<tr>
<td width="50%"><img src="docs/images/luu-do-astar.png" alt="Lưu đồ A*"><br><div align="center"><i>Lưu đồ A*</i></div></td>
<td width="50%"><img src="docs/images/luu-do-abc.png" alt="Lưu đồ ABC"><br><div align="center"><i>Lưu đồ ABC</i></div></td>
</tr>
</table>

![Chế độ Tự động kết hợp ABC và A*](docs/images/che-do-tu-dong.png)

## Kết quả thực nghiệm

**32.760 lần chạy** trên 270 bộ dữ liệu sinh có seed (D1 kiểm tính đúng, D2 tăng dần số món tới 120, D3 dữ liệu khó), chia thành 7 kịch bản, có kiểm định thống kê phi tham số.

| Câu hỏi | Kết quả |
| --- | --- |
| Cài đặt có đúng? | A\* trùng giá trị tối ưu của PuLP ở cả **628/628** lần chạy xong. ABC luôn cho đơn hợp lệ, gap trung bình **0,25–1,13 %** tuỳ nhóm dữ liệu, tốt hơn thuật toán tham lam có ý nghĩa thống kê. |
| A\* hay ABC? | A\* nhanh và chính xác trên bài nhỏ nhưng tốn bộ nhớ và bắt đầu không kịp chạy xong từ khoảng **40–60 món**, nhất là khi ngân sách là ràng buộc chặt. ABC ổn định, gap trung vị chỉ khoảng 2,3 % ở bài lớn nhất (20 người, 120 món). |
| Tham số có hợp lý? | Tham số mặc định của ABC (SN = 20, limit = 40, MCN = 150) cân bằng chất lượng và thời gian; cận kết hợp tiền và khối lượng là lựa chọn tốt nhất cho A\*. |
| Vì sao chọn chế độ Tự động? | Chứng minh tối ưu ở cùng số bộ như A\* thuần và luôn có đơn. Khi A\* chưa kịp xong, đơn trả về chỉ lệch khoảng **1 %**, so với 3,4 % nếu dùng tham lam làm nghiệm khởi đầu. |

<table>
<tr>
<td width="50%"><img src="reports/figures/h442_time_n.png" alt="Thời gian A* và ABC theo số món"><br><div align="center"><i>Thời gian trung vị của A* và ABC theo số món</i></div></td>
<td width="50%"><img src="reports/figures/h46_kb7.png" alt="So sánh ba cách chạy A*"><br><div align="center"><i>A* thuần, tham lam → A* và chế độ Tự động trên 30 bộ khó</i></div></td>
</tr>
</table>

Toàn bộ bảng và hình nằm trong [`reports/`](reports/), sinh từ [`experiments/analysis.ipynb`](experiments/analysis.ipynb). Kết quả thô: [`results/`](results/).

## Ứng dụng

App web viết bằng Streamlit, dùng đúng mã thuật toán đã được kiểm chứng ở phần thực nghiệm:

- thiết lập bàn ăn, ngân sách, nồi lẩu; từng người chấm món;
- phiếu gọi món cập nhật ngay khi đổi phiếu bầu, ngân sách hay ghim món, kèm trạng thái "Đã chứng minh" hoặc "đạt ít nhất x % tối ưu";
- xem tổng điểm thay đổi theo ngân sách;
- xem bên trong thuật toán: đường hội tụ của ABC, số nút của A\*, so sánh ba chế độ trên cùng một bàn.

Hai bàn mẫu dùng làm mốc kiểm tra: bàn 4 người tối ưu **295** điểm, bàn 10 người tối ưu **1.089** điểm.

![So sánh ba chế độ giải trên cùng một bàn](docs/images/app-so-sanh-3-che-do.png)

## Cấu trúc repo

```
hotpot/         Thuật toán: mô hình toán, A*, ABC, tham lam, chế độ giải, PuLP làm thước đo
app.py, app_ui/ Ứng dụng Streamlit (chỉ gọi hotpot/, không tự giải)
experiments/    Sinh dữ liệu, tính giá trị tối ưu, chạy 7 kịch bản, notebook phân tích
data/           Menu demo, bàn mẫu, 270 bộ dữ liệu thực nghiệm, giá trị tối ưu
results/        Kết quả thô của 32.760 lần chạy
reports/        Bảng và hình cho Chương 4 của báo cáo
tests/          Kiểm thử pytest
docs/           Tài liệu thiết kế và báo cáo PDF
```

## Chạy thử

Cần Python 3.11.

```bash
git clone https://github.com/tahpnart8/Nhom1-AI-hotpot-knapsack-astar-abc.git
cd Nhom1-AI-hotpot-knapsack-astar-abc
pip install -r requirements.txt

streamlit run app.py      # mở app tại http://localhost:8501
pytest -q                 # chạy toàn bộ kiểm thử
```

Tái lập thực nghiệm (mọi thứ ngẫu nhiên đều có seed):

```bash
python -m experiments.make_datasets              # sinh lại 240 bộ dữ liệu vào data/instances/
python -m experiments.make_datasets --both       # thêm 30 bộ D3 kiểu chật cả hai (đủ 270 bộ)
python -m experiments.compute_opt --check D1      # giá trị tối ưu bằng PuLP vào data/opt.csv
python -m experiments.run --scenario all          # chạy KB1–KB7 vào results/results.csv
pip install -r requirements-dev.txt               # thư viện cho notebook phân tích
```

## Tài liệu

| Tài liệu | Nội dung |
| --- | --- |
| [Báo cáo (PDF)](docs/BaoCao_Nhom1.pdf) | Báo cáo đầy đủ của đồ án |
| [`00-tong-quan`](docs/00-tong-quan.md) | Bối cảnh, phạm vi, ba chế độ giải |
| [`01-mo-hinh-toan`](docs/01-mo-hinh-toan.md) | Công thức tiền, khối lượng, điểm |
| [`02-thuat-toan-astar`](docs/02-thuat-toan-astar.md) · [`03-thuat-toan-abc`](docs/03-thuat-toan-abc.md) | Thiết kế A\* và ABC |
| [`04-solver-auto-reference`](docs/04-solver-auto-reference.md) | Chế độ giải, chứng nhận chất lượng, PuLP |
| [`05-kien-truc-code`](docs/05-kien-truc-code.md) · [`06-du-lieu`](docs/06-du-lieu.md) · [`07-app-streamlit`](docs/07-app-streamlit.md) | Kiến trúc code, dữ liệu, app |
| [`08-thuc-nghiem-chuong4`](docs/08-thuc-nghiem-chuong4.md) | Thiết kế thực nghiệm |

## Nhóm thực hiện

Đồ án được xây dựng bởi 5 thành viên Nhóm 1. Phân công và mức độ đóng góp:

| Thành viên | Mô-đun | Phần việc chính | Phần viết báo cáo | Mức độ |
| --- | --- | --- | --- | :---: |
| Trần Đức Phát (nhóm trưởng) | E. Thực nghiệm và nền móng | Tổ chức kho mã và quy trình, sinh dữ liệu, chạy và phân tích KB1–KB7 | Mục 1.3–1.5; Chương 4; Chương 6; tổng hợp, biên tập và định dạng báo cáo, tài liệu tham khảo, phụ lục | 100% |
| Nguyễn Lê Hải Long | B. A\* và chế độ giải | Thuật toán A\*, hàm cận và mảng cộng dồn, ba chế độ giải, thẻ Bên trong thuật toán | Mục 2.1, 2.4; mục 3.2 (gồm 3.2.5 chế độ Tự động) | 100% |
| Nguyễn Thúy Ngân | A. Mô hình và dữ liệu | Đọc dữ liệu, mô hình toán, mô hình PuLP làm thước đo, thực đơn thật, thẻ Mô hình và bảng mã hoá | Mục 1.1, 1.2; mục 3.1; mục 3.4.3 | 100% |
| Trần Anh Tú | D. Ứng dụng Streamlit | Khung ứng dụng, thiết lập bàn ăn, ngân sách và nồi, bình chọn, phiếu gọi món | Chương 5; mục 3.4.1, 3.4.2 | 100% |
| Nguyễn Hoàng Phúc | C. ABC và tham lam | Thuật toán ABC, sửa nghiệm, tham lam đối chứng, đường cong theo ngân sách | Mục 2.2, 2.3, 2.5; mục 3.3 | 100% |

Giảng viên hướng dẫn: TS. Đặng Ngọc Hoàng Thành · Học phần Trí tuệ nhân tạo · Tháng 12 năm 2026.

*AnhHaiđilẫu là tên chơi chữ cho một đồ án học tập; mọi hình ảnh trong app do nhóm tự vẽ.*

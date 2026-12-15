<div align="center">

# Chốt món lẩu nhóm

### Ứng dụng thuật toán A\* và Artificial Bee Colony cho bài toán cái túi

*Gọi món nào, mỗi món mấy phần, để vừa tiền, vừa no, và cả bàn được ăn món mình thích nhất.*

[![build](https://github.com/tahpnart8/Nhom1-AI-hotpot-knapsack-astar-abc/actions/workflows/build.yml/badge.svg)](https://github.com/tahpnart8/Nhom1-AI-hotpot-knapsack-astar-abc/actions/workflows/build.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-app%20demo-FF4B4B?logo=streamlit&logoColor=white)
![pytest](https://img.shields.io/badge/tested%20with-pytest-0A9EDC?logo=pytest&logoColor=white)
![Ruff](https://img.shields.io/badge/lint-ruff-D7FF64?logo=ruff&logoColor=black)

**Đồ án cuối kỳ môn Trí tuệ nhân tạo · Nhóm 1 · UEH**

[Bài toán](#bài-toán) ·
[Thuật toán](#ba-chế-độ-giải) ·
[Chạy thử](#chạy-thử) ·
[Thực nghiệm](#thực-nghiệm) ·
[Thành viên](#thành-viên) ·
[Làm việc nhóm](#làm-việc-nhóm)

</div>

---

## Bài toán

Một bàn 4 đến 20 người đi ăn lẩu gọi món lẻ. Mỗi người bình chọn món: **Không / Thích / Rất thích**. App quyết định **mỗi món gọi bao nhiêu phần** (0; 0,5; 1; 1,5; 2…) để tổng điểm thích của cả bàn cao nhất, với hai ràng buộc:

| Ràng buộc | Ý nghĩa |
| --- | --- |
| **Tiền** | Tổng tiền món + tiền nồi ≤ ngân sách cả bàn |
| **Sức ăn** | Tổng khối lượng ≤ sức ăn cả bàn (ít 300 g, vừa 450 g, nhiều 600 g mỗi người) |

Đĩa thứ hai của cùng một món luôn ít "đã" hơn đĩa đầu, nên điểm **giảm dần** theo hệ số r = 0,6. Nhờ vậy đơn gọi tự nhiên đa dạng thay vì dồn tiền vào vài món rẻ.

> **Phân loại:** Bounded Knapsack đa chiều (2 ràng buộc) với lợi ích lõm. Mỗi món là **một biến nguyên** s = số nửa phần. Chi tiết: [`docs/01-mo-hinh-toan.md`](docs/01-mo-hinh-toan.md).

## Ba chế độ giải

```mermaid
flowchart LR
    A[Menu, bàn ăn,<br/>ngân sách, bình chọn] --> B[build_problem<br/>trừ nồi, ghim, bỏ món]
    B --> C{Chế độ}
    C -->|Nhanh| D[ABC<br/>đàn ong nhân tạo]
    C -->|Chính xác| E[A*<br/>cận trên admissible]
    C -->|Tự động| F[ABC cho đơn có điểm L]
    F --> G[A* dùng L để cắt nhánh]
    D --> H[Đơn gọi<br/>+ chứng nhận chất lượng]
    E --> H
    G --> H
```

| Chế độ | Thuật toán | Đặc điểm |
| --- | --- | --- |
| **Chính xác** | A\* | Ra nghiệm tối ưu. Heuristic là cận trên từ bài Fractional Knapsack nới lỏng, lấy min theo tiền và theo gam |
| **Nhanh** | ABC số nguyên | Ra đơn rất nhanh với ba pha ong thợ, ong quan sát, ong trinh sát và bước sửa nghiệm (repair) |
| **Tự động** *(mặc định)* | ABC → A\* | Luôn có đơn ngay, và luôn biết đơn đó đạt ít nhất L/U mức tối ưu. Đây là thiết kế của nhóm |

Hai thuật toán được **cài đặt lại từ đầu** trong package [`hotpot/`](hotpot/). PuLP chỉ dùng làm thước đo nghiệm tối ưu khi kiểm thử và thực nghiệm.

**Mốc kiểm chứng** (r = 0,6): bàn mẫu 4 người đạt **295** điểm, bàn mẫu 10 người đạt **1.089** điểm.

## Chạy thử

```bash
git clone https://github.com/tahpnart8/Nhom1-AI-hotpot-knapsack-astar-abc.git
cd Nhom1-AI-hotpot-knapsack-astar-abc
python -m venv .venv
.venv\Scripts\activate             # macOS, Linux: source .venv/bin/activate
pip install -r requirements.txt ruff
```

| Việc | Lệnh |
| --- | --- |
| Chạy test | `pytest -q` |
| Kiểm tra code | `ruff check .` |
| Mở app demo | `streamlit run app.py` |
| Sinh bộ dữ liệu D1 đến D3 | `python -m experiments.make_datasets` |
| Tính nghiệm tối ưu bằng PuLP | `python -m experiments.compute_opt` |
| Chạy thử một kịch bản | `python -m experiments.run --scenario KB1 --pilot` |

<details>
<summary><b>Cấu trúc thư mục</b></summary>

```text
hotpot/            Thuật toán: mô hình, A*, ABC, tham lam, chế độ giải, solver chuẩn PuLP
experiments/       Sinh dữ liệu, tính OPT, chạy kịch bản KB1 đến KB6, notebook phân tích
app.py, app_ui/    App Streamlit, mỗi khối giao diện một file
tests/             pytest, kết quả chuẩn ở tests/fixtures/expected_demo.json
data/              Menu demo, nồi lẩu, bàn mẫu, bộ dữ liệu thực nghiệm
results/, reports/ Kết quả thô, bảng và hình cho báo cáo
docs/              Tài liệu thiết kế (00 đến 11)
reference/         Bản demo JavaScript đã kiểm chứng, nguồn logic để port sang Python
workflow/          Kế hoạch, barem, guide dùng AI, bộ nhớ quyết định, script
local/             Thư mục nháp riêng của mỗi người, không bao giờ được commit
```

</details>

## Thực nghiệm

Thực nghiệm bám khung benchmarking của Bartz-Beielstein và cộng sự (2020) và kiểm định phi tham số theo Derrac và cộng sự (2011). Mọi bộ dữ liệu sinh từ seed, mọi kết quả tái lập được.

| Kịch bản | Câu hỏi |
| --- | --- |
| KB1 | Hai thuật toán cài đặt đúng không? |
| KB2 | Quy mô tăng (số món, số người) thì sao? |
| KB3 | Dữ liệu khó hơn (tương quan điểm và giá, độ chật) thì sao? |
| KB4 | Tham số ABC (SN, limit, MCN) ảnh hưởng thế nào? |
| KB5 | Ba kiểu cận của A\* khác nhau thế nào? |
| KB6 | Hệ số giảm r ảnh hưởng thế nào? |

Chi tiết: [`docs/08-thuc-nghiem-chuong4.md`](docs/08-thuc-nghiem-chuong4.md).

## Thành viên

| Thành viên | GitHub | Phụ trách |
| --- | --- | --- |
| **Trần Đức Phát** (nhóm trưởng) | [@tahpnart8](https://github.com/tahpnart8) | Thực nghiệm và nền móng |
| Nguyễn Lê Hải Long | [@Contest451](https://github.com/Contest451) | A\* và chế độ giải |
| Nguyễn Thùy Ngân | [@loopy-tnw](https://github.com/loopy-tnw) | Mô hình và dữ liệu |
| Trần Anh Tú | [@tranannhtu21012006](https://github.com/tranannhtu21012006) | App Streamlit |
| Nguyễn Hoàng Phúc | [@PmSubin](https://github.com/PmSubin) | ABC và tham lam |

Phân công theo từng file: [`workflow/plan/so-huu.md`](workflow/plan/so-huu.md). Người viết từng mục báo cáo: [`workflow/plan/muc-luc-bao-cao.md`](workflow/plan/muc-luc-bao-cao.md).

## Làm việc nhóm

```mermaid
flowchart LR
    I[Issue] --> B[Nhánh type/N-slug] --> P[Pull Request<br/>tiếng Việt] --> R[Duyệt] --> M[Rebase merge<br/>vào main]
```

1. Clone xong, chạy **một lần** `workflow\scripts\setup-dev.ps1` (Windows) hoặc `sh workflow/scripts/setup-dev.sh` để bật hook kiểm commit.
2. Mỗi việc là một **issue**. Không ai push thẳng lên `main`.
3. Commit **không bao giờ** có dòng `Co-authored-by` mang tên công cụ AI (Claude, Gemini, Copilot, Codex…). Áp dụng cho mọi thành viên; hook và CI sẽ chặn.
4. Thư mục **`local/`** là chỗ nháp riêng, đã bị loại khỏi git.
5. Làm cùng AI: [`workflow/guide/`](workflow/guide/README.md) · Luật cho AI: [`AGENTS.md`](AGENTS.md) · Quy tắc đặt tên: [`.github/NAMING.md`](.github/NAMING.md) · Đóng góp: [`.github/CONTRIBUTING.md`](.github/CONTRIBUTING.md)

## Tài liệu

| Tài liệu | Nội dung |
| --- | --- |
| [`docs/00`](docs/00-tong-quan.md) | Tổng quan, phạm vi, mục lục báo cáo |
| [`docs/01`](docs/01-mo-hinh-toan.md) | Mô hình toán (nguồn sự thật) |
| [`docs/02`](docs/02-thuat-toan-astar.md) · [`docs/03`](docs/03-thuat-toan-abc.md) | Thuật toán A\* · Thuật toán ABC |
| [`docs/04`](docs/04-solver-auto-reference.md) | Chế độ giải, chứng nhận L/U, solver chuẩn, tham lam |
| [`docs/05`](docs/05-kien-truc-code.md) · [`docs/06`](docs/06-du-lieu.md) · [`docs/07`](docs/07-app-streamlit.md) | Kiến trúc code · Dữ liệu · App Streamlit |
| [`docs/08`](docs/08-thuc-nghiem-chuong4.md) · [`docs/09`](docs/09-lo-trinh.md) | Thực nghiệm · Lộ trình |
| [`docs/10`](docs/10-quyet-dinh-hoi-dap-nguon.md) · [`docs/11`](docs/11-tai-lieu-mon-hoc.md) | Quyết định, hỏi đáp, nguồn · Tài liệu môn học |

<div align="center">

---

<sub>Menu trong app chỉ là dữ liệu minh hoạ, không gắn với thương hiệu quán nào.</sub>

</div>

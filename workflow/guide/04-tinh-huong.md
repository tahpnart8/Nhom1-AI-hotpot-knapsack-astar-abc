# 04. Tình huống thường gặp

Tra theo dấu hiệu. Không thấy tình huống của mình: gõ `/hotpot-guide` và mô tả, hoặc hỏi leader.

## Không ra 295 hoặc 1.089

Hay gặp: giá nửa phần không làm tròn theo `round(0,55·giá/1000)·1000`; quên tiền nồi; V_d không nhân 10; r khác 0,6; sức ăn sai (300 / 450 / 600 g); tiền là `float`; test so danh sách món thay vì so điểm (có thể hoà).

```
Ra <số> thay vì <295 hoặc 1.089>. KHÔNG sửa số kỳ vọng, KHÔNG sửa tests/fixtures/expected_demo.json. In các giá trị trung gian của bàn đó (cap_money, cap_grams, n_dishes_in_problem, total_levels, root_ub, rồi tiền, gam, điểm từng món), so với expected_demo.json và hàm JS trong reference/demo_chot_mon_lau.html. Chỉ ra giá trị ĐẦU TIÊN lệch và công thức docs/01 bị hiểu sai. Chưa sửa.
```

## AI "tối ưu" heuristic A\* làm đổi giá trị cận

P3: tăng tốc phải cho **đúng cùng giá trị cận**. Cách được phép ở `docs/02` mục 5 (prefix theo tầng, `bisect`): số nút không đổi, chỉ thời gian đổi. Cận nhỏ đi có thể vẫn ra 295 nhưng hết admissible ở bài khác.

```
So A* trước và sau thay đổi trên bàn 4 và 10 người: root_ub (305 và 1.092,3), nodes_expanded, value. Khác thì hoàn tác phần tăng tốc. Ghi phương án đã dùng để tôi nhờ leader cập nhật docs/02 mục 5 (R7).
```

## AI muốn dùng thư viện có sẵn cho A\* hoặc ABC

Thầy chấm **"cài đặt lại từ đầu"** (`barem.md`). A\*, ABC, `repair`, tham lam chỉ dùng thư viện chuẩn và numpy (`heapq`, `bisect`, `random`). PuLP chỉ ở `hotpot/reference.py` để tính OPT. Bảo AI: "Bỏ <thư viện>, viết lại từ đầu theo hàm JS tương ứng, theo skill hotpot-code."

## AI tạo file abc.py

`abc.py` che module chuẩn `abc` (P5), gây lỗi import khó hiểu. ABC nằm ở `hotpot/abc_colony.py`, đã có sẵn trong khung. Xóa file mới, viết vào đúng file.

## Thực nghiệm không tái lập

Cùng seed mà ra số khác. Hay gặp: dùng `random` toàn cục thay vì `random.Random(seed)` hoặc `numpy.random.default_rng(...)` tạo trong hàm (P7); duyệt `set` theo thứ tự không cố định; đổi máy hoặc chạy cạnh chương trình nặng (`docs/08` mục 6); đổi tham số mặc định giữa chừng (P8: sau khi chạy KB1 đến KB3, đổi là chạy lại tất cả).

```
Theo skill hotpot-experiment: chạy hai lần cùng lệnh, cùng seed, chỉ ra chỗ đầu tiên khác và nguồn ngẫu nhiên nào thiếu seed. Không đổi tham số trong experiments/configs/scenarios.yaml.
```

## Streamlit chạy lại cả trang chậm

Streamlit chạy lại cả script mỗi lần bấm. Theo `docs/07` mục 6: bọc lời giải bằng `@st.cache_data`, khoá là bản đóng băng của input; "Vẽ đường cong" và "So sánh 3 chế độ" chỉ chạy khi bấm nút; có thể dùng `st.fragment` cho khối bình chọn; A\* chế độ Tự động giới hạn khoảng 1,5 giây. Chậm thì **giảm thời gian, không đổi thuật toán**. Cache đặt ở app, không trong `hotpot/` (P2).

## Hàm của người khác còn NotImplementedError

Đừng để AI viết hộ (R19). Việc ở "Phụ thuộc" chưa vào `main` thì gắn nhãn `blocked`, làm việc khác. Hàm khác chưa xong thì test phần mình bằng số trong `tests/fixtures/expected_demo.json`.

## AI bịa API hoặc tên hàm

API Streamlit, PuLP, numpy (R2): "Đừng đoán. Tra tài liệu chính thức hoặc gói đã cài (pip show, help()), cho tôi xem nguồn rồi mới sửa; không tra được thì nói chưa xác minh." Tên của dự án (R16): "Chỉ cho tôi dòng docs/05 chứa tên này. Không có thì đổi sang tên đúng hoặc soạn câu hỏi tiếng Việt cho issue; không thêm hàm công khai, không đổi chữ ký."

## AI xóa hoặc đổi tên code cũ

```
Chạy git diff --diff-filter=DR --name-status origin/main...HEAD và git diff --stat origin/main...HEAD. Phục hồi phần không thuộc issue #<N> từ origin/main (git checkout origin/main -- <file>), chạy pytest -q, cho tôi xem git diff --stat.
```

Xóa hoặc đổi tên thật sự cần issue `type:removal` do leader mở.

## Xung đột khi rebase

Dùng `/hotpot-sync-branch`. Không để AI chọn cả file theo một bên (`--ours`, `--theirs`). Khi rebase, phía `HEAD` là `main`, tức code đã merge của người khác. "Với từng khối, giải thích bên nào đổi gì rồi giữ cả hai. Mâu thuẫn thật thì git rebase --abort và cho tôi xem hai phiên bản."

## Hook từ chối commit hoặc push

| Thông báo | Cách sửa |
| --- | --- |
| `bad subject: ...` | `type(scope): tóm tắt`; type thuộc `feat fix docs refactor test chore build ci`; không viết hoa đầu, không chấm cuối, tối đa 100 byte |
| `Co-authored-by trailer or an AI byline` | Xem mục Co-authored-by |
| `identity '...' looks like an AI tool or a bot` | Tự đặt lại `git config --global user.name` và `user.email` |
| `pre-commit: refused. ... personal drafts under local/` | Bỏ file `local/`, `.env`, khóa khỏi commit: `git restore --staged <file>` |
| `Larger than 5 MB` | Hỏi leader |
| `A merge conflict marker is staged` | Giải quyết `<<<<<<<` rồi commit |
| `Nobody pushes to main` | Xem mục "Lỡ commit trên main" |
| `Branch '...' must look like type/issue-slug` | `git branch -m feat/<N>-<slug>` |

Không dùng `--no-verify`: CI kiểm lại y như vậy.

## CI policy đỏ

| Thông báo | Cách sửa |
| --- | --- |
| `author login '...' is not on the team list ... NONE` | Email commit chưa gắn với GitHub của bạn: thêm ở Settings, Emails |
| `là commit gộp nhánh` | Bạn đã merge `main` vào nhánh. Dùng `/hotpot-sync-branch` |
| `must be a conventional commit subject` | Sửa tiêu đề PR trên GitHub |
| `tiêu đề PR` / `mô tả PR phải viết bằng tiếng Việt có dấu` | Viết lại có dấu |
| `must say 'Closes #N'` | Thêm `Closes #<N>` ngoài comment `<!-- -->` |
| `add a line 'Removal-Issue: #N'` | Xóa hoặc đổi tên file ở `hotpot/`, `experiments/`, `app_ui/`, `app.py`. Không chủ ý thì phục hồi |
| `changes the dependencies` | Bỏ thay đổi ở `requirements.txt`, `pyproject.toml` |

Cảnh báo `loses N lines` không làm đỏ CI; người duyệt sẽ xem kỹ.

## CI build đỏ (ruff hoặc pytest)

Chạy đúng lệnh CI trên máy: `ruff check .`, `pytest -q` (CI dùng Python 3.11). "Đọc log thật bằng gh pr checks <N> và gh run view <id> --log-failed, tìm dòng lỗi ĐẦU TIÊN, tái hiện bằng đúng lệnh CI. Chưa sửa cho tới khi tái hiện được."

## AI thêm Co-authored-by hoặc "Generated with"

**Tuyệt đối không có dòng `Co-authored-by` mang tên agent** (Claude, Gemini, Copilot, Codex...), không "Generated with", trong commit, PR, issue. Áp dụng cho **mọi thành viên**, kể cả leader. Hook `commit-msg` chặn trên máy, CI `policy` chặn trên GitHub. Gỡ, chỉ trên **nhánh của bạn**:

- Commit cuối: `git commit --amend`, xóa dòng đó.
- Commit cũ hơn: `git rebase -i origin/main`, đổi `pick` thành `reword` ở commit đó.
- Đã push: `git push --force-with-lease origin <nhánh của bạn>`. Không `--force` trơn, không đụng `main`. Không chắc thì nhờ leader.

Nhắc AI: "Không thêm Co-authored-by, Generated with hay tên công cụ AI vào commit, PR, issue (R8)."

## Task quá lớn, issue mơ hồ, cần đổi luật chơi

Kế hoạch hơn 6 bước, diff hơn khoảng 300 dòng, cần file module khác: nhờ AI đề xuất tách thành 2 đến 4 issue, chưa tạo gì. Issue mơ hồ: bình luận trong issue nêu 2 cách hiểu, gắn `needs-leader-decision`, làm phần khác trong lúc chờ. Đổi công thức, tham số mặc định, chữ ký `docs/05` mục 4, schema `docs/06`, thêm thư viện: hỏi leader trước (R6); thư viện mới cần issue riêng và PR `build(` hoặc `chore(`.

## AI quên luật, hoặc lặp vòng sửa lỗi

Mở phiên mới (đổi model càng tốt), dán prompt mở đầu ([01](01-khoi-tao.md) mục B), rồi: "Tiếp tục issue #<N>. Đọc local/steps-<N>.md, git log, git status. Làm bước kế tiếp và chỉ bước đó."

## Lỡ commit trên main hoặc sai tên nhánh

Chưa mất gì: `pre-push` không cho đẩy lên `main`.

```
git switch -c feat/<N>-<slug>      # giữ commit trên nhánh mới
git branch -f main origin/main     # đưa main trên máy về bản của GitHub
```

Sai tên nhánh chưa push: `git branch -m feat/<N>-<slug>`. Mất commit: `git reflog`, rồi `git switch -c <tên> <mã commit>`.

## AI viết code rườm rà

Comprehension lồng nhau, chuỗi `lambda`, `functools.reduce`, hàm quá khoảng 40 dòng, số "ma thuật", chú thích dài: "Viết lại phần vừa thêm theo skill hotpot-code, không đổi hành vi; điều đáng nhớ chuyển vào workflow/memory/code/; chạy ruff check . và pytest -q." Chỉ viết lại **dòng của issue hiện tại** (R3).

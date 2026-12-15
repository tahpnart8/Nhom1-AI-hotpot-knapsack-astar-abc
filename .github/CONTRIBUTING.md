# Đóng góp cho đồ án "Chốt món lẩu nhóm"

Chỉ 5 thành viên Nhóm 1 được đóng góp vào repo này (danh sách ở `workflow/memory/people.md`, máy đọc `.github/team.txt`). Pull Request từ tài khoản khác sẽ bị CI từ chối.

**Không bao giờ ghi tên công cụ AI làm đồng tác giả.** Không có dòng `Co-authored-by: Claude ...` (hay Gemini, Copilot, Codex...), không có dòng "Generated with ...", trong commit, PR, issue. Áp dụng cho mọi thành viên. Hook `commit-msg` chặn trên máy, CI `policy` chặn trên GitHub.

Trước khi làm việc, đọc:

1. [README](../README.md): dự án là gì, cách chạy.
2. [Quy tắc đặt tên](NAMING.md): nhánh, commit, PR, issue, nhãn.
3. [Kế hoạch và sở hữu](../workflow/plan/README.md): ai làm phần nào, file nào của ai.
4. [Guide dùng AI](../workflow/guide/README.md): prompt và cách làm từng bước cùng AI. Chỉ là gợi ý.
5. [AGENTS.md](../AGENTS.md): luật cho công cụ AI.

Sau khi clone, chạy một lần: `workflow\scripts\setup-dev.ps1` (Windows) hoặc `sh workflow/scripts/setup-dev.sh`.

Thư mục `local/` ở gốc repo là chỗ nháp riêng của mỗi người: đã bị `.gitignore` loại trừ, hook `pre-commit` cũng chặn nếu lỡ `git add -f`.

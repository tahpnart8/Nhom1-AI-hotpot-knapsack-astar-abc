#!/bin/sh
# Tạo hoặc cập nhật nhãn issue. Chạy lại vẫn an toàn. Cần gh đã đăng nhập, có quyền ghi.
set -eu

label() { # tên, màu, mô tả
    gh label create "$1" --color "$2" --description "$3" --force >/dev/null
    echo "label: $1"
}

label "type:feature" "0A6B68" "Thuật toán, khối app, script thực nghiệm"
label "type:bug"     "B3261E" "Kết quả hoặc hành vi đang sai"
label "type:chore"   "6B7A86" "Thư viện, công cụ, dọn dẹp repo"
label "type:docs"    "1F6FB2" "Tài liệu hoặc báo cáo"

label "module:a" "D8C9F0" "A. Mô hình và dữ liệu (Ngân)"
label "module:b" "D8C9F0" "B. A* và chế độ giải (Long)"
label "module:c" "D8C9F0" "C. ABC và tham lam (Phúc)"
label "module:d" "D8C9F0" "D. App Streamlit (Tú)"
label "module:e" "D8C9F0" "E. Thực nghiệm và nền móng (Phát)"

label "blocked" "5C5C5C" "Đang chờ việc khác hoặc chờ leader quyết"

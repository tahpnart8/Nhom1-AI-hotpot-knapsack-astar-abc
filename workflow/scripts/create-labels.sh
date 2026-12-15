#!/bin/sh
# Create or update the issue labels (names in English so tools can read them, descriptions in Vietnamese).
# Safe to run again. Needs the gh CLI logged in with write access.
set -eu

label() { # name, color, description
    gh label create "$1" --color "$2" --description "$3" --force >/dev/null
    echo "label: $1"
}

label "type:feature"  "0A6B68" "Hành vi mới: thuật toán, khối app, script thực nghiệm"
label "type:bug"      "B3261E" "Kết quả hoặc hành vi đang sai"
label "type:chore"    "6B7A86" "Thư viện, công cụ, dọn dẹp"
label "type:docs"     "1F6FB2" "Chỉ sửa tài liệu hoặc báo cáo"
label "type:removal"  "7A1F1F" "Chủ ý gỡ phần đã có, do leader mở"

for area in model data astar abc solver experiments app report docs build repo; do
    label "area:$area" "C9D6DF" "Khu vực: $area"
done

label "module:a" "D8C9F0" "Module A. Mô hình và dữ liệu"
label "module:b" "D8C9F0" "Module B. A* và chế độ giải"
label "module:c" "D8C9F0" "Module C. ABC và tham lam"
label "module:d" "D8C9F0" "Module D. App Streamlit"
label "module:e" "D8C9F0" "Module E. Thực nghiệm và nền móng"

label "priority:p0" "B3261E" "Đang chặn cả nhóm"
label "priority:p1" "C77700" "Làm sớm"
label "priority:p2" "6B7A86" "Có thì tốt"
label "needs-leader-decision" "7B3FA0" "Đang chờ leader quyết định"
label "blocked" "5C5C5C" "Chưa làm được cho tới khi việc khác xong"

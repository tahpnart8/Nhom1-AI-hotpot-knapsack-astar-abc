#!/bin/sh
# Bật cài đặt repo trên GitHub. Chỉ leader (cần quyền admin). Chạy lại nhiều lần vẫn an toàn.
#
#   sh workflow/scripts/apply-github-settings.sh           áp dụng rồi in lại cài đặt hiện tại
#   sh workflow/scripts/apply-github-settings.sh --show    chỉ in cài đặt hiện tại
#
# Ruleset "main": không xoá, không force push, lịch sử thẳng, bắt buộc PR và check build xanh,
# chỉ rebase merge (giữ từng commit đứng tên người viết). Admin được bỏ qua trong PR vì leader
# không tự duyệt PR của mình được.
set -eu
root=$(cd "$(dirname "$0")/../.." && pwd)
repo=${REPO:-$(gh repo view --json nameWithOwner --jq .nameWithOwner)}

show() {
    gh api "repos/$repo" --jq '{visibility, allow_squash_merge, allow_merge_commit, allow_rebase_merge, delete_branch_on_merge}'
    for id in $(gh api "repos/$repo/rulesets" --jq '.[].id'); do
        gh api "repos/$repo/rulesets/$id" --jq '{name, enforcement, rules: [.rules[].type]}'
    done
}

if [ "${1:-}" = "--show" ]; then
    show
    exit 0
fi

gh api -X PATCH "repos/$repo" --silent \
    -F allow_squash_merge=false -F allow_merge_commit=false -F allow_rebase_merge=true \
    -F delete_branch_on_merge=false -F has_wiki=false
echo "merge: chỉ rebase"

file="$root/.github/rulesets/main.json"
id=$(gh api "repos/$repo/rulesets" --jq '.[] | select(.name == "main") | .id')
if [ -n "$id" ]; then
    gh api -X PUT "repos/$repo/rulesets/$id" --silent --input "$file"
    echo "ruleset main: cập nhật"
else
    gh api -X POST "repos/$repo/rulesets" --silent --input "$file"
    echo "ruleset main: tạo mới"
fi
show

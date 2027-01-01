#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
target='Shell/运行之初默认输出.sh'
bash -n "$target"
if command -v shellcheck >/dev/null 2>&1; then
    shellcheck "$target" tests/test_shell.sh
elif [[ ${REQUIRE_SHELLCHECK:-0} == 1 ]]; then
    printf '%s\n' 'Install ShellCheck first' >&2
    exit 2
fi
plain=$(bash "$target")
[[ "$plain" == *"v0.0.2"* && "$plain" != *$'\033'* && "$plain" != *'\033'* ]]
[[ -z $(bash -c 'source "$1"' _ "$target") ]]
before=$-
# shellcheck source=/dev/null
source "$target"
[[ $before == "$-" ]]
PREFIX=keep
COLOR=keep
msg=$(print_status 'path\n\c %s' info)
[[ "$msg" == '[ + ] path\n\c %s' ]]
print_status '' warning >/dev/null
[[ $PREFIX == keep && $COLOR == keep ]]
printf '%s\n' 'bash example passed'

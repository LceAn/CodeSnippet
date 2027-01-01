#!/usr/bin/env bash
# 可独立运行，也可 source 复用。导入时不修改调用者的 shell 选项。

generate_titles() {
    local version=${LOCAL_VERSION:-v0.0.2}
    local name=${SCRIPT_NAME:-StartMessage}
    local author=${AUTHOR:-LceAn}
    local description=${SCRIPT_FUNCTION:-展示启动信息和状态}
    if [[ -t 1 && -z ${NO_COLOR:-} && ${TERM:-} != dumb ]]; then
        printf '\033[1;33m'
    fi
    cat <<'BANNER'
 ____             _ __        ___ _   _         ___ ____
|  _ \  ___  __ _| |\ \      / (_) |_| |__     |_ _|  _ \ ___
| | | |/ _ \/ _` | | \ \ /\ / /| | __| '_ \     | || |_) / __|
| |_| |  __/ (_| | |  \ V  V / | | |_| | | |    | ||  __/\__ \
|____/ \___|\__,_|_|___\_/\_/  |_|\__|_| |_|___|___|_|   |___/
                  |_____|                 |_____|
BANNER
    if [[ -t 1 && -z ${NO_COLOR:-} && ${TERM:-} != dumb ]]; then
        printf '\033[0m'
    fi
    printf '%s\n脚本  %s\n作者  %s\n版本  %s\n' "$description" "$name" "$author" "$version"
}

print_status() {
    local message=$1 prefix color
    case ${2:-info} in
        info)    prefix='[ + ]'; color=32 ;;
        warning) prefix='[ ! ]'; color=33 ;;
        error)   prefix='[ - ]'; color=31 ;;
        *)       prefix='[ * ]'; color=37 ;;
    esac
    if [[ -t 1 && -z ${NO_COLOR:-} && ${TERM:-} != dumb ]]; then
        printf '\033[%sm%s %s\033[0m\n' "$color" "$prefix" "$message"
    else
        printf '%s %s\n' "$prefix" "$message"
    fi
}

if [[ ${BASH_SOURCE[0]} == "$0" ]]; then
    generate_titles
    print_status "脚本运行中，请稍候..." info
    print_status "脚本运行结束。" info
fi

"""A standalone CLI example. Human-readable by default, offline unless asked."""
import argparse
import http.client
import json
import os
import re
import sys
import urllib.request
from typing import Optional


def color(text: str, code: str) -> str:
    if (os.environ.get("NO_COLOR") or not sys.stdout.isatty()
            or os.environ.get("TERM") == "dumb"
            or (os.name == "nt" and "WT_SESSION" not in os.environ and "TERM" not in os.environ)):
        return text
    return f"\033[{code}m{text}\033[0m"


class Colors:
    @staticmethod
    def info(text: str) -> str:
        return color(f"[ + ] {text}", "32")

    @staticmethod
    def warning(text: str) -> str:
        return color(f"[ ! ] {text}", "33")

    @staticmethod
    def error(text: str) -> str:
        return color(f"[ - ] {text}", "31")

    @staticmethod
    def success(text: str) -> str:
        return color(f"[ OK ] {text}", "32")

    @staticmethod
    def info_msg(text: str) -> str:
        return color(f"[ i ] {text}", "36")


def release_parts(tag):
    """Only compare numeric release tags. Never infer the order of arbitrary labels."""
    if not isinstance(tag, str) or not re.fullmatch(r"[vV]?[0-9]{1,9}(?:\.[0-9]{1,9}){0,3}", tag):
        return None
    parts = [int(p) for p in tag.lstrip("vV").split(".")]
    return tuple(parts + [0] * (4 - len(parts)))


class ScriptConfig:
    LOCAL_VERSION = "v0.0.2"
    REPO_OWNER = ""
    REPO_NAME = ""
    SCRIPT_FUNCTION = "展示启动信息和可选的版本检查"
    SCRIPT_NAME = "StartMessage"
    AUTHOR = "LceAn"

    @staticmethod
    def generate_banner(function: str, name: str, author: str, version: str) -> str:
        return f"{function}\n脚本  {name}\n作者  {author}\n版本  {color(version, '36')}"

    @classmethod
    def get_latest_version(cls, timeout: int = 5) -> Optional[str]:
        owner, repo = cls.REPO_OWNER, cls.REPO_NAME
        if not (re.fullmatch(r"[A-Za-z0-9-]{1,39}", owner)
                and re.fullmatch(r"[A-Za-z0-9_.-]{1,100}", repo) and repo not in (".", "..")):
            return None
        try:
            url = f"https://api.github.com/repos/{owner}/{repo}/releases/latest"
            with urllib.request.urlopen(url, timeout=timeout) as response:
                raw = response.read(65537)
            if len(raw) > 65536:
                return None
            obj = json.loads(raw.decode("utf8"))
            tag = obj.get("tag_name") if isinstance(obj, dict) else None
            return tag if release_parts(tag) is not None else None
        except (OSError, ValueError, RecursionError, http.client.HTTPException):
            return None

    @classmethod
    def update_status(cls):
        tag = cls.get_latest_version()
        latest, current = release_parts(tag), release_parts(cls.LOCAL_VERSION)
        if latest is None or current is None:
            return "unknown", None
        if latest > current:
            return "available", tag
        return ("current" if latest == current else "ahead"), tag

    @classmethod
    def check_for_updates(cls) -> bool:
        status, tag = cls.update_status()
        print_update(status, tag)
        return status == "available"


def print_update(status, tag):
    if status == "available":
        print(Colors.warning(f"发现新版本 {tag}"))
    elif status == "current":
        print(Colors.success(f"当前版本与最新发布一致 {tag}"))
    elif status == "ahead":
        print(Colors.info(f"本地版本高于已发布的 {tag}"))
    else:
        print(Colors.warning("未能确认最新版本，请检查仓库设置、标签和连接"))


def print_banner() -> None:
    cfg = ScriptConfig
    print(cfg.generate_banner(cfg.SCRIPT_FUNCTION, cfg.SCRIPT_NAME, cfg.AUTHOR, cfg.LOCAL_VERSION))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=ScriptConfig.SCRIPT_FUNCTION)
    parser.add_argument("--json", action="store_true", help="仅输出单个 JSON 对象")
    parser.add_argument("--check-update", action="store_true", help="主动检查已配置的 GitHub 仓库")
    parser.add_argument("--version", action="version", version=ScriptConfig.LOCAL_VERSION)
    opts = parser.parse_args(argv)
    try:
        status, tag = ScriptConfig.update_status() if opts.check_update else ("disabled", None)
        if opts.json:
            print(json.dumps({"name": ScriptConfig.SCRIPT_NAME, "version": ScriptConfig.LOCAL_VERSION,
                              "update": status, "latest": tag}, ensure_ascii=True))
        else:
            print_banner()
            if opts.check_update:
                print_update(status, tag)
        return 0
    except KeyboardInterrupt:
        print("用户中断操作", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())

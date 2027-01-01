# CodeSnippet

> 一小组可复用的代码片段与最小可运行示例。

[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-blue.svg)](LICENSE)
[![Python 3.11](https://img.shields.io/badge/python-3.11-3776ab.svg)](https://www.python.org/)
[![Test](https://github.com/LceAn/CodeSnippet/actions/workflows/test.yml/badge.svg)](https://github.com/LceAn/CodeSnippet/actions/workflows/test.yml)

[English](README.md) · 简体中文

这里保留可以单独运行和验证的设计示例。先在自己的项目里写出想解决的问题，挑一个最小示例核对行为，再把需要的部分放回原项目验证。各示例独立使用。业务认证、存储和部署由使用它们的项目负责。

| 想解决什么 | 看哪里 | 可以省掉什么 |
|---|---|---|
| 脚本输出要接给另一段程序 | [Python 启动示例](python/运行之初默认输出归属/README.md) 中的 `--json`、`--version` 和可选版本检查 | 管道横幅、自动联网、Flask |
| 只想在现有 Bash 脚本里复用提示 | [Bash 状态输出](Shell/运行之初默认输出.sh) 中的 `print_status` | 全局选项、导入即执行、版本检查 |
| 服务启动、错误响应和数据写入如何分开 | [Flask 工厂](python/Flask_MVC/README.md) 中的 `create_app`、蓝图和客户端测试 | 生产环境的教学接口、单文件命令的 ORM |

配合 AI 开发时，请先读[行为与验证指南](AGENTS.md)。

请求方法不匹配时，示例返回 JSON，并在 `Allow` 响应头列出可用方法。生产环境会拒绝空值或只有空白字符的 `SECRET_KEY` 和 `DATABASE_URL`。

## 试用数据存取示例

进入 `python/Flask_MVC/Demo1`，在 Bash 中选择一个本地练习库，首次运行前初始化。

```bash
export EXAMPLE_DB="$PWD/instance/demo.sqlite"
python -m flask --app "app:create_app('app.config.DevelopmentConfig')" init-example-db
python manager.py --env development --host 127.0.0.1 --port 5000
```

向 `/api/examples` 提交 JSON `{"name":"Ada"}`，读取响应中的 `Location`，再尝试 `GET /api/examples?after=0&limit=20`。详见[完整示例](python/Flask_MVC/README.md)。本地教学接口没有鉴权，需显式启用，生产环境始终关闭。

## 内容索引

| 路径 | 内容 | 验证方式 |
| ---- | ---- | -------- |
| `python/Flask_MVC/Demo1/` | Flask 应用工厂、环境配置、蓝图路由与模型 | 单元测试与 Python 字节码编译 |
| `python/运行之初默认输出归属/` | Python 启动横幅与可选版本检查（`StartMessage.py`） | 独立命令行测试 |
| `Shell/运行之初默认输出.sh` | Bash 启动横幅 | `bash -n` 与 ShellCheck |

## 功能特性

- Flask 示例采用应用工厂模式：按环境划分的配置类、轮转文件日志、JSON 错误处理、蓝图以及不依赖数据库的示例模型。
- 启动脚本 `manager.py` 支持 `--host`、`--port` 和 `--env development|production|testing`。
- 生产环境防护：在 production 下拒绝配合 `--debug` 启动；缺少 `SECRET_KEY` 或 `DATABASE_URL` 时直接启动失败。
- 日志写入 `logs/app.log` 并按大小轮转（单文件 10 MB，保留 10 份备份）；testing 环境不写日志文件。
- Python 示例零依赖。颜色随输出设备与 `NO_COLOR` 调整。联网要求仓库已设置并传入 `--check-update`。
- Bash 启动模板提供 ASCII 字符横幅和 `print_status` 辅助函数，支持 info、warning、error 三种状态。
- 只有 Flask 示例需要安装依赖。现有 GitHub Actions 继续执行编译、单元测试和 Shell 检查。

## 快速开始

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cd python/Flask_MVC/Demo1
python manager.py
```

Flask 示例默认监听 `127.0.0.1:5000`，提供三个接口：

| 路径 | 响应 |
| ---- | ---- |
| `/` | 由 `app/templates/index.html` 渲染的 HTML 页面 |
| `/api/example` | 示例 JSON 数据 |
| `/api/health` | `{"status": "healthy", "message": "Application is running"}` |

启动模板可在仓库根目录直接运行：

```bash
python "python/运行之初默认输出归属/StartMessage.py"
bash "Shell/运行之初默认输出.sh"
```

## 使用

### Flask 示例

`manager.py` 支持以下参数：

| 参数 | 默认值 | 说明 |
| ---- | ------ | ---- |
| `--host` | `127.0.0.1` | 监听地址。 |
| `--port` | `5000` | 端口，必须在 1 到 65535 之间，否则被拒绝。 |
| `--env` | `development` | 可选 `development`、`production`、`testing`，对应 `app.config.<Env>Config`。 |
| `--debug` | 关闭 | 启用 Flask 调试模式；与 `--env production` 同时使用时报错并以退出码 2 结束。 |

例如：

```bash
python manager.py --host 127.0.0.1 --port 8080 --env testing
```

生产环境必须同时提供两项配置，否则拒绝启动：

```bash
export SECRET_KEY='replace-with-a-random-secret'
export DATABASE_URL='postgresql://user:password@host/database'
python manager.py --env production
```

示例只保存数据库连接配置，尚未注册 SQLAlchemy 或其他 ORM。需要数据库时，请在 `app/__init__.py` 的 `_register_extensions` 中选择并初始化自己的扩展。正式部署应使用 Gunicorn、uWSGI 等 WSGI 服务器，不要直接使用 Flask 开发服务器。

### 启动信息模板

- **Python** — 运行 `python "python/运行之初默认输出归属/StartMessage.py" --json` 获取一个 JSON 对象。填好 `ScriptConfig` 的 `REPO_OWNER`、`REPO_NAME` 并传入 `--check-update` 才会查询 GitHub。只需标准库。详见[输出状态](python/运行之初默认输出归属/README.md)。
- **Bash** — 可设置 `LOCAL_VERSION`、`SCRIPT_FUNCTION`、`SCRIPT_NAME`、`AUTHOR`。使用 `source "Shell/运行之初默认输出.sh"` 单独引入函数，再调用 `print_status "完成" info`。导入时保持静默并保留原有 Shell 选项。

业务错误、日志与退出码由实际脚本管理。

## 配置

### 环境变量

| 变量 | 读取位置 | 说明 |
| ---- | -------- | ---- |
| `SECRET_KEY` | `Config`、`ProductionConfig` | 开发环境有占位默认值；生产环境必须提供，缺失时拒绝启动。 |
| `DEV_DATABASE_URL` | `DevelopmentConfig` | 默认 `sqlite:///development.db`，映射为 `SQLALCHEMY_DATABASE_URI`。 |
| `DATABASE_URL` | `ProductionConfig` | 生产环境必须提供，映射为 `SQLALCHEMY_DATABASE_URI`。 |
| `LOG_DIR` | `Config` | 轮转日志所在目录，默认 `logs`。 |

### 运行环境

| 环境 | 行为 |
| ---- | ---- |
| `development` | 默认环境。使用 SQLite 数据库 `sqlite:///development.db`，日志写入 `logs/`。 |
| `testing` | Flask 测试模式，使用内存 SQLite，不写日志文件。 |
| `production` | 必须提供 `SECRET_KEY` 和 `DATABASE_URL`；启用安全会话 Cookie（`SECURE`、`HTTPONLY`、`SAMESITE=Lax`）。 |

基础配置在所有环境中都把上传大小限制为 16 MB（`MAX_CONTENT_LENGTH`）。

## 项目结构

```text
python/
  Flask_MVC/
    Demo1/               Flask 应用工厂示例（manager.py、app/）
    README.md            Flask 示例说明
  运行之初默认输出归属/    Python 启动模板（StartMessage.py）
Shell/
  运行之初默认输出.sh      Bash 启动模板
tests/
  test_flask_mvc.py      Flask 示例的 unittest 测试
requirements.txt         Flask
.github/workflows/
  test.yml               CI：字节码编译、单元测试、bash -n、ShellCheck
CHANGELOG.md             更新日志
ROADMAP.md               未来更新计划
UPDATE_SUMMARY.md        v2.0.0 更新总结
LICENSE                  GNU GPL v3
```

## 测试

请先安装 Python 依赖（`pip install -r requirements.txt`）；ShellCheck 是独立的命令行工具。

```bash
python -m compileall -q python tests
python -m unittest discover -s tests -v
bash -n 'Shell/运行之初默认输出.sh'
REQUIRE_SHELLCHECK=1 bash tests/test_shell.sh
```

单元测试覆盖 Flask 路由（`/`、`/api/health`、404）、模型往返转换、端口校验以及生产环境配置缺失时的失败策略。GitHub Actions（`.github/workflows/test.yml`）会在每次 push 和 pull request 时用 Python 3.11 运行相同的检查。

## 文档

- [CHANGELOG.md](CHANGELOG.md) — 更新日志
- [ROADMAP.md](ROADMAP.md) — 未来更新计划
- [UPDATE_SUMMARY.md](UPDATE_SUMMARY.md) — v2.0.0 更新总结
- [python/Flask_MVC/README.md](python/Flask_MVC/README.md) — Flask 示例详细说明
- [python/运行之初默认输出归属/README.md](python/运行之初默认输出归属/README.md) — Python 启动模板说明

## 许可证

GNU General Public License v3.0，详见 [LICENSE](LICENSE)。
